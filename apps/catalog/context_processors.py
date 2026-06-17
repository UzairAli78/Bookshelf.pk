"""Expose active categories to every template for the nav menu."""

from __future__ import annotations

from .models import Category


def catalog_nav(request):
    return {"nav_categories": Category.objects.filter(is_active=True).order_by("name")}
