"""Tests for the session cart and its AJAX endpoints."""

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.catalog.models import Author, Book, Category


class CartTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Fiction")
        cls.author = Author.objects.create(name="Author")
        cls.book = Book.objects.create(
            title="Cart Book",
            author=cls.author,
            category=cls.category,
            description="desc",
            price=Decimal("500.00"),
            stock=10,
        )

    def test_add_to_cart(self):
        resp = self.client.post(
            reverse("cart:add", args=[self.book.id]), {"quantity": 2}
        )
        self.assertRedirects(resp, reverse("cart:detail"))
        resp = self.client.get(reverse("cart:detail"))
        self.assertContains(resp, "Cart Book")

    def test_add_to_cart_ajax(self):
        resp = self.client.post(
            reverse("cart:add", args=[self.book.id]),
            {"quantity": 3},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["count"], 3)
        self.assertEqual(data["subtotal"], "1500.00")

    def test_update_and_remove(self):
        self.client.post(reverse("cart:add", args=[self.book.id]), {"quantity": 1})
        self.client.post(
            reverse("cart:update", args=[self.book.id]),
            {"quantity": 4},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        resp = self.client.post(
            reverse("cart:remove", args=[self.book.id]),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.json()["count"], 0)

    def test_promo_code(self):
        self.client.post(reverse("cart:add", args=[self.book.id]), {"quantity": 2})
        resp = self.client.post(
            reverse("cart:promo"),
            {"code": "WELCOME10"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        data = resp.json()
        self.assertTrue(data["ok"])
        # 10% off 1000 = 100 discount
        self.assertEqual(data["discount"], "100.00")

    def test_stock_cap(self):
        resp = self.client.post(
            reverse("cart:add", args=[self.book.id]),
            {"quantity": 999},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.json()["count"], 10)
