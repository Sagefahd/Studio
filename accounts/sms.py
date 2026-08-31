"""
Thin SMS gateway abstraction so the OTP flow works out of the box with the
'console' backend (prints/logs the code - no external account needed) and can
be switched to 'arkesel' or 'nalo' in production by setting SMS_BACKEND and
the matching credentials in your .env file.
"""
import logging

import requests
from django.conf import settings

logger = logging.getLogger('accounts.sms')


def send_otp_sms(phone_number: str, code: str) -> bool:
    message = f"Your {settings.SITE_NAME} verification code is {code}. It expires in {settings.OTP_EXPIRY_MINUTES} minutes."

    if settings.SMS_BACKEND == 'arkesel':
        try:
            resp = requests.get(
                'https://sms.arkesel.com/sms/api',
                params={
                    'action': 'send-sms',
                    'api_key': settings.ARKESEL_API_KEY,
                    'to': phone_number,
                    'from': settings.ARKESEL_SENDER_ID,
                    'sms': message,
                },
                timeout=10,
            )
            logger.info('Arkesel SMS response: %s', resp.text)
            return resp.ok
        except requests.RequestException as exc:
            logger.error('Arkesel SMS failed: %s', exc)
            return False

    if settings.SMS_BACKEND == 'nalo':
        return _send_via_nalo(phone_number, message)

    logger.warning('[DEV SMS to %s] %s', phone_number, message)
    print(f"\n>>> OTP for {phone_number}: {code} (valid {settings.OTP_EXPIRY_MINUTES} min) <<<\n")
    return True


def _send_via_nalo(phone_number: str, message: str) -> bool:
    """
    Send via Nalo Solutions' Bulk SMS API.

    Field names (username, password, source/sender ID, destination, message)
    are confirmed from Nalo's own published SDKs (their Java SDK and the
    djangopayplus package they maintain on PyPI both use this shape). The
    exact endpoint path in NALO_SMS_BASE_URL is a best-effort placeholder --
    confirm it against the Postman collection Nalo gives you at signup and
    update settings.NALO_SMS_BASE_URL (no code change needed) if it differs.
    See NALO_INTEGRATION.md for details.
    """
    if not settings.NALO_SMS_USERNAME or not settings.NALO_SMS_PASSWORD:
        logger.error('SMS_BACKEND=nalo but NALO_SMS_USERNAME/PASSWORD are not set. '
                      'Falling back to console output so nothing crashes.')
        print(f"\n>>> [NALO SMS NOT CONFIGURED] Would send to {phone_number}: {message} <<<\n")
        return False

    payload = {
        'username': settings.NALO_SMS_USERNAME,
        'password': settings.NALO_SMS_PASSWORD,
        'source': settings.NALO_SMS_SENDER_ID,
        'destination': phone_number,
        'message': message,
        'dlr': '1',
    }
    try:
        resp = requests.post(settings.NALO_SMS_BASE_URL, json=payload, timeout=15)
        logger.info('Nalo SMS response [%s]: %s', resp.status_code, resp.text)
        return resp.ok
    except requests.RequestException as exc:
        logger.error('Nalo SMS request failed: %s', exc)
        return False
