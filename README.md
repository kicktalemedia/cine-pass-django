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

## Khalti sandbox payment demo

The repository includes a **Khalti payment demo integration** for sandbox testing only. It uses a fixed NPR 10.00 (1000 paisa) test transaction and verifies the returned payment reference with Khalti's lookup API. It does not create or confirm a movie booking and must not be used as the production booking payment flow.

1. Obtain a Khalti sandbox secret key from your Khalti merchant dashboard.
2. Set it as an environment variable named `KHALTI_SECRET_KEY`. Do not commit the key to GitHub.
3. Install dependencies with `pip install -r requirements.txt`.
4. Run the Django server and open `/payments/khalti-demo/`.
5. Click the sandbox demo payment button and complete the transaction using Khalti's sandbox test credentials.

The demo uses Khalti's sandbox API base URL: `https://dev.khalti.com/api/v2`. For Render, add `KHALTI_SECRET_KEY` under the service's Environment settings. This demo integration is separate from seat booking and requires further work before it can be used for real bookings or production payments.
