"""Forms for registration, profile editing and address management."""

from __future__ import annotations

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Address

User = get_user_model()


class RegistrationForm(UserCreationForm):
    """User registration with email + optional newsletter opt-in."""

    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=False)
    newsletter_opt_in = forms.BooleanField(
        required=False, label="Send me new arrivals & offers"
    )

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "newsletter_opt_in",
            "password1",
            "password2",
        ]

    def clean_email(self) -> str:
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class ProfileForm(forms.ModelForm):
    """Edit basic profile details."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "phone", "newsletter_opt_in"]


class AddressForm(forms.ModelForm):
    """Create / edit a saved shipping address."""

    class Meta:
        model = Address
        fields = [
            "full_name",
            "phone",
            "line1",
            "line2",
            "city",
            "state",
            "postal_code",
            "country",
            "is_default",
        ]
