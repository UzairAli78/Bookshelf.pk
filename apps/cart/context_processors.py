"""Make the cart available in every template (for the header badge)."""

from __future__ import annotations

from .cart import Cart


def cart(request):
    return {"cart": Cart(request)}
