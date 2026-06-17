"""Catalog forms (currently the customer review form)."""

from __future__ import annotations

from django import forms

from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "title", "comment"]
        widgets = {
            "rating": forms.Select(
                choices=[
                    (i, f"{i} star{'s' if i > 1 else ''}") for i in range(5, 0, -1)
                ]
            ),
            "comment": forms.Textarea(attrs={"rows": 4}),
        }
