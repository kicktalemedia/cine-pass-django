from django.conf.urls import static
from django.contrib import admin
from django.urls import include, path
from home import views
from main import settings

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('movies/', views.movies_page, name='movies'),
    path('bookings/', views.bookings, name='bookings'),
    path('login/', views.login_page, name='login'),
    path('signup/', views.signup_page, name='signup'),
    path('seats/', views.seats, name='signup'),
    # path('seats/<int:movie_id>/', views.seats_page, name='seats'),
    path('seats/<int:movie_id>/', views.seats, name='seats'),
]