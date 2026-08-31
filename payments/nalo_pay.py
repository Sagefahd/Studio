"""
Nalo Solutions payment gateway integration ("NALOPay").

Unlike payments/momo.py (which talks to MTN's own Collections API and only
supports MTN numbers), Nalo's gateway can route a single integration to
MTN Mobile Money, Vodafone Cash, or AirtelTigo Money depending on the
customer's number -- useful since not every customer books with an MTN line.

Modes controlled by settings.NALO_PAYMENT_MODE:
  'mock' - No real API calls; every request is instantly marked successful,
           so checkout/deposit/balance works end-to-end before you have
           Nalo credentials. This is the default.
  'live' - Talks to settings.NALO_PAYMENT_BASE_URL using your
           NALO_MERCHANT_ID / NALO_PAYMENT_USERNAME / NALO_PAYMENT_PASSWORD.

To go live:
  1. Sign up at https://nalosolutions.com/ (Payment Solutions > Get Started,
     or the Contact Us page) to request a merchant account.
  2. Nalo will issue a merchant ID, payment username/password, and a link to
     their private Postman API collection with the exact endpoint path and
     field names.
  3. Put those values plus NALO_PAYMENT_MODE=live in your .env file.
  4. Compare the request/response shape below against what their Postman
     collection actually shows -- the field names here (order_id,
     customerName, customerNumber, amount, item_desc, payby, callback_url)
     are confirmed from Nalo's own published packages (djangopayplus on
     PyPI, which they maintain), but double-check exact casing and the
     endpoint path, since that page is gated behind a merchant login and
     wasn't publicly viewable when this was written. See
     NALO_INTEGRATION.md for the full picture of what's confirmed vs. not.

Nalo's gateway is callback-driven rather than poll-based: after
request_to_pay(), the customer approves a prompt on their phone, and Nalo
POSTs the result to NALO_PAYMENT_CALLBACK_URL (wired to
payments/views.py:nalo_payment_callback). There is no documented
"check status by reference" endpoint to poll, so unlike MomoClient this
client does not implement check_status() -- the confirm.html page just
reflects whatever payments/views.py:nalo_payment_callback last wrote to
the Payment row.
"""
import logging
import uuid

import requests
from django.conf import settings

logger = logging.getLogger('payments.nalo')

# Ghana mobile prefixes, used only to pre-select a network on the payment
# form -- the customer can still override it. Not authoritative; MNP
# (number portability) means a prefix doesn't guarantee the network.
_MTN_PREFIXES = ('024', '054', '055', '059', '025')
_VODAFONE_PREFIXES = ('020', '050')
_AIRTELTIGO_PREFIXES = ('026', '056', '027', '057')


class NaloPayError(Exception):
    pass


def guess_network(phone_number: str) -> str:
    digits = ''.join(ch for ch in phone_number if ch.isdigit())
    local = digits[-9:]  # normalize 233XXXXXXXXX or 0XXXXXXXXX to last 9 digits
    prefix = '0' + local[:2] if len(local) >= 2 else ''
    if prefix in _MTN_PREFIXES:
        return 'MTN'
    if prefix in _VODAFONE_PREFIXES:
        return 'VODAFONE'
    if prefix in _AIRTELTIGO_PREFIXES:
        return 'AIRTELTIGO'
    return 'MTN'  # sensible default; the customer can change it on the form


class NaloPayClient:
    def __init__(self):
        self.mode = settings.NALO_PAYMENT_MODE
        self.base_url = settings.NALO_PAYMENT_BASE_URL
        self.merchant_id = settings.NALO_MERCHANT_ID
        self.username = settings.NALO_PAYMENT_USERNAME
        self.password = settings.NALO_PAYMENT_PASSWORD
        self.callback_url = settings.NALO_PAYMENT_CALLBACK_URL

    def request_to_pay(self, *, order_id: str, phone_number: str, amount, customer_name: str,
                        item_desc: str, network: str = None) -> str:
        """
        Ask Nalo to prompt the customer for payment. Returns the order_id
        (Nalo's API is asynchronous -- the actual result arrives later via
        the callback webhook, not in this response).
        """
        if self.mode == 'mock':
            return order_id

        if not (self.merchant_id and self.username and self.password):
            raise NaloPayError(
                "NALO_PAYMENT_MODE=live but merchant credentials are not set. "
                "Add NALO_MERCHANT_ID / NALO_PAYMENT_USERNAME / NALO_PAYMENT_PASSWORD to .env."
            )

        payload = {
            'merchant_id': self.merchant_id,
            'username': self.username,
            'password': self.password,
            'order_id': order_id,
            'customerNumber': self._normalize_phone(phone_number),
            'customerName': customer_name[:100],
            'amount': str(amount),
            'item_desc': item_desc[:100],
            'payby': network or guess_network(phone_number),
            'callback_url': self.callback_url,
        }
        try:
            resp = requests.post(self.base_url, json=payload, timeout=20)
        except requests.RequestException as exc:
            raise NaloPayError(f"Could not reach Nalo payment gateway: {exc}") from exc

        if not resp.ok:
            raise NaloPayError(f"Nalo payment request failed: {resp.status_code} {resp.text}")

        try:
            data = resp.json()
        except ValueError:
            data = {}

        # Defensive: accept a few likely shapes for a rejection, since the
        # exact field name isn't confirmed (see module docstring).
        status_value = str(data.get('status', data.get('Status', 'true'))).lower()
        if status_value in ('false', '0', 'failed', 'error'):
            raise NaloPayError(data.get('message', data.get('Message', 'Nalo rejected the payment request')))

        logger.info('Nalo payment request accepted for order %s: %s', order_id, data)
        return order_id

    @staticmethod
    def _normalize_phone(phone_number: str) -> str:
        """Nalo's examples use 233XXXXXXXXX (no leading 0, no +)."""
        digits = ''.join(ch for ch in phone_number if ch.isdigit())
        if digits.startswith('0'):
            return '233' + digits[1:]
        if digits.startswith('233'):
            return digits
        return digits


def new_order_id() -> str:
    return f"LL-{uuid.uuid4().hex[:12]}"


nalo_pay_client = NaloPayClient()
