"""
MTN MoMo Collections API integration.

Modes controlled by settings.MOMO_MODE:
  'mock'    - No real API calls; every "request to pay" is instantly marked
              successful, so the whole checkout/deposit/balance flow works
              end-to-end before you have MTN credentials.
  'sandbox' - Talks to https://sandbox.momodeveloper.mtn.com using your
              MOMO_SUBSCRIPTION_KEY / MOMO_API_USER / MOMO_API_KEY.
  'live'    - Same flow against the production MTN endpoint.

To go live:
  1. Register at https://momodeveloper.mtn.com/ and subscribe to the
     "Collections" product to get a primary subscription key.
  2. Create an API user + API key (see MTN docs "Sandbox provisioning").
  3. Put those values plus MOMO_MODE=sandbox in your .env file.
  4. When MTN approves you for production, switch MOMO_MODE=live and use
     your live subscription key.
"""
import uuid

import requests
from django.conf import settings


class MomoError(Exception):
    pass


class MomoClient:
    def __init__(self):
        self.mode = settings.MOMO_MODE
        self.base_url = settings.MOMO_BASE_URL
        self.subscription_key = settings.MOMO_SUBSCRIPTION_KEY
        self.api_user = settings.MOMO_API_USER
        self.api_key = settings.MOMO_API_KEY
        self.target_env = settings.MOMO_TARGET_ENVIRONMENT

    def _get_access_token(self):
        url = f"{self.base_url}/collection/token/"
        resp = requests.post(
            url,
            auth=(self.api_user, self.api_key),
            headers={'Ocp-Apim-Subscription-Key': self.subscription_key},
            timeout=15,
        )
        if not resp.ok:
            raise MomoError(f"Could not obtain MoMo access token: {resp.status_code} {resp.text}")
        return resp.json()['access_token']

    def request_to_pay(self, phone_number: str, amount, currency='GHS', payer_message='', payee_note=''):
        if self.mode == 'mock':
            return str(uuid.uuid4())

        reference_id = str(uuid.uuid4())
        token = self._get_access_token()
        url = f"{self.base_url}/collection/v1_0/requesttopay"
        payload = {
            "amount": str(amount),
            "currency": currency if self.mode == 'live' else 'EUR',  # sandbox only supports EUR
            "externalId": reference_id,
            "payer": {"partyIdType": "MSISDN", "partyId": phone_number},
            "payerMessage": payer_message[:160],
            "payeeNote": payee_note[:160],
        }
        headers = {
            'Authorization': f'Bearer {token}',
            'X-Reference-Id': reference_id,
            'X-Target-Environment': self.target_env,
            'Ocp-Apim-Subscription-Key': self.subscription_key,
            'Content-Type': 'application/json',
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=15)
        if resp.status_code != 202:
            raise MomoError(f"MoMo requesttopay failed: {resp.status_code} {resp.text}")
        return reference_id

    def check_status(self, reference_id: str) -> str:
        if self.mode == 'mock':
            return 'SUCCESSFUL'

        token = self._get_access_token()
        url = f"{self.base_url}/collection/v1_0/requesttopay/{reference_id}"
        headers = {
            'Authorization': f'Bearer {token}',
            'X-Target-Environment': self.target_env,
            'Ocp-Apim-Subscription-Key': self.subscription_key,
        }
        resp = requests.get(url, headers=headers, timeout=15)
        if not resp.ok:
            raise MomoError(f"MoMo status check failed: {resp.status_code} {resp.text}")
        return resp.json().get('status', 'PENDING')


momo_client = MomoClient()
