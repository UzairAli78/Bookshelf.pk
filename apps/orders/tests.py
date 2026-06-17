"""Tests for checkout and order creation."""

from decimal import Decimal

from django.core import mail
from django.test import TestCase
from django.urls import reverse

from apps.catalog.models import Author, Book, Category
from apps.orders.models import Order


class CheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Fiction")
        cls.author = Author.objects.create(name="Author")
        cls.book = Book.objects.create(
            title="Order Book",
            author=cls.author,
            category=cls.category,
            description="desc",
            price=Decimal("750.00"),
            stock=10,
        )

    def _add_to_cart(self, qty=2):
        self.client.post(reverse("cart:add", args=[self.book.id]), {"quantity": qty})

    def test_checkout_requires_items(self):
        resp = self.client.get(reverse("orders:checkout"))
        self.assertRedirects(resp, reverse("catalog:book_list"))

    def test_checkout_creates_order(self):
        self._add_to_cart(2)
        data = {
            "full_name": "Jane Reader",
            "email": "jane@example.com",
            "phone": "03001234567",
            "line1": "123 Book St",
            "line2": "",
            "city": "Karachi",
            "state": "Sindh",
            "postal_code": "75500",
            "country": "Pakistan",
            "payment_method": "cod",
            "notes": "",
        }
        resp = self.client.post(reverse("orders:checkout"), data)
        order = Order.objects.get()
        self.assertRedirects(resp, reverse("orders:confirmation", args=[order.number]))
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.total, Decimal("1500.00") + order.shipping)
        # Stock decremented
        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 8)

    def test_confirmation_email_sent(self):
        self._add_to_cart(1)
        data = {
            "full_name": "Jane Reader",
            "email": "jane@example.com",
            "phone": "03001234567",
            "line1": "123 Book St",
            "city": "Karachi",
            "country": "Pakistan",
            "payment_method": "cod",
        }
        self.client.post(reverse("orders:checkout"), data)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("jane@example.com", mail.outbox[0].to)

    def test_order_number_generated(self):
        order = Order.objects.create(
            email="x@y.com", full_name="X", phone="1", line1="a", city="b"
        )
        self.assertTrue(order.number.startswith("PN-"))
