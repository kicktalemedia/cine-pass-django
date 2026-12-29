# KHALTI PAYMENT DEMO INTEGRATION ROUTES ONLY (sandbox testing).
from django.urls import path
from . import khalti_views

urlpatterns = [
    path("", khalti_views.khalti_demo_checkout_page, name="khalti_demo_checkout_page"),
    path("start/", khalti_views.khalti_demo_checkout, name="khalti_demo_checkout"),
    path("callback/", khalti_views.khalti_demo_callback, name="khalti_demo_callback"),
]
