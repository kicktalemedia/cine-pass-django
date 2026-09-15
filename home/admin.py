from django.contrib import admin
from .models import Movie, Booking

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'rating', 'ticket_price', 'is_showing_today')
    prepopulated_fields = {'slug': ('title',)}

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    # Columns displayed in the admin table view
    list_display = ('id', 'user', 'movie', 'showtime', 'seat_number', 'total_price', 'booked_at')
    
    # Filter sidebar options
    list_filter = ('movie', 'showtime', 'booked_at')
    
    # Search bar fields
    search_fields = ('user__username', 'movie__title', 'seat_number')
    
    # Order by newest bookings first
    ordering = ('-booked_at',)