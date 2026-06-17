# PageNest

**PageNest** is an independent online bookstore built from scratch with
**Django 5**. It recreates the structure, layout and user experience of a
modern bookshop — homepage, shop with filters, product pages, cart, checkout,
user accounts, a print-on-demand service and an editable CMS — with an original
brand, colour theme and typography.

> This is an original demonstration project. All sample books, authors and
> descriptions are placeholder content written for this project. No copyrighted
> names, logos, colours or copy were taken from any real store.

---

## Tech stack

| Layer | Technology |
|---|---|
| Framework | Django 5.1 (Python 3.11+) |
| Database | SQLite for dev, PostgreSQL-ready for prod (via `DATABASE_URL`) |
| Templating | Django Templates + custom CSS (CSS custom properties theme) |
| Forms | Django Forms + `django-crispy-forms` (Bootstrap 5 pack) |
| API / AJAX | Django REST Framework (throttling), JSON endpoints for cart/search |
| Interactivity | Vanilla JS (cart updates, live search, newsletter, gallery) |
| Static files | WhiteNoise (compressed, hashed manifest in prod) |
| Images | Pillow |
| Auth | Custom user model, Argon2 password hashing |
| Payments | Stripe test-mode + Cash on Delivery; JazzCash/EasyPaisa placeholders |
| Config | `django-environ` + `.env` (no hardcoded secrets) |
| SEO | Per-page meta, Open Graph/Twitter, JSON-LD, sitemap, robots.txt |

## Theme

- **Palette:** deep emerald + charcoal with a warm terracotta accent
  (defined as CSS custom properties in `static/css/main.css` for easy re-theming).
- **Fonts:** [Fraunces](https://fonts.google.com/specimen/Fraunces) (serif
  display headings) + [Inter](https://fonts.google.com/specimen/Inter) (body),
  loaded with `preconnect` + `font-display: swap`.
- Fully responsive, mobile-first, with accessible focus states and empty-state
  illustrations.

## Features

- **Homepage** — hero, categories, featured/bestsellers/new arrivals, POD
  callout, newsletter signup.
- **Shop** — grid with category/author/price/binding/availability filters,
  sorting and pagination.
- **Category & author pages** — pre-filtered listings.
- **Product detail** — gallery, price/sale badges, stock, AJAX add-to-cart,
  star ratings, customer reviews, related books, Product JSON-LD.
- **Cart** — AJAX quantity updates, remove, promo codes (`WELCOME10`,
  `READMORE15`), live totals with free-shipping threshold.
- **Checkout** — shipping form, payment selection (COD/Stripe/placeholders),
  atomic order creation with stock decrement, confirmation page + email.
- **Accounts** — register, login/logout, password change & email reset,
  dashboard, order history, saved addresses.
- **Print-on-Demand** — service page + authenticated request form (file upload
  with validation, paper/binding/quantity specs) stored as `PODOrder`.
- **Search** — header search with live AJAX suggestions.
- **About/Contact/FAQ** — editable CMS `Page` model + contact form (honeypot)
  that emails the owner.
- **Admin** — branded, with list filters, search, inline editing for books,
  categories, orders and POD requests.

## Project structure

```
.
├── config/                 # settings (base/dev/prod), urls, wsgi/asgi
│   └── settings/
├── apps/
│   ├── core/               # home, context processors, sitemaps, seed command
│   ├── accounts/           # custom user, auth, addresses
│   ├── catalog/            # Book, Category, Author, Review
│   ├── cart/               # session cart + AJAX endpoints
│   ├── orders/             # Order, OrderItem, checkout, email signal
│   ├── pod/                # print-on-demand requests
│   └── pages/              # CMS pages, contact, newsletter
├── templates/              # all HTML templates + partials
├── static/                 # css, js, images
├── requirements/           # base/dev/prod pinned dependencies
├── .env.example
├── manage.py
├── README.md
└── SETUP_INSTRUCTIONS.md
```

## Quick start

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements/dev.txt
cp .env.example .env            # then edit SECRET_KEY etc.
python manage.py migrate
python manage.py seed_data      # sample books/categories/pages
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. See **[SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md)**
for full, copy-pasteable steps (Windows + macOS/Linux) and troubleshooting.

## Running tests

```bash
python manage.py test     # or: pytest
```

## License / content note

Code is provided as a demonstration. Replace placeholder content, keys and
branding before any production use.
