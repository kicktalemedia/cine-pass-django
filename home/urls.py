from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views  # 👈 Import Django's built-in LogoutView
from django.urls import include, path
from home import views 

urlpatterns = [
   
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('movies/', views.movies_page, name='movies'),
    path('bookings/', views.bookings, name='bookings'),
    path('login/', views.login_page, name='login'),
    path('signup/', views.signup_page, name='signup'),
    
    # Seat Selection Routes
    path('seats/', views.seats, name='seats_default'),
    path('seats/<int:movie_id>/', views.seats, name='seats'),

    # eSewa ePay v2 payment callbacks
    path('payments/esewa/success/', views.esewa_success, name='esewa_success'),
    path('payments/esewa/failure/', views.esewa_failure, name='esewa_failure'),
    # Khalti KPG-2 sandbox return and server-side verification
    path('payments/khalti/return/', views.khalti_return, name='khalti_return'),
    
    # Logout Route (Using built-in auth view)
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]

# Static media serving for development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)