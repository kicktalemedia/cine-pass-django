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

The application currently includes movie browsing and booking functionality. Payment gateway integration is not included in this repository yet.
