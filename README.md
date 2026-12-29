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

## Render deployment

- Runtime: Python
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start command: `gunicorn main.wsgi:application`

Before deploying publicly, configure a secure `SECRET_KEY`, set `DEBUG=False`, configure `ALLOWED_HOSTS`, and use persistent production storage/database. The current project settings use SQLite and need production hardening. Do not commit secrets to GitHub.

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
