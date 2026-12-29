from django.db import models
from django.contrib.auth.models import User
import datetime

class Movie(models.Model):
    RATING_CHOICES = [
        ('U', 'U'),
        ('UA', 'UA'),
        ('A', 'A'),
        ('PG', 'PG'),
        ('PG-13', 'PG-13'),
        ('R', 'R'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=200)
    poster = models.ImageField(upload_to='movies/')
    duration = models.CharField(max_length=50, help_text="e.g. 2 Hours 10 Mins")
    rating = models.CharField(max_length=10, choices=RATING_CHOICES, default='PG')
    showtime_1 = models.CharField(max_length=20, blank=True)
    showtime_2 = models.CharField(max_length=20, blank=True)
    showtime_3 = models.CharField(max_length=20, blank=True)
    is_showing_today = models.BooleanField(default=True)
    slug = models.SlugField(unique=True, max_length=200)
    ticket_price = models.DecimalField(max_digits=6, decimal_places=2, default=250.00)
    showing_start = models.DateField(default=datetime.date.today)
    showing_end = models.DateField(default=datetime.date.today)

    def __str__(self):
        return self.title

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    showtime = models.CharField(max_length=20)
    seat_number = models.CharField(max_length=10) # e.g., "C4"
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    booked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["movie", "showtime", "seat_number"],
                name="unique_confirmed_movie_showtime_seat",
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.movie.title} ({self.seat_number})"



class CarouselBanner(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to='carousel/')
    showing_start = models.DateField(default=datetime.date.today)
    showing_end = models.DateField(default=datetime.date.today)

    def __str__(self):
        return self.title    

class EsewaPaymentOrder(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('FAILED', 'Failed'),
        ('CONFLICT', 'Payment received but seat conflict needs review'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    showtime = models.CharField(max_length=20)
    seat_numbers = models.JSONField()
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    transaction_uuid = models.CharField(max_length=80, unique=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    esewa_reference = models.CharField(max_length=100, blank=True)
    payment_provider = models.CharField(max_length=10, default="ESEWA")
    khalti_pidx = models.CharField(max_length=100, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_uuid} - {self.status}"


class SeatHold(models.Model):
    """Database-enforced temporary seat reservation while an eSewa payment is pending."""
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    showtime = models.CharField(max_length=20)
    seat_number = models.CharField(max_length=10)
    order = models.ForeignKey(EsewaPaymentOrder, on_delete=models.CASCADE, related_name="seat_holds")
    expires_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["movie", "showtime", "seat_number"],
                name="unique_active_seat_hold",
            ),
        ]

    def __str__(self):
        return f"{self.movie.title} {self.showtime} {self.seat_number}"
