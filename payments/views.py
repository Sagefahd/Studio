from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import Order
from .models import Payment
from .momo import momo_client, MomoError


@login_required
def pay_deposit(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.deposit_paid:
        messages.info(request, 'Deposit already paid for this order.')
        return redirect('orders:order_detail', order_id=order.id)
    return _pay(request, order, Payment.PaymentType.DEPOSIT, order.deposit_amount)


@login_required
def pay_balance(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if not order.deposit_paid:
        messages.error(request, 'Please complete the deposit payment first.')
        return redirect('orders:order_detail', order_id=order.id)
    if order.balance_paid:
        messages.info(request, 'Balance already settled for this order.')
        return redirect('orders:order_detail', order_id=order.id)
    return _pay(request, order, Payment.PaymentType.BALANCE, order.balance_amount)


def _pay(request, order, payment_type, amount):
    if request.method == 'POST':
        phone_number = request.POST.get('momo_number', order.contact_phone)
        payment = Payment.objects.create(
            order=order, payment_type=payment_type, amount=amount, phone_number=phone_number,
        )
        try:
            ref = momo_client.request_to_pay(
                phone_number=phone_number,
                amount=amount,
                payer_message=f"{payment_type.title()} for order #{order.id}",
                payee_note=f"Order #{order.id} {payment_type}",
            )
            payment.external_id = ref
            payment.save(update_fields=['external_id'])
            return redirect('payments:confirm', payment_id=payment.id)
        except MomoError as exc:
            payment.status = Payment.Status.FAILED
            payment.provider_message = str(exc)
            payment.save(update_fields=['status', 'provider_message'])
            messages.error(request, f"Payment request failed: {exc}")

    return render(request, 'payments/pay.html', {
        'order': order, 'amount': amount, 'payment_type': payment_type,
    })


@login_required
def confirm_payment(request, payment_id):
    """
    Confirms the MoMo request status. In mock mode this instantly succeeds;
    in sandbox/live mode the customer approves the prompt on their phone and
    we check status here (reload this page, or wire it up to poll via JS).
    """
    payment = get_object_or_404(Payment, id=payment_id, order__user=request.user)

    if payment.status == Payment.Status.PENDING:
        try:
            status = momo_client.check_status(payment.external_id)
            if status == 'SUCCESSFUL':
                payment.status = Payment.Status.SUCCESSFUL
                payment.save(update_fields=['status'])
                order = payment.order
                if payment.payment_type == Payment.PaymentType.DEPOSIT:
                    order.status = Order.Status.DEPOSIT_PAID
                    order.save(update_fields=['status'])
                elif payment.payment_type == Payment.PaymentType.BALANCE:
                    order.status = Order.Status.COMPLETED
                    order.save(update_fields=['status'])
            elif status == 'FAILED':
                payment.status = Payment.Status.FAILED
                payment.save(update_fields=['status'])
        except MomoError as exc:
            messages.warning(request, f"Could not confirm payment yet: {exc}")

    return render(request, 'payments/confirm.html', {'payment': payment})
