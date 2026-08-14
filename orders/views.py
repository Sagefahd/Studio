from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Package
from .cart import Cart
from .forms import CheckoutForm
from .models import Order, OrderItem


def _parse_quantity(raw, default=1, minimum=1, maximum=20):
    """Safely parse a quantity from POST data, clamped to a sane range.
    Never raises — bad input (non-numeric, empty, absurdly large) just
    falls back to the default instead of crashing the request."""
    try:
        qty = int(raw)
    except (TypeError, ValueError):
        return default
    return max(minimum, min(qty, maximum))


@require_POST
def cart_add(request, package_id):
    package = get_object_or_404(Package, id=package_id, is_active=True)
    cart = Cart(request)
    qty = _parse_quantity(request.POST.get('quantity', 1))
    cart.add(package, quantity=qty)
    messages.success(request, f"Added '{package.name}' to your selection.")
    return redirect(request.POST.get('next') or 'orders:cart_detail')


@require_POST
def cart_update(request, package_id):
    cart = Cart(request)
    qty = _parse_quantity(request.POST.get('quantity', 1))
    cart.set_quantity(package_id, qty)
    return redirect('orders:cart_detail')


@require_POST
def cart_remove(request, package_id):
    cart = Cart(request)
    cart.remove(package_id)
    messages.info(request, 'Package removed from your selection.')
    return redirect('orders:cart_detail')


def cart_detail(request):
    cart = Cart(request)
    return render(request, 'orders/cart_detail.html', {'cart': cart})


@login_required
def checkout(request):
    cart = Cart(request)
    if cart.is_empty:
        messages.warning(request, 'Select at least one package before checking out.')
        return redirect('catalog:package_list')

    user = request.user
    if not user.full_name or not user.location:
        messages.info(request, 'Please complete your profile before placing an order.')
        return redirect('accounts:complete_profile')

    initial = {'contact_phone': user.phone_number, 'location': user.location}

    if request.method == 'POST':
        form = CheckoutForm(request.POST, initial=initial)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = user
                order.save()
                for item in cart:
                    OrderItem.objects.create(
                        order=order,
                        package=item['package'],
                        package_name=item['package'].name,
                        unit_price=item['package'].price,
                        quantity=item['quantity'],
                    )
            cart.clear()
            return redirect('payments:pay_deposit', order_id=order.id)
    else:
        form = CheckoutForm(initial=initial)

    from decimal import Decimal
    deposit_total = (cart.total * Decimal(str(settings.DEPOSIT_PERCENTAGE)) / 100).quantize(Decimal('0.01'))
    return render(request, 'orders/checkout.html', {'form': form, 'cart': cart, 'deposit_total': deposit_total})


@login_required
def order_list(request):
    orders = request.user.orders.prefetch_related('items').all()
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items', 'payments'), id=order_id, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})
