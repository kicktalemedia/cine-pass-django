from django.contrib import admin
from .models import Movie, Booking

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'rating', 'ticket_price', 'is_showing_today', 'showing_start', 'showing_end')
    prepopulated_fields = {'slug': ('title',)}
    list_filter = ('showing_start', 'showing_end', 'rating')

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

# admin.py
from .models import Movie, CarouselBanner

@admin.register(CarouselBanner)
class CarouselBannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'showing_start', 'showing_end')
    list_filter = ('showing_start', 'showing_end')    