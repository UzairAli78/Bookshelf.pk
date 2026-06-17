"""Print-on-Demand request model."""

from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models


class PODOrder(models.Model):
    """A customer's print-on-demand job request."""

    PAPER_SIZES = [
        ("a4", "A4"),
        ("a5", "A5"),
        ("letter", "US Letter"),
        ("legal", "US Legal"),
        ("custom", "Custom (specify in notes)"),
    ]
    BINDING_TYPES = [
        ("perfect", "Perfect bound"),
        ("spiral", "Spiral / coil"),
        ("saddle", "Saddle stitch"),
        ("hardcover", "Hardcover"),
    ]
    PAPER_TYPES = [
        ("standard", "Standard 80gsm"),
        ("premium", "Premium 100gsm"),
        ("glossy", "Glossy"),
        ("recycled", "Recycled"),
    ]
    STATUS_CHOICES = [
        ("submitted", "Submitted"),
        ("quoted", "Quoted"),
        ("in_production", "In production"),
        ("ready", "Ready"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    reference = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="pod_orders",
        on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=200, help_text="Name of your document/book")
    document = models.FileField(upload_to="pod/uploads/")
    paper_size = models.CharField(max_length=20, choices=PAPER_SIZES, default="a4")
    paper_type = models.CharField(
        max_length=20, choices=PAPER_TYPES, default="standard"
    )
    binding_type = models.CharField(
        max_length=20, choices=BINDING_TYPES, default="perfect"
    )
    color = models.BooleanField("Full colour printing", default=False)
    quantity = models.PositiveIntegerField(default=1)
    notes = models.TextField(blank=True)

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="submitted"
    )
    quoted_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.reference} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"POD-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
