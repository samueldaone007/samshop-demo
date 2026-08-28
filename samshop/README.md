# SamsHop — Neon Ledger

A Django e-commerce demo for a clothing brand, styled around a "night market receipt" aesthetic.

## Setup

```bash
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate
pip install django
python manage.py migrate
python manage.py seed_stock          # loads 8 demo products with sizes/stock
python manage.py createsuperuser     # create your own admin login
python manage.py runserver
```

Visit http://127.0.0.1:8000/

## What's included

- **Models**: Category, Product, Variant (size + stock), Cart, CartItem, Order, OrderItem
- **Auth**: sign up / sign in / sign out (Django's built-in auth, styled to match)
- **Cart**: session-based for guests, tied to the account once logged in; live drawer updates via fetch/AJAX
- **Checkout**: login-required stub that turns the cart into an Order and decrements stock (no real payment gateway)
- **Admin**: full CRUD on products, categories, variants, carts, and orders at `/admin/`
- **Design system**: Neon Ledger — warm black / receipt cream / magenta / brass, Fraunces + Courier Prime, styling in `static/shop/css/style.css`

## Structure

```
samshop_project/   — Django project settings & root urls
shop/               — the main app: models, views, admin, templates
static/shop/        — CSS and JS
```

## Notes

- SECRET_KEY in settings.py is a dev placeholder — replace it before deploying anywhere real.
- Checkout is a stub: it records the order and decrements stock, but doesn't process payment.
- `seed_stock` is idempotent — safe to re-run.
