"""Orders URLs: checkout and confirmation."""

from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("checkout/", views.checkout, name="checkout"),
    path("confirmation/<str:number>/", views.confirmation, name="confirmation"),
]
