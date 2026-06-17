"""Cart views: HTML cart page plus JSON endpoints for AJAX updates."""

from __future__ import annotations

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.catalog.models import Book

from .cart import Cart


def _cart_payload(cart: Cart) -> dict:
    """Serialise the cart for JSON responses."""
    return {
        "count": len(cart),
        "subtotal": f"{cart.subtotal:.2f}",
        "discount": f"{cart.discount_amount:.2f}",
        "shipping": f"{cart.shipping:.2f}",
        "total": f"{cart.total:.2f}",
        "promo": cart.promo,
        "items": [
            {
                "id": item["book"].id,
                "quantity": item["quantity"],
                "total_price": f"{item['total_price']:.2f}",
            }
            for item in cart
        ],
    }


def cart_detail(request):
    return render(request, "cart/detail.html", {"cart": Cart(request)})


@require_POST
def cart_add(request, book_id):
    cart = Cart(request)
    book = get_object_or_404(Book.objects.active(), id=book_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, quantity)
    replace = request.POST.get("replace") == "true"

    if not book.in_stock:
        message = "Sorry, this book is out of stock."
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"ok": False, "message": message}, status=400)
        messages.error(request, message)
        return redirect(book.get_absolute_url())

    cart.add(book, quantity=quantity, replace=replace)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        payload = _cart_payload(cart)
        payload["ok"] = True
        payload["message"] = f"Added \u201c{book.title}\u201d to your cart."
        return JsonResponse(payload)

    messages.success(request, f"Added \u201c{book.title}\u201d to your cart.")
    return redirect("cart:detail")


@require_POST
def cart_update(request, book_id):
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity <= 0:
        cart.remove(book)
    else:
        cart.add(book, quantity=quantity, replace=True)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        payload = _cart_payload(cart)
        payload["ok"] = True
        return JsonResponse(payload)
    return redirect("cart:detail")


@require_POST
def cart_remove(request, book_id):
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    cart.remove(book)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        payload = _cart_payload(cart)
        payload["ok"] = True
        return JsonResponse(payload)
    messages.success(request, "Item removed from cart.")
    return redirect("cart:detail")


@require_POST
def cart_promo(request):
    cart = Cart(request)
    code = request.POST.get("code", "")
    if not code:
        cart.clear_promo()
        applied = False
        message = "Promo code removed."
    else:
        applied = cart.apply_promo(code)
        message = (
            f"Promo code \u201c{code.upper()}\u201d applied!"
            if applied
            else "That promo code is not valid."
        )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        payload = _cart_payload(cart)
        payload["ok"] = applied
        payload["message"] = message
        return JsonResponse(payload)

    if applied:
        messages.success(request, message)
    else:
        messages.error(request, message)
    return redirect("cart:detail")
