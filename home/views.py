from django.shortcuts import redirect, render

import base64
import hashlib
import hmac
import json
from decimal import Decimal
import requests
from django.db import transaction
from django.urls import reverse
from django.conf import settings
from pathlib import Path
from types import SimpleNamespace
from .models import Movie
from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Movie, Booking, EsewaPaymentOrder, SeatHold
from django.contrib import messages
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import Booking  # Replace with your actual Booking model name
from django.utils import timezone
from datetime import timedelta
import datetime
from .models import CarouselBanner  # Import the CarouselBanner model
import re
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.shortcuts import render, redirect

def home(request):
    today = timezone.now().date()  
    date_tabs = [
        {'label': 'TODAY', 'date_str': today.strftime('%Y-%m-%d'), 'date_obj': today},
        {'label': 'TOMM', 'date_str': (today + timedelta(days=1)).strftime('%Y-%m-%d'), 'date_obj': today + timedelta(days=1)},
        {'label': (today + timedelta(days=2)).strftime('%d %b').upper(), 'date_str': (today + timedelta(days=2)).strftime('%Y-%m-%d'), 'date_obj': today + timedelta(days=2)},
        {'label': (today + timedelta(days=3)).strftime('%d %b').upper(), 'date_str': (today + timedelta(days=3)).strftime('%Y-%m-%d'), 'date_obj': today + timedelta(days=3)},
    ]
    
    selected_date_str = request.GET.get('date', today.strftime('%Y-%m-%d'))
    selected_date = datetime.datetime.strptime(selected_date_str, '%Y-%m-%d').date()
    
    movies = Movie.objects.filter(
        showing_start__lte=selected_date,
        showing_end__gte=selected_date
    )
    
    # Use database banners only when their image files are actually present.
    # Render may have database rows left over from a local development setup
    # whose uploaded media files were never deployed.
    database_banners = list(CarouselBanner.objects.filter(
        showing_start__lte=selected_date,
        showing_end__gte=selected_date
    ))

    if not database_banners:
        database_banners = list(CarouselBanner.objects.all())

    media_root = Path(settings.MEDIA_ROOT)
    carousel_banners = [
        banner for banner in database_banners
        if banner.image and (media_root / banner.image.name).is_file()
    ]

    # If database image paths are broken or there are no banner rows,
    # display the actual image files bundled in the GitHub repository.
    if not carousel_banners:
        carousel_dir = media_root / "carousel"
        supported_images = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
        carousel_banners = [
            SimpleNamespace(
                title="Now Showing",
                subtitle="Discover movies at CinePass",
                image=SimpleNamespace(url=f"{settings.MEDIA_URL}carousel/{image.name}"),
            )
            for image in sorted(carousel_dir.iterdir(), key=lambda item: item.name.lower())
            if image.is_file() and image.suffix.lower() in supported_images
        ] if carousel_dir.exists() else []

    return render(request, 'index.html', {
        'movies': movies,
        'carousel_banners': carousel_banners,
        'date_tabs': date_tabs,
        'selected_date': selected_date_str
    })


# @login_required
def movies_page(request):
    today = timezone.now().date()
    
    date_tabs = [
        {'label': 'TODAY', 'date_str': today.strftime('%Y-%m-%d'), 'date_obj': today},
        {'label': 'TOMM', 'date_str': (today + timedelta(days=1)).strftime('%Y-%m-%d'), 'date_obj': today + timedelta(days=1)},
        {'label': (today + timedelta(days=2)).strftime('%d %b').upper(), 'date_str': (today + timedelta(days=2)).strftime('%Y-%m-%d'), 'date_obj': today + timedelta(days=2)},
        {'label': (today + timedelta(days=3)).strftime('%d %b').upper(), 'date_str': (today + timedelta(days=3)).strftime('%Y-%m-%d'), 'date_obj': today + timedelta(days=3)},
    ]

    selected_date_str = request.GET.get('date', today.strftime('%Y-%m-%d'))
    selected_date = datetime.datetime.strptime(selected_date_str, '%Y-%m-%d').date()

    # Use date range filter instead of exact match
    movies = Movie.objects.filter(
        showing_start__lte=selected_date,
        showing_end__gte=selected_date,
      
    )

    return render(request, 'movies.html', {
        'movies': movies,
        'date_tabs': date_tabs,
        'selected_date': selected_date_str,
    })


def about(request):
    return render(request, 'about.html')


@login_required(login_url='login')
def bookings(request):
    # Retrieve only the logged-in user's bookings
    user_bookings = Booking.objects.filter(user=request.user).select_related('movie').order_by('-booked_at')

    return render(request, 'bookings.html', {
        'bookings': user_bookings
    })

@login_required
def seats(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    return render(request, 'seats.html', {'movie': movie})


EMAIL_RE = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

def validate_login(email, password):
    errors = {}
    em = email.strip().lower() if email else ''
    
    # Email
    if not em:
        errors['email'] = 'Email is required'
    elif not EMAIL_RE.match(em):
        errors['email'] = 'Enter a valid email address'
    
    # Password
    if not password:
        errors['password'] = 'Password is required'
    
    # Only check credentials if format is valid
    if not errors:
        user = authenticate(request=None, username=em, password=password)
        if user is None:
            # Generic message (don't reveal if email exists)
            errors['credentials'] = 'Invalid email or password'
        elif not user.is_active:
            errors['credentials'] = 'This account has been deactivated'
    
    return errors


def login_page(request):
    next_url = request.GET.get('next') or request.POST.get('next') or 'home'
    
    if request.method == 'POST':
        email = request.POST.get('email', '')
        password = request.POST.get('password', '')
        
        errors = validate_login(email, password)
        
        if not errors:
            user = authenticate(request=request, username=email.strip().lower(), password=password)
            if user:
                login(request, user)
                return redirect(next_url)
            # Fallback (shouldn't hit if validate_login works)
            errors['credentials'] = 'Invalid email or password'
        
        return render(request, 'login.html', {
            'errors': errors,
            'form_data': {'email': email},
            'next': next_url
        })
    
    return render(request, 'login.html', {'next': next_url})

NAME_RE = re.compile(r'^[A-Za-z\s\-\'\.]{2,50}$')
EMAIL_RE = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
WEAK_PASSWORDS = {
    'password', '123456', '12345678', '123456789', '1234567890',
    'qwerty', 'abc123', 'password1', 'admin', 'welcome',
    'letmein', 'monkey', 'dragon', 'master', 'hello',
    'password123', 'qwerty123', 'admin123', 'welcome123',
}

def validate_signup(first_name, last_name, email, password, confirm_password):
    errors = {}
    fn = first_name.strip() if first_name else ''
    ln = last_name.strip() if last_name else ''
    em = email.strip().lower() if email else ''
    
    # First name
    if not fn:
        errors['first_name'] = 'First name is required'
    elif not NAME_RE.match(fn):
        errors['first_name'] = 'Only letters, spaces, hyphens, apostrophes, dots (2-50 chars)'
    
    # Last name
    if not ln:
        errors['last_name'] = 'Last name is required'
    elif not NAME_RE.match(ln):
        errors['last_name'] = 'Only letters, spaces, hyphens, apostrophes, dots (2-50 chars)'
    
    # Email
    if not em:
        errors['email'] = 'Email is required'
    elif not EMAIL_RE.match(em):
        errors['email'] = 'Enter a valid email address'
    elif User.objects.filter(username__iexact=em).exists():
        errors['email'] = 'An account with this email already exists'
    
    # Password
    if not password:
        errors['password'] = 'Password is required'
    else:
        if len(password) < 8:
            errors['password'] = 'Password must be at least 8 characters'
        elif not re.search(r'[a-z]', password):
            errors['password'] = 'Must contain at least one lowercase letter'
        elif not re.search(r'[A-Z]', password):
            errors['password'] = 'Must contain at least one uppercase letter'
        elif not re.search(r'\d', password):
            errors['password'] = 'Must contain at least one number'
        elif not re.search(r'[@$!%*?&]', password):
            errors['password'] = 'Must contain at least one special character (@$!%*?&)'
        elif password.lower() in WEAK_PASSWORDS:
            errors['password'] = 'This password is too common. Choose a stronger one'
        elif fn and fn.lower() in password.lower():
            errors['password'] = 'Password cannot contain your first name'
        elif ln and ln.lower() in password.lower():
            errors['password'] = 'Password cannot contain your last name'
        elif em and em.split('@')[0].lower() in password.lower():
            errors['password'] = 'Password cannot contain your email username'
    
    # Confirm password
    if not confirm_password:
        errors['confirm_password'] = 'Please confirm your password'
    elif password != confirm_password:
        errors['confirm_password'] = 'Passwords do not match'
    
    return errors


def signup_page(request):
    next_url = request.GET.get('next') or 'home'
    
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        errors = validate_signup(first_name, last_name, email, password, confirm_password)
        
        if not errors:
            user = User.objects.create_user(
                username=email.strip().lower(),
                email=email.strip().lower(),
                password=password,
                first_name=first_name.strip(),
                last_name=last_name.strip()
            )
            login(request, user)
            return redirect(next_url)
        
        # Return errors + preserve form data
        return render(request, 'signup.html', {
            'errors': errors,
            'form_data': {
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
            },
            'next': request.POST.get('next') or request.GET.get('next') or ''
        })
    
    # GET request
    return render(request, 'signup.html', {'next': next_url})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')
    return redirect('home')

# views.py

def get_seat_info(row_label):
    """Returns price and category name based on the row."""
    if row_label in ['A', 'B']:
        return 200, 'Standard'
    elif row_label in ['C', 'D']:
        return 250, 'Premium'
    return 350, 'VIP'


def _esewa_signature(message):
    import base64
    import hashlib
    import hmac
    secret = getattr(settings, "ESEWA_SECRET_KEY", "")
    if not secret:
        raise ValueError("eSewa secret key is not configured.")
    digest = hmac.new(secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).digest()
    return base64.b64encode(digest).decode("utf-8")


def _amount_value(value):
    from decimal import Decimal, InvalidOperation
    try:
        return Decimal(str(value).replace(",", "")).quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError, ValueError):
        return None


def _decode_esewa_response(encoded_data):
    import base64
    import json
    raw = str(encoded_data or "").replace(" ", "+")
    raw += "=" * (-len(raw) % 4)
    decoded = base64.b64decode(raw).decode("utf-8")
    payload = json.loads(decoded)
    if not isinstance(payload, dict):
        raise ValueError("Invalid eSewa response.")
    return payload


def _verify_esewa_response_signature(payload):
    import hmac
    signed_names = payload.get("signed_field_names", "")
    required = {"status", "total_amount", "transaction_uuid", "product_code"}
    names = [name.strip() for name in signed_names.split(",") if name.strip()]
    if not required.issubset(set(names)) or not payload.get("signature"):
        return False
    message = ",".join(f"{name}={payload.get(name, '')}" for name in names)
    expected = _esewa_signature(message)
    return hmac.compare_digest(expected, str(payload["signature"]))


@login_required(login_url='login')
def seats(request, movie_id):
    from decimal import Decimal
    import uuid
    from .models import EsewaPaymentOrder

    movie = get_object_or_404(Movie, id=movie_id)
    showtimes = [t for t in [movie.showtime_1, movie.showtime_2, movie.showtime_3] if t]
    selected_showtime = request.GET.get('showtime', showtimes[0] if showtimes else '')

    if request.method == 'POST':
        selected_seats = list(dict.fromkeys(request.POST.getlist('seats')))
        showtime = request.POST.get('showtime', '')

        if not selected_seats:
            messages.error(request, "Please select at least one seat.")
            return redirect('seats', movie_id=movie.id)
        if showtime not in showtimes:
            messages.error(request, "Please select a valid showtime.")
            return redirect('seats', movie_id=movie.id)

        valid_seats = {f"{row}{number}" for row in "ABCDE" for number in range(1, 9)}
        if any(seat not in valid_seats for seat in selected_seats):
            messages.error(request, "Invalid seat selection.")
            return redirect('seats', movie_id=movie.id)

        active_since = timezone.now() - timedelta(minutes=15)
        total = sum((Decimal(str(get_seat_info(seat[0])[0])) for seat in selected_seats), Decimal("0.00"))

        # A unique database constraint on SeatHold is the final protection against
        # two users reserving the same seat at nearly the same time (SQLite or PostgreSQL).
        try:
            with transaction.atomic():
                Movie.objects.select_for_update().get(pk=movie.pk)
                SeatHold.objects.filter(
                    movie=movie, showtime=showtime, expires_at__lte=timezone.now()
                ).delete()

                already_booked = set(Booking.objects.filter(
                    movie=movie, showtime=showtime, seat_number__in=selected_seats
                ).values_list('seat_number', flat=True))
                held_seats = set(SeatHold.objects.filter(
                    movie=movie, showtime=showtime,
                    seat_number__in=selected_seats,
                    expires_at__gt=timezone.now(),
                ).values_list('seat_number', flat=True))
                # Keep pending orders created before this seat-hold model was deployed
                # unavailable for their original 15-minute hold window.
                legacy_orders = EsewaPaymentOrder.objects.filter(
                    movie=movie, showtime=showtime, status='PENDING',
                    created_at__gte=active_since,
                )
                for legacy_order in legacy_orders:
                    held_seats.update(legacy_order.seat_numbers or [])

                if already_booked.intersection(selected_seats) or held_seats.intersection(selected_seats):
                    raise ValueError("One or more selected seats are no longer available. Please choose again.")

                payment_method = request.POST.get("payment_method", "khalti").strip().lower()
                if payment_method not in {"esewa", "khalti"}:
                    raise ValueError("Please choose a valid payment method.")
                order = EsewaPaymentOrder.objects.create(
                    payment_provider=payment_method.upper(),
                    user=request.user,
                    movie=movie,
                    showtime=showtime,
                    seat_numbers=selected_seats,
                    total_price=total,
                    transaction_uuid=f"CP-{uuid.uuid4().hex}",
                )
                SeatHold.objects.bulk_create([
                    SeatHold(
                        movie=movie,
                        showtime=showtime,
                        seat_number=seat_id,
                        order=order,
                        expires_at=timezone.now() + timedelta(minutes=30),
                    )
                    for seat_id in selected_seats
                ])
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect('seats', movie_id=movie.id)
        except Exception:
            messages.error(request, "Those seats could not be reserved. Please refresh and try again.")
            return redirect('seats', movie_id=movie.id)


        if payment_method == "khalti":
            secret_key = getattr(settings, "KHALTI_SECRET_KEY", "")
            base_url = getattr(settings, "KHALTI_BASE_URL", "https://dev.khalti.com/api/v2").rstrip("/")
            if not secret_key:
                order.status = "FAILED"
                order.save(update_fields=["status"])
                SeatHold.objects.filter(order=order).delete()
                messages.error(request, "Khalti sandbox is not configured. Add KHALTI_SECRET_KEY in your environment.")
                return redirect("seats", movie_id=movie.id)
            amount_paisa = int((order.total_price * Decimal("100")).quantize(Decimal("1")))
            try:
                response = requests.post(
                    f"{base_url}/epayment/initiate/",
                    headers={"Authorization": f"Key {secret_key}", "Content-Type": "application/json"},
                    json={
                        "return_url": request.build_absolute_uri(reverse("khalti_return")),
                        "website_url": request.build_absolute_uri("/"),
                        "amount": amount_paisa,
                        "purchase_order_id": order.transaction_uuid,
                        "purchase_order_name": f"CinePass - {movie.title}",
                        "customer_info": {
                            "name": request.user.get_full_name() or request.user.username,
                            "email": request.user.email or "",
                        },
                    },
                    timeout=20,
                )
                response.raise_for_status()
                khalti_data = response.json()
                payment_url = khalti_data.get("payment_url")
                pidx = khalti_data.get("pidx")
                if not payment_url or not pidx:
                    raise ValueError("Khalti did not return a payment URL and payment ID.")
                order.khalti_pidx = pidx
                order.save(update_fields=["khalti_pidx"])
                return redirect(payment_url)
            except Exception:
                order.status = "FAILED"
                order.save(update_fields=["status"])
                SeatHold.objects.filter(order=order).delete()
                messages.error(request, "Could not start Khalti sandbox payment. Check the merchant key and try again.")
                return redirect("seats", movie_id=movie.id)

        if not getattr(settings, "ESEWA_SECRET_KEY", "") or not getattr(settings, "ESEWA_MERCHANT_CODE", ""):
            order.status = 'FAILED'
            order.save(update_fields=['status'])
            SeatHold.objects.filter(order=order).delete()
            messages.error(request, "eSewa is not configured. Please contact the site administrator.")
            return redirect('seats', movie_id=movie.id)

        payment_url = getattr(settings, "ESEWA_PAYMENT_URL", "")
        if not payment_url:
            order.status = 'FAILED'
            order.save(update_fields=['status'])
            SeatHold.objects.filter(order=order).delete()
            messages.error(request, "eSewa payment URL is not configured.")
            return redirect('seats', movie_id=movie.id)

        total_text = format(total, ".2f")
        payment_fields = {
            "amount": total_text,
            "tax_amount": "0",
            "product_service_charge": "0",
            "product_delivery_charge": "0",
            "total_amount": total_text,
            "transaction_uuid": order.transaction_uuid,
            "product_code": settings.ESEWA_MERCHANT_CODE,
            "success_url": request.build_absolute_uri(reverse("esewa_success")),
            "failure_url": request.build_absolute_uri(reverse("esewa_failure")),
            "signed_field_names": "total_amount,transaction_uuid,product_code",
        }
        payment_fields["signature"] = _esewa_signature(
            f"total_amount={total_text},transaction_uuid={order.transaction_uuid},product_code={settings.ESEWA_MERCHANT_CODE}"
        )
        return render(request, "esewa_payment.html", {
            "order": order,
            "payment_url": payment_url,
            "payment_fields": payment_fields,
        })

    active_since = timezone.now() - timedelta(minutes=15)
    booked_seats = set(Booking.objects.filter(
        movie=movie, showtime=selected_showtime
    ).values_list('seat_number', flat=True))
    booked_seats.update(SeatHold.objects.filter(
        movie=movie, showtime=selected_showtime,
        expires_at__gt=timezone.now(),
    ).values_list('seat_number', flat=True))
    # Legacy pending orders are included during rollout; new orders use SeatHold rows.
    active_orders = EsewaPaymentOrder.objects.filter(
        movie=movie, showtime=selected_showtime, status='PENDING', created_at__gte=active_since
    )
    for order in active_orders:
        booked_seats.update(order.seat_numbers or [])

    rows = ['A', 'B', 'C', 'D', 'E']
    seat_grid = []
    for row in rows:
        price, category = get_seat_info(row)
        row_seats = []
        for number in range(1, 9):
            seat_id = f"{row}{number}"
            row_seats.append({
                'id': seat_id,
                'price': price,
                'category': category,
                'booked': seat_id in booked_seats
            })
        seat_grid.append({'row': row, 'seats': row_seats})

    return render(request, 'seats.html', {
        'movie': movie,
        'showtimes': showtimes,
        'selected_showtime': selected_showtime,
        'seat_grid': seat_grid,
    })


def esewa_success(request):
    import requests
    from django.db import transaction
    from django.urls import reverse
    from .models import EsewaPaymentOrder

    try:
        payload = _decode_esewa_response(request.GET.get("data", ""))
        if not _verify_esewa_response_signature(payload):
            messages.error(request, "eSewa response signature could not be verified.")
            return redirect("home")

        order = get_object_or_404(EsewaPaymentOrder, transaction_uuid=payload.get("transaction_uuid", ""))
        if payload.get("product_code") != settings.ESEWA_MERCHANT_CODE:
            messages.error(request, "Payment merchant details did not match.")
            return redirect("home")
        if _amount_value(payload.get("total_amount")) != order.total_price.quantize(__import__("decimal").Decimal("0.01")):
            messages.error(request, "Payment amount did not match this booking.")
            return redirect("home")
        if payload.get("status") != "COMPLETE":
            messages.warning(request, "eSewa has not marked this payment as complete.")
            return redirect("bookings")

        status_url = getattr(settings, "ESEWA_STATUS_URL", "")
        if not status_url:
            messages.error(request, "eSewa status verification URL is not configured.")
            return redirect("home")
        status_response = requests.get(status_url, params={
            "product_code": settings.ESEWA_MERCHANT_CODE,
            "total_amount": format(order.total_price, ".2f"),
            "transaction_uuid": order.transaction_uuid,
        }, timeout=20)
        status_response.raise_for_status()
        verification = status_response.json()
        if verification.get("status") != "COMPLETE":
            messages.error(request, "eSewa could not confirm this payment. Your booking is not confirmed.")
            return redirect("home")
        if verification.get("transaction_uuid") != order.transaction_uuid:
            messages.error(request, "eSewa transaction ID did not match.")
            return redirect("home")
        if verification.get("product_code") != settings.ESEWA_MERCHANT_CODE:
            messages.error(request, "eSewa merchant code did not match.")
            return redirect("home")
        if _amount_value(verification.get("total_amount")) != order.total_price.quantize(__import__("decimal").Decimal("0.01")):
            messages.error(request, "Verified payment amount did not match.")
            return redirect("home")

        with transaction.atomic():
            # Use the same movie-first lock order as seat selection on PostgreSQL.
            Movie.objects.select_for_update().get(pk=order.movie_id)
            order = EsewaPaymentOrder.objects.select_for_update().get(pk=order.pk)

            if order.status == "FAILED":
                messages.error(request, "This payment order was already cancelled. Please contact support if eSewa charged you.")
                return redirect("bookings")
            if order.status == "CONFLICT":
                messages.error(request, "Payment needs administrator review because the seats could not be confirmed.")
                return redirect("bookings")
            if order.status != "PAID":
                held_ids = set(SeatHold.objects.filter(
                    order=order,
                    expires_at__gt=timezone.now(),
                ).values_list("seat_number", flat=True))
                required_ids = set(order.seat_numbers or [])
                occupied_ids = set(Booking.objects.filter(
                    movie=order.movie,
                    showtime=order.showtime,
                    seat_number__in=required_ids,
                ).values_list("seat_number", flat=True))
                if held_ids != required_ids or occupied_ids:
                    # eSewa has confirmed money, but the reservation is no longer safe.
                    # Never issue duplicate tickets; flag for manual refund/reconciliation.
                    order.status = "CONFLICT"
                    order.esewa_reference = str(verification.get("ref_id") or payload.get("transaction_code") or "")
                    order.save(update_fields=["status", "esewa_reference"])
                    SeatHold.objects.filter(order=order).delete()
                    messages.error(request, "eSewa received your payment, but the seats need support review. Please contact the cinema for a refund or resolution.")
                    return redirect("bookings")

                for seat_id in order.seat_numbers:
                    Booking.objects.create(
                        user=order.user,
                        movie=order.movie,
                        showtime=order.showtime,
                        seat_number=seat_id,
                        total_price=get_seat_info(seat_id[0])[0],
                    )
                order.status = "PAID"
                order.esewa_reference = str(verification.get("ref_id") or payload.get("transaction_code") or "")
                order.save(update_fields=["status", "esewa_reference"])
                SeatHold.objects.filter(order=order).delete()
        messages.success(request, "eSewa payment successful. Your movie seats are confirmed.")
        return redirect("bookings")
    except Exception:
        messages.error(request, "We could not verify the eSewa payment. Your booking has not been confirmed.")
        return redirect("home")


def esewa_failure(request):
    from .models import EsewaPaymentOrder, SeatHold
    try:
        payload = _decode_esewa_response(request.GET.get("data", ""))
        if not _verify_esewa_response_signature(payload):
            messages.error(request, "The eSewa failure response could not be verified.")
            return redirect("home")

        order = EsewaPaymentOrder.objects.filter(
            transaction_uuid=payload.get("transaction_uuid", "")
        ).first()
        if (
            order
            and order.status == "PENDING"
            and payload.get("product_code") == settings.ESEWA_MERCHANT_CODE
            and _amount_value(payload.get("total_amount")) == order.total_price.quantize(__import__("decimal").Decimal("0.01"))
        ):
            order.status = "FAILED"
            order.save(update_fields=["status"])
            SeatHold.objects.filter(order=order).delete()
        else:
            messages.error(request, "The eSewa failure response did not match a pending booking.")
            return redirect("home")
    except Exception:
        messages.error(request, "We could not validate the eSewa payment response.")
        return redirect("home")

    messages.warning(request, "eSewa payment was cancelled or unsuccessful. Your seats are not confirmed.")
    return redirect("home")


@login_required(login_url="login")
def khalti_return(request):
    """Verify Khalti's browser return with the server-side lookup API before confirming seats."""
    from decimal import Decimal
    from django.db import transaction
    from .models import EsewaPaymentOrder, SeatHold

    pidx = request.GET.get("pidx", "").strip()
    order = EsewaPaymentOrder.objects.filter(
        khalti_pidx=pidx, payment_provider="KHALTI", user=request.user
    ).first()
    if not order or not pidx:
        messages.error(request, "Khalti payment reference was not found for your booking.")
        return redirect("bookings")

    secret_key = getattr(settings, "KHALTI_SECRET_KEY", "")
    base_url = getattr(settings, "KHALTI_BASE_URL", "https://dev.khalti.com/api/v2").rstrip("/")
    if not secret_key:
        messages.error(request, "Khalti verification is not configured.")
        return redirect("bookings")

    try:
        response = requests.post(
            f"{base_url}/epayment/lookup/",
            headers={"Authorization": f"Key {secret_key}", "Content-Type": "application/json"},
            json={"pidx": pidx},
            timeout=20,
        )
        response.raise_for_status()
        verification = response.json()
        expected_paisa = int((order.total_price * Decimal("100")).quantize(Decimal("1")))
        if (
            verification.get("pidx") != pidx
            or verification.get("status") != "Completed"
            or int(verification.get("total_amount", -1)) != expected_paisa
        ):
            if verification.get("status") in {"User canceled", "Expired", "Refunded", "Partially Refunded"}:
                order.status = "FAILED"
                order.save(update_fields=["status"])
                SeatHold.objects.filter(order=order).delete()
            messages.error(request, "Khalti has not confirmed this payment. Your seats are not confirmed.")
            return redirect("bookings")

        with transaction.atomic():
            Movie.objects.select_for_update().get(pk=order.movie_id)
            order = EsewaPaymentOrder.objects.select_for_update().get(pk=order.pk)
            if order.status == "FAILED":
                messages.error(request, "This payment order was already cancelled.")
                return redirect("bookings")
            if order.status == "CONFLICT":
                messages.error(request, "Payment needs administrator review because the seats could not be confirmed.")
                return redirect("bookings")
            if order.status != "PAID":
                held_ids = set(SeatHold.objects.filter(
                    order=order, expires_at__gt=timezone.now()
                ).values_list("seat_number", flat=True))
                required_ids = set(order.seat_numbers or [])
                occupied_ids = set(Booking.objects.filter(
                    movie=order.movie, showtime=order.showtime, seat_number__in=required_ids
                ).values_list("seat_number", flat=True))
                if held_ids != required_ids or occupied_ids:
                    order.status = "CONFLICT"
                    order.esewa_reference = str(verification.get("transaction_id") or "")
                    order.save(update_fields=["status", "esewa_reference"])
                    SeatHold.objects.filter(order=order).delete()
                    messages.error(request, "Khalti received payment, but the seats need administrator review.")
                    return redirect("bookings")
                for seat_id in order.seat_numbers:
                    Booking.objects.create(
                        user=order.user, movie=order.movie, showtime=order.showtime,
                        seat_number=seat_id, total_price=get_seat_info(seat_id[0])[0],
                    )
                order.status = "PAID"
                order.esewa_reference = str(verification.get("transaction_id") or "")
                order.save(update_fields=["status", "esewa_reference"])
                SeatHold.objects.filter(order=order).delete()
        messages.success(request, "Khalti payment successful. Your movie seats are confirmed.")
        return redirect("bookings")
    except Exception:
        messages.error(request, "We could not verify the Khalti payment. Your booking has not been confirmed.")
        return redirect("bookings")
