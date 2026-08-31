# Nalo Solutions Integration Notes

This documents exactly what's wired up, what's confirmed against real Nalo
sources, and what you still need to verify once you have a merchant account.
Keep this file until the integration is fully live-tested, then feel free to
delete it.

## What's already wired up

- **OTP / SMS** — `accounts/sms.py` has a `nalo` backend. Set
  `SMS_BACKEND=nalo` plus `NALO_SMS_USERNAME` / `NALO_SMS_PASSWORD` /
  `NALO_SMS_SENDER_ID` in `.env` to use it. Falls back to printing to the
  console (with a warning) if credentials are missing, so nothing crashes.
- **Payments** — `payments/nalo_pay.py` has a full client. Set
  `PAYMENT_PROVIDER=nalo`, `NALO_PAYMENT_MODE=live`, and the
  `NALO_MERCHANT_ID` / `NALO_PAYMENT_USERNAME` / `NALO_PAYMENT_PASSWORD` /
  `NALO_PAYMENT_CALLBACK_URL` values in `.env`.
- **Payment callback webhook** — `payments/views.py:nalo_payment_callback`,
  mounted at `/payments/callback/nalo/`. This is what `NALO_PAYMENT_CALLBACK_URL`
  should point to (with your real domain once deployed).
- **Network routing** — the payment form now asks which network to charge
  (MTN / Vodafone / AirtelTigo), pre-selected by guessing from the phone
  number's prefix (`payments/nalo_pay.py:guess_network`). The guess isn't
  authoritative (number portability exists) — the customer can change it.
- Both integrations default to **mock mode**, so the app works exactly as
  before (console OTPs, instant mock payments) until you flip the settings.

## What's confirmed, and from where

Nalo's actual API reference lives behind a private Postman collection
(`documenter.getpostman.com`) that's only viewable once you have a merchant
account — it's not publicly indexed, so I couldn't read it directly. What's
implemented here is based on Nalo's own **published integration packages**,
which are a reliable second-best source since Nalo's own account maintains
them:

- `djangopayplus` on PyPI (published by the `nalosolutions` account,
  support email `noc@nalosolutions.com`) confirms the **payment** field
  names: `order_id`, `customerName`, `amount` (plain decimal, no currency
  symbol), `item_desc`, plus merchant `id`/`username`/`password` auth, and
  a callback shape like `{"status": true, "transactionID": ..., "amount": ...}`
  on success.
- `nunyakata` (a third-party Python wrapper explicitly targeting Nalo)
  confirms the same shape plus `customer_number`, `payby` (`MTN` /
  `VODAFONE` / `AIRTELTIGO`), and `callback_url`.
- Nalo's own GitHub org publishes an SMS SDK confirming **SMS** auth is
  `username`/`password` with `source` (sender ID), `destination`, `message`.

## What's still a placeholder — verify these before going live

1. **`NALO_PAYMENT_BASE_URL`** and **`NALO_SMS_BASE_URL`** in `.env` — the
   literal endpoint paths are my best guess based on Nalo's typical URL
   patterns, not confirmed from the private docs. Update these two values
   (no code changes needed) once you see the real ones in your Postman
   collection.
2. **Exact JSON key casing** — e.g. whether it's `customerNumber` or
   `customer_number`, `status` or `Status`. The client code in
   `payments/nalo_pay.py` and the callback handler in
   `payments/views.py:nalo_payment_callback` both read the payload
   defensively (checking a few likely spellings) so a mismatch won't
   necessarily break things, but you should still confirm and simplify once
   you know the real shape.
3. **Whether payment requests are POST + JSON** — most Ghanaian aggregator
   APIs of this era are, but some legacy Nalo endpoints (their classic bulk
   SMS gateway in particular) are GET-based with query params. If your
   sandbox rejects the JSON POST, that's the first thing to try switching.
4. **The SMS OTP flow specifically** — Nalo doesn't have a distinct "OTP
   API"; OTP here just means sending a short SMS through their regular SMS
   gateway, same as any other message. Nothing OTP-specific to configure
   beyond the SMS settings above.

## How to get the real details

Go to nalosolutions.com → **Payment Solutions** → **Get Started** (or the
**Contact Us** page) and request a merchant account for Payment API + SMS
API access. They'll issue:

- SMS username/password + sender ID approval
- A payment merchant ID + username/password
- An invite to their private Postman collection with the exact endpoint
  URLs, required headers, and full request/response examples

Once you have that, test in their sandbox first, update the two `_BASE_URL`
settings if they differ from the placeholders, and flip
`SMS_BACKEND=nalo` / `PAYMENT_PROVIDER=nalo` + `NALO_PAYMENT_MODE=live`.
