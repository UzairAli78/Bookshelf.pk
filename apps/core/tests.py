"""Smoke tests for core pages."""

from django.test import TestCase
from django.urls import reverse


class CorePageTests(TestCase):
    def test_home_returns_200_empty_db(self):
        resp = self.client.get(reverse("core:home"))
        self.assertEqual(resp.status_code, 200)

    def test_robots_txt(self):
        resp = self.client.get(reverse("core:robots"))
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Sitemap", resp.content.decode())

    def test_sitemap(self):
        resp = self.client.get("/sitemap.xml")
        self.assertEqual(resp.status_code, 200)
