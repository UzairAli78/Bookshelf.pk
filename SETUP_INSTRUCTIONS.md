# PageNest — Setup Instructions

These are exact, copy-pasteable steps to run **PageNest** on a fresh machine.
Commands are shown for **macOS/Linux** and **Windows (PowerShell)**.

---

## 1. Get the project

If you cloned from git:

```bash
git clone <your-repo-url> pagenest
cd pagenest
```

If you received a ZIP, unzip it and `cd` into the folder:

```bash
# macOS/Linux
unzip pagenest.zip && cd pagenest
```

```powershell
# Windows PowerShell
Expand-Archive pagenest.zip -DestinationPath pagenest
cd pagenest
```

---

## 2. Create and activate a virtual environment

You need **Python 3.11+** (`python --version` to check).

**macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

> On Debian/Ubuntu you may first need: `sudo apt install python3-venv`.

---

## 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements/dev.txt
```

---

## 4. Configure environment variables

Copy the example file and edit it:

**macOS/Linux:**

```bash
cp .env.example .env
```

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

Open `.env` and fill in the values. Every variable:

| Variable | What it is | Required? |
|---|---|---|
| `SECRET_KEY` | Long random string for cryptographic signing. Generate one (below). | **Yes** |
| `DEBUG` | `True` for local dev, `False` in production. | Yes |
| `ALLOWED_HOSTS` | Comma-separated hostnames. `localhost,127.0.0.1` for dev. | Yes |
| `DATABASE_URL` | DB connection string. Omit to use SQLite automatically. For Postgres: `postgres://user:pass@host:5432/dbname`. | No (dev) |
| `EMAIL_BACKEND` | Email transport. Default prints emails to the console. | No |
| `EMAIL_HOST` / `EMAIL_PORT` / `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` / `EMAIL_USE_TLS` | SMTP settings for real email. | Only for real email |
| `DEFAULT_FROM_EMAIL` | "From" address on outgoing email. | No |
| `ORDER_NOTIFICATION_EMAIL` | Where contact-form messages are sent. | No |
| `STRIPE_PUBLISHABLE_KEY` / `STRIPE_SECRET_KEY` | Stripe **test-mode** keys. Dummy values work for the demo. | No |
| `JAZZCASH_MERCHANT_ID` / `EASYPAISA_STORE_ID` | Placeholders for local gateways (TODO integrations). | No |
| `SECURE_SSL_REDIRECT` / `SECURE_HSTS_SECONDS` / `CSRF_TRUSTED_ORIGINS` | Production HTTPS hardening (ignored in dev). | Prod only |
| `USE_S3` + `AWS_*` | Optional remote media storage via django-storages. | No |

Generate a `SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Paste the output as the `SECRET_KEY` value in `.env`.

---

## 5. Apply database migrations

```bash
python manage.py migrate
```

---

## 6. Create a superuser (admin account)

```bash
python manage.py createsuperuser
```

Follow the prompts for username, email and password. You'll use this to log in
at <http://127.0.0.1:8000/admin/>.

---

## 7. Load sample data

This adds original placeholder books, authors, categories and CMS pages so the
site isn't empty:

```bash
python manage.py seed_data
```

Re-running is safe (idempotent). To wipe catalog data first: `python manage.py seed_data --flush`.

---

## 8. Collect static files

Required when `DEBUG=False`; harmless in dev:

```bash
python manage.py collectstatic --noinput
```

---

## 9. Run the development server

```bash
python manage.py runserver
```

Open **<http://127.0.0.1:8000/>** in your browser.
Admin: **<http://127.0.0.1:8000/admin/>**.

---

## 10. Running the tests

```bash
python manage.py test
# or, with pytest:
pytest
```

---

## Troubleshooting

**`Port 8000 is already in use`**
Run on another port, or stop the other process:

```bash
python manage.py runserver 8001
# macOS/Linux: find & kill the process on 8000
lsof -ti:8000 | xargs kill -9
```

**`no such table` / `relation does not exist`**
You skipped migrations. Run `python manage.py migrate`. If you changed models,
run `python manage.py makemigrations` first.

**`SECRET_KEY` / missing env var errors**
Make sure you copied `.env.example` to `.env` and filled in `SECRET_KEY`. In
production, also set `ALLOWED_HOSTS`.

**Pillow fails to install (Windows)**
Upgrade pip/setuptools first: `python -m pip install --upgrade pip setuptools wheel`,
then `pip install -r requirements/dev.txt`. Pillow ships prebuilt wheels for
supported Python versions, so a recent Python 3.11/3.12 avoids compilation.

**`venv` activation blocked on Windows PowerShell**
Allow scripts for the current user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

**Static files 404 in production**
Run `collectstatic` and confirm `DEBUG=False` uses WhiteNoise
(`CompressedManifestStaticFilesStorage`) — it's configured in `config/settings/prod.py`.

**Emails not sending**
The default backend prints emails to the terminal. To send real email, set the
`EMAIL_*` variables in `.env` and switch `EMAIL_BACKEND` to
`django.core.mail.backends.smtp.EmailBackend`.

**Using PostgreSQL**
Set `DATABASE_URL=postgres://user:password@localhost:5432/pagenest` in `.env`,
create the database, then run `python manage.py migrate`.

**Promo codes**
Try `WELCOME10` (10% off) or `READMORE15` (15% off) on the cart page.
