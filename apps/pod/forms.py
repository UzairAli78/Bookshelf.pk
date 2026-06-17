"""Print-on-Demand request form with basic file validation."""

from __future__ import annotations

from django import forms

from .models import PODOrder

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt"}
MAX_UPLOAD_MB = 25


class PODOrderForm(forms.ModelForm):
    class Meta:
        model = PODOrder
        fields = [
            "title",
            "document",
            "paper_size",
            "paper_type",
            "binding_type",
            "color",
            "quantity",
            "notes",
        ]
        widgets = {
            "notes": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Anything else we should know?"}
            ),
        }

    def clean_quantity(self) -> int:
        quantity = self.cleaned_data["quantity"]
        if quantity < 1:
            raise forms.ValidationError("Quantity must be at least 1.")
        return quantity

    def clean_document(self):
        document = self.cleaned_data["document"]
        name = getattr(document, "name", "")
        ext = "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if ext not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError(
                "Unsupported file type. Upload a PDF, Word, ODT, RTF or TXT file."
            )
        if document.size > MAX_UPLOAD_MB * 1024 * 1024:
            raise forms.ValidationError(
                f"File too large. Maximum upload size is {MAX_UPLOAD_MB} MB."
            )
        return document
