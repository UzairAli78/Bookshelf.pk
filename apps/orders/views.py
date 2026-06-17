"""Checkout and order confirmation views."""

from __future__ import annotations

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from apps.cart.cart import Cart

from .forms import CheckoutForm
from .models import Order, OrderItem


def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.info(request, "Your cart is empty. Add some books first!")
        return redirect("catalog:book_list")

    initial = {}
    if request.user.is_authenticated:
        initial = {
            "full_name": request.user.get_full_name(),
            "email": request.user.email,
            "phone": getattr(request.user, "phone", ""),
        }
        default_address = request.user.addresses.filter(is_default=True).first()
        if default_address:
            initial.update(
                {
                    "full_name": default_address.full_name,
                    "phone": default_address.phone,
                    "line1": default_address.line1,
                    "line2": default_address.line2,
                    "city": default_address.city,
                    "state": default_address.state,
                    "postal_code": default_address.postal_code,
                    "country": default_address.country,
                }
            )

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = _create_order(request, cart, form)
            cart.clear()
            return redirect("orders:confirmation", number=order.number)
        messages.error(request, "Please fix the errors below to complete your order.")
    else:
        form = CheckoutForm(initial=initial)

    return render(request, "orders/checkout.html", {"form": form, "cart": cart})


@transaction.atomic
def _create_order(request, cart: Cart, form: CheckoutForm) -> Order:
    """Persist an Order + items and decrement stock atomically."""

    order: Order = form.save(commit=False)
    if request.user.is_authenticated:
        order.user = request.user
    order.subtotal = cart.subtotal
    order.discount = cart.discount_amount
    order.shipping = cart.shipping
    order.total = cart.total
    order.promo_code = cart.promo or ""
    # COD / placeholder gateways stay "pending"; Stripe test marks "paid".
    if order.payment_method == "stripe":
        order.status = "paid"
    order.save()

    for item in cart:
        book = item["book"]
        OrderItem.objects.create(
            order=order,
            book=book,
            title=book.title,
            price=item["unit_price"],
            quantity=item["quantity"],
        )
        # Decrement stock, never below zero.
        book.stock = max(0, book.stock - item["quantity"])
        book.save(update_fields=["stock"])

    return order


def confirmation(request, number):
    order = get_object_or_404(Order.objects.prefetch_related("items"), number=number)
    return render(request, "orders/confirmation.html", {"order": order})
