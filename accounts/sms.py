"""
Thin SMS gateway abstraction so the OTP flow works out of the box with the
'console' backend (prints/logs the code - no external account needed) and can
be switched to 'arkesel' (or any other Ghanaian SMS aggregator) in production
by setting SMS_BACKEND=arkesel and ARKESEL_API_KEY in your .env file.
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

    logger.warning('[DEV SMS to %s] %s', phone_number, message)
    print(f"\n>>> OTP for {phone_number}: {code} (valid {settings.OTP_EXPIRY_MINUTES} min) <<<\n")
    return True
