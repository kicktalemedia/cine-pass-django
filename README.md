# Cine Pass Django

A Django-based movie ticket booking application.

## Features

- Browse movies and available show dates
- User registration, login, and logout
- Select seats and showtimes
- View personal bookings
- Manage movies and carousel banners through Django admin

## Local setup

1. Create and activate a Python virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

4. Create an administrator account:

   ```bash
   python manage.py createsuperuser
   ```

5. Start the development server:

   ```bash
   python manage.py runserver
   ```

Open http://127.0.0.1:8000/ in your browser.

### Local eSewa sandbox testing

The eSewa seat-booking integration uses the eSewa ePay v2 sandbox by default. Before testing payments, obtain/use your authorized sandbox secret key and set these variables in the same PowerShell window used to start Django:

```powershell
$env:ESEWA_ENVIRONMENT = "sandbox"
$env:ESEWA_MERCHANT_CODE = "EPAYTEST"
$env:ESEWA_SECRET_KEY = "YOUR_ESewa_SANDBOX_SECRET_KEY"
$env:ESEWA_PAYMENT_URL = "https://rc-epay.esewa.com.np/api/epay/main/v2/form"
$env:ESEWA_STATUS_URL = "https://rc.esewa.com.np/api/epay/transaction/status/"
python manage.py migrate
python manage.py runserver
```

Then open the site at `http://127.0.0.1:8000/`, sign in, choose a movie and seats, and select eSewa. Keep the local Django server running until the browser returns from eSewa. The eSewa sandbox website must be reachable from your computer; localhost callbacks work through the same browser on that computer, but eSewa cannot directly access your local server from its own servers. If the sandbox host is unreachable on your network, the payment cannot be completed until connectivity is restored.

For Render, set the same sandbox variables in the service Environment settings. Never put the real secret key in source code or commit it to GitHub.

## Render deployment

- Runtime: Python
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start command: `gunicorn main.wsgi:application`

Before deploying publicly, configure a secure `SECRET_KEY`, set `DEBUG=False`, configure `ALLOWED_HOSTS`, and connect a persistent PostgreSQL database through `DATABASE_URL`. Without `DATABASE_URL`, local development uses SQLite. Do not commit secrets to GitHub.

## Notes

The application includes movie browsing and booking functionality.

## Khalti sandbox booking payments

CinePass supports Khalti KPG-2 sandbox checkout as an alternative payment method in the seat-booking flow. The server initiates payment, redirects the customer to Khalti, and verifies the returned payment with Khalti's server-side lookup API before confirming seats. Browser callback parameters alone are never treated as proof of payment.

1. Register a sandbox merchant at [Khalti Developer Merchant Portal](https://develop-admin.khalti.com/#/join/merchant).
2. Copy the sandbox `live_secret_key` from the developer merchant dashboard.
3. Set `KHALTI_SECRET_KEY` in your local environment or Render service environment. Never commit this key.
4. Keep `KHALTI_BASE_URL=https://dev.khalti.com/api/v2` for sandbox testing.
5. Run `python manage.py migrate`, start the site, sign in, select a movie and seats, and choose **Khalti (Sandbox)** at checkout.

Published sandbox test-wallet credentials:
- Khalti ID: `9800000000` to `9800000005`
- MPIN: `1111`
- OTP: `987654`

Khalti requires the amount in paisa (NPR × 100) and a minimum payment of NPR 10. Only a server-side lookup result with status `Completed` and the exact expected amount confirms the booking. See the [official Khalti Web Checkout guide](https://docs.khalti.com/khalti-epayment/).

For Render, add `KHALTI_SECRET_KEY` and `KHALTI_BASE_URL` under the service Environment settings, then deploy and ensure the build runs `python manage.py migrate`. Sandbox payments do not move real money. Production payments require a separate approved live merchant account and live credentials.
