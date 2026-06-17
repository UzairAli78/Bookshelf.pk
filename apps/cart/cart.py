"""Session-backed shopping cart.

The cart lives in the session as a mapping of ``book_id -> {"quantity": n}``
and is materialised against the database on demand. Promo codes are stored
on the session alongside the items.
"""

from __future__ import annotations

from decimal import Decimal

from apps.catalog.models import Book

CART_SESSION_KEY = "cart"
PROMO_SESSION_KEY = "cart_promo"

# Simple demo promo codes: code -> percentage discount.
PROMO_CODES = {
    "WELCOME10": Decimal("10"),
    "READMORE15": Decimal("15"),
}


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(CART_SESSION_KEY)
        if cart is None:
            cart = self.session[CART_SESSION_KEY] = {}
        self.cart = cart
        self.promo = self.session.get(PROMO_SESSION_KEY)

    # -- mutation -----------------------------------------------------------
    def add(self, book: Book, quantity: int = 1, *, replace: bool = False) -> None:
        book_id = str(book.id)
        if book_id not in self.cart:
            self.cart[book_id] = {"quantity": 0}
        if replace:
            self.cart[book_id]["quantity"] = quantity
        else:
            self.cart[book_id]["quantity"] += quantity
        # Never exceed available stock.
        self.cart[book_id]["quantity"] = max(
            1, min(self.cart[book_id]["quantity"], book.stock or 1)
        )
        self.save()

    def remove(self, book: Book) -> None:
        book_id = str(book.id)
        if book_id in self.cart:
            del self.cart[book_id]
            self.save()

    def apply_promo(self, code: str) -> bool:
        code = code.strip().upper()
        if code in PROMO_CODES:
            self.promo = code
            self.session[PROMO_SESSION_KEY] = code
            self.save()
            return True
        return False

    def clear_promo(self) -> None:
        self.promo = None
        self.session.pop(PROMO_SESSION_KEY, None)
        self.save()

    def clear(self) -> None:
        self.session.pop(CART_SESSION_KEY, None)
        self.session.pop(PROMO_SESSION_KEY, None)
        self.session.modified = True

    def save(self) -> None:
        self.session.modified = True

    # -- iteration / totals -------------------------------------------------
    def __iter__(self):
        book_ids = self.cart.keys()
        books = Book.objects.filter(id__in=book_ids).select_related("author")
        cart = self.cart.copy()
        for book in books:
            item = cart[str(book.id)]
            quantity = item["quantity"]
            yield {
                "book": book,
                "quantity": quantity,
                "unit_price": book.price,
                "total_price": book.price * quantity,
            }

    def __len__(self) -> int:
        return sum(item["quantity"] for item in self.cart.values())

    @property
    def subtotal(self) -> Decimal:
        return sum(
            (item["total_price"] for item in self),
            Decimal("0.00"),
        )

    @property
    def discount_percent(self) -> Decimal:
        if self.promo and self.promo in PROMO_CODES:
            return PROMO_CODES[self.promo]
        return Decimal("0")

    @property
    def discount_amount(self) -> Decimal:
        return (self.subtotal * self.discount_percent / Decimal("100")).quantize(
            Decimal("0.01")
        )

    @property
    def shipping(self) -> Decimal:
        # Free shipping over a threshold, flat fee otherwise.
        if self.subtotal == 0:
            return Decimal("0.00")
        if self.subtotal >= Decimal("3000"):
            return Decimal("0.00")
        return Decimal("250.00")

    @property
    def total(self) -> Decimal:
        return (self.subtotal - self.discount_amount + self.shipping).quantize(
            Decimal("0.01")
        )
