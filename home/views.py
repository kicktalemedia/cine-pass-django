from django.shortcuts import redirect, render
from django.conf import settings
from pathlib import Path
from types import SimpleNamespace
from .models import Movie
from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Movie, Booking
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

@login_required
def seats(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    
    showtimes = [t for t in [movie.showtime_1, movie.showtime_2, movie.showtime_3] if t]
    selected_showtime = request.GET.get('showtime', showtimes[0] if showtimes else '')

    # POST: Save selected seats with row-based tier prices
    if request.method == 'POST':
        selected_seats = request.POST.getlist('seats')  # e.g. ['A1', 'E8']
        showtime = request.POST.get('showtime')

        for seat_id in selected_seats:
            row_letter = seat_id[0]
            price, _ = get_seat_info(row_letter)

            Booking.objects.create(
                user=request.user,
                movie=movie,
                showtime=showtime,
                seat_number=seat_id,
                total_price=price
            )
        return redirect('home')

    # GET: Fetch booked seats for this showtime
    booked_seats = set(
        Booking.objects.filter(movie=movie, showtime=selected_showtime)
        .values_list('seat_number', flat=True)
    )

    # Generate grid layout with tier pricing attached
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

    context = {
        'movie': movie,
        'showtimes': showtimes,
        'selected_showtime': selected_showtime,
        'seat_grid': seat_grid,
    }
    return render(request, 'seats.html', context)

