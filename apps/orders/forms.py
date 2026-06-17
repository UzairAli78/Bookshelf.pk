"""Checkout form capturing shipping details and payment method."""

from __future__ import annotations

from django import forms

from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            "full_name",
            "email",
            "phone",
            "line1",
            "line2",
            "city",
            "state",
            "postal_code",
            "country",
            "payment_method",
            "notes",
        ]
        widgets = {
            "notes": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Delivery notes (optional)"}
            ),
            "payment_method": forms.RadioSelect(),
        }
