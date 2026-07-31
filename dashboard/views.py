import json
from decimal import Decimal

from django.contrib import messages
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404, redirect, render

from announcements.models import Announcement
from catalog.models import Package, ServiceCategory
from orders.models import Order
from payments.models import Payment

from .decorators import owner_required
from .forms import (AnnouncementForm, OrderStatusForm, PackageForm,
                     PackageFeatureFormSet, ServiceCategoryForm)


def _decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError


@owner_required
def overview(request):
    total_orders = Order.objects.count()
    total_revenue = Payment.objects.filter(status='successful').aggregate(s=Sum('amount'))['s'] or Decimal('0')
    pending_deposits = Order.objects.filter(status=Order.Status.PENDING_PAYMENT).count()
    outstanding_balances = sum(
        (o.balance_amount for o in Order.objects.filter(status__in=[
            Order.Status.DEPOSIT_PAID, Order.Status.IN_PROGRESS, Order.Status.AWAITING_BALANCE
        ])), Decimal('0')
    )

    orders_by_status = list(Order.objects.values('status').annotate(count=Count('id')).order_by('status'))
    status_labels = [dict(Order.Status.choices).get(o['status'], o['status']) for o in orders_by_status]
    status_counts = [o['count'] for o in orders_by_status]

    revenue_by_category = list(
        Payment.objects.filter(status='successful')
        .values('order__items__package__category__name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    category_labels = [r['order__items__package__category__name'] or 'Uncategorised' for r in revenue_by_category]
    category_totals = [float(r['total'] or 0) for r in revenue_by_category]

    monthly = list(
        Payment.objects.filter(status='successful')
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )
    month_labels = [m['month'].strftime('%b %Y') for m in monthly]
    month_totals = [float(m['total'] or 0) for m in monthly]

    top_packages = list(
        Order.objects.values('items__package__name')
        .annotate(count=Count('items__id'))
        .exclude(items__package__name__isnull=True)
        .order_by('-count')[:5]
    )

    recent_orders = Order.objects.select_related('user').prefetch_related('items', 'payments')[:8]
    recent_payments = Payment.objects.select_related('order', 'order__user').order_by('-created_at')[:8]

    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'pending_deposits': pending_deposits,
        'outstanding_balances': outstanding_balances,
        'recent_orders': recent_orders,
        'recent_payments': recent_payments,
        'top_packages': top_packages,
        'status_labels_json': json.dumps(status_labels),
        'status_counts_json': json.dumps(status_counts),
        'category_labels_json': json.dumps(category_labels),
        'category_totals_json': json.dumps(category_totals, default=_decimal_default),
        'month_labels_json': json.dumps(month_labels),
        'month_totals_json': json.dumps(month_totals, default=_decimal_default),
    }
    context['active'] = 'overview'
    return render(request, 'dashboard/overview.html', context)


@owner_required
def order_list(request):
    orders = Order.objects.select_related('user').prefetch_related('items', 'payments').all()
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'dashboard/order_list.html', {'orders': orders, 'statuses': Order.Status.choices, 'status_filter': status_filter, 'active': 'orders'})


@owner_required
def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.select_related('user').prefetch_related('items', 'payments'), id=order_id)
    if request.method == 'POST':
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, 'Order status updated.')
            return redirect('dashboard:order_detail', order_id=order.id)
    else:
        form = OrderStatusForm(instance=order)
    return render(request, 'dashboard/order_detail.html', {'order': order, 'form': form, 'active': 'orders'})


@owner_required
def category_list(request):
    categories = ServiceCategory.objects.all()
    return render(request, 'dashboard/category_list.html', {'categories': categories, 'active': 'categories'})


@owner_required
def category_form(request, pk=None):
    instance = get_object_or_404(ServiceCategory, pk=pk) if pk else None
    if request.method == 'POST':
        form = ServiceCategoryForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category saved.')
            return redirect('dashboard:category_list')
    else:
        form = ServiceCategoryForm(instance=instance)
    return render(request, 'dashboard/category_form.html', {'form': form, 'instance': instance, 'active': 'categories'})


@owner_required
def category_delete(request, pk):
    category = get_object_or_404(ServiceCategory, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.info(request, 'Category deleted.')
        return redirect('dashboard:category_list')
    return render(request, 'dashboard/confirm_delete.html', {'object': category})


@owner_required
def package_list(request):
    packages = Package.objects.select_related('category').all()
    return render(request, 'dashboard/package_list.html', {'packages': packages, 'active': 'packages'})


@owner_required
def package_form(request, pk=None):
    instance = get_object_or_404(Package, pk=pk) if pk else None
    if request.method == 'POST':
        form = PackageForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            package = form.save()
            formset = PackageFeatureFormSet(request.POST, instance=package)
            if formset.is_valid():
                formset.save()
                messages.success(request, 'Package saved.')
                return redirect('dashboard:package_list')
        else:
            formset = PackageFeatureFormSet(request.POST, instance=instance)
    else:
        form = PackageForm(instance=instance)
        formset = PackageFeatureFormSet(instance=instance)
    return render(request, 'dashboard/package_form.html', {'form': form, 'formset': formset, 'instance': instance, 'active': 'packages'})


@owner_required
def package_delete(request, pk):
    package = get_object_or_404(Package, pk=pk)
    if request.method == 'POST':
        package.delete()
        messages.info(request, 'Package deleted.')
        return redirect('dashboard:package_list')
    return render(request, 'dashboard/confirm_delete.html', {'object': package})


@owner_required
def announcement_list(request):
    announcements = Announcement.objects.all()
    return render(request, 'dashboard/announcement_list.html', {'announcements': announcements, 'active': 'announcements'})


@owner_required
def announcement_form(request, pk=None):
    instance = get_object_or_404(Announcement, pk=pk) if pk else None
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Announcement saved.')
            return redirect('dashboard:announcement_list')
    else:
        form = AnnouncementForm(instance=instance)
    return render(request, 'dashboard/announcement_form.html', {'form': form, 'instance': instance, 'active': 'announcements'})


@owner_required
def announcement_delete(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    if request.method == 'POST':
        announcement.delete()
        messages.info(request, 'Announcement deleted.')
        return redirect('dashboard:announcement_list')
    return render(request, 'dashboard/confirm_delete.html', {'object': announcement})


@owner_required
def customer_list(request):
    from accounts.models import User
    customers = User.objects.filter(is_owner=False, is_staff=False).annotate(order_count=Count('orders'))
    return render(request, 'dashboard/customer_list.html', {'customers': customers, 'active': 'customers'})
