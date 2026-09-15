from django.shortcuts import redirect, render
from .models import Movie
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

import string

def home(request):
    movies = Movie.objects.filter(is_showing_today=True)
    return render(request, 'index.html', {'movies': movies})

# @login_required
def movies_page(request):
    movies = Movie.objects.filter(is_showing_today=True)
    return render(request, 'movies.html', {'movies': movies})

def about(request):
    return render(request, 'about.html')

def bookings(request):
    return render(request, 'bookings.html')


@login_required
def seats(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    return render(request, 'seats.html', {'movie': movie})


def login_page(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        user_exists = User.objects.filter(username=email).exists()
        if not user_exists:
            messages.error(request, "Invalid username")
            return render(request, 'login.html')

        user = authenticate(request, username=email, password=password)

        if user is None:
            messages.error(request, 'Invalid password')
            return render(request, 'login.html')
        else:
            login(request, user)
        next_url = request.GET.get('next') or request.POST.get('next')
        if next_url:
                return redirect(next_url)
                
        return redirect('home')

    return render(request, 'login.html')

def signup_page(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        user_exists = User.objects.filter(username=email).exists()
        if user_exists:
            messages.error(request, "User with this email already exists.")
            return render(request, 'signup.html')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'signup.html')

        user = User.objects.create_user(username=email, email=email, first_name=full_name)
        user.set_password(password)
        user.save()

        messages.success(request, "Account created successfully.")
        return redirect('login')

    return render(request, 'signup.html')


# @login_required(login_url='login')
# def seats_page(request, movie_id):
#     movie = get_object_or_404(Movie, id=movie_id)

#     showtimes = [t for t in [movie.showtime_1, movie.showtime_2, movie.showtime_3] if t]
#     selected_showtime = request.GET.get('showtime', showtimes[0] if showtimes else '')

#     rows = list(string.ascii_uppercase[:8])
#     seat_numbers = range(1, 11)

#     booked_seats = list(
#         Booking.objects.filter(movie=movie, showtime=selected_showtime)
#         .values_list('seat_number', flat=True)
#     )

#     if request.method == "POST":
#         selected_seats = request.POST.getlist('seats')
#         showtime = request.POST.get('showtime')

#         for seat in selected_seats:
#             Booking.objects.get_or_create(
#                 user=request.user,
#                 movie=movie,
#                 showtime=showtime,
#                 seat_number=seat
#             )

#         messages.success(request, f"Booked {len(selected_seats)} seat(s) for {movie.title}!")
#         return redirect('bookings')

#     seat_grid = []
#     for row in rows:
#         row_seats = []
#         for num in seat_numbers:
#             seat_id = f"{row}{num}"
#             row_seats.append({'id': seat_id, 'booked': seat_id in booked_seats})
#         seat_grid.append({'row': row, 'seats': row_seats})

#     context = {
#         'movie': movie,
#         'showtimes': showtimes,
#         'selected_showtime': selected_showtime,
#         'seat_grid': seat_grid,
#         'ticket_price': movie.ticket_price,
#     }
#     return render(request, 'seats.html', context)

# @login_required(login_url='login')
# def bookings(request):
#     user_bookings = Booking.objects.filter(user=request.user).order_by('-booked_at')
#     return render(request, 'bookings.html', {'bookings': user_bookings})

# views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Movie, Booking

@login_required
def seats(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    
    showtimes = [movie.showtime_1, movie.showtime_2, movie.showtime_3]
    selected_showtime = request.GET.get('showtime', showtimes[0] if showtimes else '')

    # POST: Save selected seats
    if request.method == 'POST':
        selected_seats = request.POST.getlist('seats') # Get list of selected seat IDs, e.g. ['C4']
        showtime = request.POST.get('showtime')

        for seat in selected_seats:
            Booking.objects.create(
                user=request.user,
                movie=movie,
                showtime=showtime,
                seat_number=seat,
                total_price=movie.ticket_price
            )
        return redirect('home') # Redirect to home or checkout page after booking

    # GET: Fetch booked seats for this specific movie & showtime
    booked_seats = Booking.objects.filter(
        movie=movie, 
        showtime=selected_showtime
    ).values_list('seat_number', flat=True) # Returns list like ['C4', 'A2']

    # Generate grid layout
    rows = ['A', 'B', 'C', 'D', 'E']
    seat_grid = []
    for row in rows:
        row_seats = []
        for number in range(1, 9):
            seat_id = f"{row}{number}"
            row_seats.append({
                'id': seat_id,
                'booked': seat_id in booked_seats # Returns True if already booked in DB
            })
        seat_grid.append({'row': row, 'seats': row_seats})

    context = {
        'movie': movie,
        'showtimes': showtimes,
        'selected_showtime': selected_showtime,
        'seat_grid': seat_grid,
    }
    return render(request, 'seats.html', context)