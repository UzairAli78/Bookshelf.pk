"""Tests for accounts: registration, auth and dashboard access."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountTests(TestCase):
    def test_register_creates_user_and_logs_in(self):
        resp = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser",
                "first_name": "New",
                "last_name": "User",
                "email": "new@example.com",
                "password1": "ComplexPass123!",
                "password2": "ComplexPass123!",
            },
        )
        self.assertRedirects(resp, reverse("accounts:dashboard"))
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_dashboard_requires_login(self):
        resp = self.client.get(reverse("accounts:dashboard"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("accounts:login"), resp.url)

    def test_login_and_access_dashboard(self):
        User.objects.create_user(
            username="bob", email="bob@example.com", password="ComplexPass123!"
        )
        self.client.login(username="bob", password="ComplexPass123!")
        resp = self.client.get(reverse("accounts:dashboard"))
        self.assertEqual(resp.status_code, 200)

    def test_duplicate_email_rejected(self):
        User.objects.create_user(
            username="a", email="dupe@example.com", password="ComplexPass123!"
        )
        resp = self.client.post(
            reverse("accounts:register"),
            {
                "username": "b",
                "first_name": "B",
                "email": "dupe@example.com",
                "password1": "ComplexPass123!",
                "password2": "ComplexPass123!",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "already exists")
