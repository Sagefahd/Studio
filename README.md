# Lens & Light Studios — Photoshoot Booking Platform

A Django web app for a photography/creative studio offering photoshoots, graphic
design, video editing, drone shoots, and 360° shoots. Customers log in with just
their phone number (OTP), pick one or more packages, pay a 50% deposit via MTN
MoMo to book, and settle the balance after the service. The owner gets a full
dashboard to manage packages, announcements, orders/payments, and view sales
analytics.

## Features

- **Phone + OTP authentication** — no passwords. Enter a number, get a code, log in.
  Ships with a `console` SMS backend (prints the OTP to your terminal — perfect
  for development/marking) and an `arkesel` backend ready for production.
- **Service catalog** — categories (Photoshoot, Graphic Design, Video Editing,
  Drone Shoot, 360° Shoot) each with multiple packages, itemized features
  (e.g. "5 edited pictures", "4 retouched photos"), pricing, images.
- **Multi-package cart & checkout** — customers can select as many packages as
  they like before checking out; collects contact phone, location, preferred
  date, and notes before an order can be placed.
- **50/50 split payments via MTN MoMo** — the app automatically calculates and
  requests half the order total at checkout (deposit), and the remaining half
  after the service is delivered (balance). Ships in **mock mode** by default
  so the whole flow works without real MTN credentials — flip one setting to
  go to MTN's sandbox, then production.
- **Announcements** — publish upcoming events/news on the homepage and a
  dedicated announcements page.
- **WhatsApp integration** — floating WhatsApp button site-wide, plus
  order-specific "message us about this order" links for both customers and
  the owner.
- **Owner dashboard** — revenue/orders/status/category charts (Chart.js),
  package & category management (create/edit/delete, feature lists), order
  & payment tracking with status updates, announcement management, and a
  customer list.
- **Django Admin** also enabled for power-user data management.

## Extra features added beyond the brief

- **Order status pipeline** (pending deposit → deposit paid → in progress →
  awaiting balance → completed / cancelled) so the owner can track every job.
- **Customer profile completion step** — new users are asked for full name,
  location, and an alternate phone number the first time they log in, before
  they're allowed to place an order.
- **Seed data command** (`seed_demo_data`) — creates 5 example categories,
  sample packages with feature lists, an announcement, and an owner login,
  so you can demo the whole app in one command.
- **Session-based cart** — no login needed to browse and add packages; login
  is only required at checkout.

## Tech stack

Django 6, SQLite (dev), Bootstrap 5 + Bootstrap Icons, Chart.js, `requests`
for the MTN MoMo API, `python-decouple` for environment-based settings.

## Getting started

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env
# Open .env and adjust SITE_NAME / WHATSAPP_NUMBER as you like.
# You do NOT need MTN MoMo or Arkesel credentials to run/demo the app —
# MOMO_MODE=mock and SMS_BACKEND=console work out of the box.

# 4. Set up the database
python manage.py migrate

# 5. Seed demo packages, categories, and an owner login
python manage.py seed_demo_data
# -> creates owner login: phone 0200000000 / password admin1234 (for /admin/)

# 6. Run the server
python manage.py runserver
```

Visit **http://127.0.0.1:8000/** for the storefront and
**http://127.0.0.1:8000/dashboard/** for the owner dashboard (log in with the
phone+OTP flow using `0200000000`, since that account is marked as owner — OTP
codes print to your terminal in `console` SMS mode).

## Project structure

```
photostudio/        Project settings, root urls
accounts/            Custom phone-based User model, OTP, login/signup views
catalog/             Service categories + packages + package features
orders/              Cart, checkout, order model
payments/            Payment model + MTN MoMo client (mock/sandbox/live)
announcements/       Announcements/events
dashboard/           Owner-only analytics + CRUD for packages/categories/
                     announcements/orders, customer list
core/                Home page, about page, shared context processor
templates/           All HTML templates (Bootstrap 5)
static/css/style.css Design tokens & styling
```

## Going live with MTN MoMo

The app ships in `MOMO_MODE=mock`, so deposits/balances are auto-approved —
useful for demos and your project defense without needing MTN credentials.
To use real MTN MoMo:

1. Register at <https://momodeveloper.mtn.com/> and subscribe to the
   **Collections** product to get a subscription key.
2. Create an API user + API key (see MTN's "sandbox provisioning" docs).
3. In `.env`, set:
   ```
   MOMO_MODE=sandbox
   MOMO_SUBSCRIPTION_KEY=your-key
   MOMO_API_USER=your-api-user-uuid
   MOMO_API_KEY=your-api-key
   ```
4. When MTN approves you for production, set `MOMO_MODE=live` and use your
   live subscription key.

The integration code lives in `payments/momo.py` and is isolated behind a
single `MomoClient` class, so switching modes doesn't require touching any
views.

## Going live with real SMS OTPs

Set `SMS_BACKEND=arkesel` and `ARKESEL_API_KEY=your-key` in `.env` (get a key
at <https://arkesel.com/>). Swap `accounts/sms.py` for a different gateway if
you'd prefer another provider — it's a single function, `send_otp_sms()`.

## Deploying

For production:
- Switch `DATABASES` in `photostudio/settings.py` to Postgres (e.g. on Azure
  Database for PostgreSQL, or Render/Railway's managed Postgres).
- Set `DEBUG=False` and a real `SECRET_KEY` and `ALLOWED_HOSTS` in `.env`.
- Run `python manage.py collectstatic` and serve `staticfiles/` via
  WhiteNoise or your web server.
- Put the whole thing behind Gunicorn + Nginx (or your existing CI/CD
  pipeline, if you're reusing your final-year-project setup).
