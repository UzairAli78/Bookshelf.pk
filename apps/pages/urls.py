"""Pages URLs: contact, newsletter and generic CMS pages."""

from django.urls import path

from . import views

app_name = "pages"

urlpatterns = [
    path("contact/", views.contact, name="contact"),
    path("newsletter/", views.newsletter_signup, name="newsletter"),
    path("<slug:slug>/", views.page_detail, name="page"),
]
