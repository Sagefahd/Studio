import json
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt

from orders.models import Order
from .models import Payment
from .momo import momo_client, MomoError
from .nalo_pay import nalo_pay_client, NaloPayError, guess_network, new_order_id

logger = logging.getLogger('payments.views')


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
    provider = settings.PAYMENT_PROVIDER  # 'mock' | 'momo' | 'nalo'
    suggested_network = guess_network(order.contact_phone)

    if request.method == 'POST':
        phone_number = request.POST.get('momo_number', order.contact_phone)
        network = request.POST.get('network') or suggested_network

        payment = Payment.objects.create(
            order=order, payment_type=payment_type, amount=amount, phone_number=phone_number,
            provider=provider if provider in Payment.Provider.values else Payment.Provider.MOCK,
            network=network,
        )

        try:
            if provider == 'nalo':
                order_ref = new_order_id()
                nalo_pay_client.request_to_pay(
                    order_id=order_ref,
                    phone_number=phone_number,
                    amount=amount,
                    customer_name=order.user.display_name,
                    item_desc=f"{payment_type.title()} for order #{order.id}",
                    network=network,
                )
                payment.external_id = order_ref
                if settings.NALO_PAYMENT_MODE == 'mock':
                    # No callback will arrive in mock mode; resolve instantly.
                    _mark_successful(payment)
                payment.save(update_fields=['external_id'])
            else:
                ref = momo_client.request_to_pay(
                    phone_number=phone_number,
                    amount=amount,
                    payer_message=f"{payment_type.title()} for order #{order.id}",
                    payee_note=f"Order #{order.id} {payment_type}",
                )
                payment.external_id = ref
                payment.save(update_fields=['external_id'])

            return redirect('payments:confirm', payment_id=payment.id)

        except (MomoError, NaloPayError) as exc:
            payment.status = Payment.Status.FAILED
            payment.provider_message = str(exc)
            payment.save(update_fields=['status', 'provider_message'])
            messages.error(request, f"Payment request failed: {exc}")

    return render(request, 'payments/pay.html', {
        'order': order, 'amount': amount, 'payment_type': payment_type,
        'provider': provider, 'suggested_network': suggested_network,
    })


def _mark_successful(payment):
    payment.status = Payment.Status.SUCCESSFUL
    payment.save(update_fields=['status'])
    order = payment.order
    if payment.payment_type == Payment.PaymentType.DEPOSIT:
        order.status = Order.Status.DEPOSIT_PAID
        order.save(update_fields=['status'])
    elif payment.payment_type == Payment.PaymentType.BALANCE:
        order.status = Order.Status.COMPLETED
        order.save(update_fields=['status'])


def _mark_failed(payment, message=''):
    payment.status = Payment.Status.FAILED
    if message:
        payment.provider_message = message[:500]
    payment.save(update_fields=['status', 'provider_message'])


@login_required
def confirm_payment(request, payment_id):
    """
    Shows the current payment status.

    - Mock payments resolve instantly (handled in _pay above).
    - MTN MoMo (direct) supports polling a status-check endpoint, so we poll
      it here on each page load.
    - Nalo's gateway is callback-driven -- there's no documented endpoint to
      poll a transaction's status by reference, so for Nalo payments this
      view just re-reads whatever nalo_payment_callback() last wrote to the
      Payment row. Reloading the page after approving the prompt on your
      phone will reflect the update once Nalo's callback arrives.
    """
    payment = get_object_or_404(Payment, id=payment_id, order__user=request.user)

    if payment.status == Payment.Status.PENDING and payment.provider != Payment.Provider.NALO:
        try:
            status = momo_client.check_status(payment.external_id)
            if status == 'SUCCESSFUL':
                _mark_successful(payment)
            elif status == 'FAILED':
                _mark_failed(payment)
        except MomoError as exc:
            messages.warning(request, f"Could not confirm payment yet: {exc}")

    return render(request, 'payments/confirm.html', {'payment': payment})


@csrf_exempt
def nalo_payment_callback(request):
    """
    Webhook Nalo POSTs to once the customer approves/declines the payment
    prompt. Point NALO_PAYMENT_CALLBACK_URL (in .env) at this view's full
    URL, e.g. https://yourdomain.com/payments/callback/nalo/

    The exact payload shape isn't confirmed against Nalo's private API docs
    (see NALO_INTEGRATION.md), so this reads several likely key spellings
    defensively and logs the raw payload either way -- check your server
    logs after a real test payment and adjust the key names below if needed.
    """
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    try:
        payload = json.loads(request.body or '{}')
    except (json.JSONDecodeError, UnicodeDecodeError):
        payload = request.POST.dict()

    logger.info('Nalo payment callback received: %s', payload)

    order_ref = _first_present(payload, ['order_id', 'orderId', 'Order_id', 'merchant_order_id'])
    status_raw = _first_present(payload, ['status', 'Status', 'transaction_status', 'Order_status'])
    provider_message = _first_present(payload, ['message', 'Message', 'description']) or ''

    if not order_ref:
        logger.warning('Nalo callback had no recognizable order reference: %s', payload)
        return JsonResponse({'received': True, 'matched': False}, status=200)

    payment = Payment.objects.filter(external_id=order_ref, provider=Payment.Provider.NALO).first()
    if not payment:
        logger.warning('Nalo callback referenced unknown order_id %s', order_ref)
        return JsonResponse({'received': True, 'matched': False}, status=200)

    payment.raw_callback = json.dumps(payload)[:4000]

    success_values = {'true', 'success', 'successful', '1', 'completed', 'paid'}
    if str(status_raw).lower() in success_values:
        _mark_successful(payment)
    else:
        _mark_failed(payment, provider_message)

    payment.save(update_fields=['raw_callback'])
    return JsonResponse({'received': True, 'matched': True}, status=200)


def _first_present(payload: dict, keys):
    for key in keys:
        if key in payload and payload[key] not in (None, ''):
            return payload[key]
    return None
