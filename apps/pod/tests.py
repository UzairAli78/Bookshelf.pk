"""Tests for the print-on-demand app."""

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.pod.models import PODOrder

User = get_user_model()


class PODTests(TestCase):
    def test_service_page_public(self):
        resp = self.client.get(reverse("pod:service"))
        self.assertEqual(resp.status_code, 200)

    def test_request_requires_login(self):
        resp = self.client.get(reverse("pod:request"))
        self.assertEqual(resp.status_code, 302)

    def test_submit_request(self):
        User.objects.create_user(
            username="printer", email="p@example.com", password="ComplexPass123!"
        )
        self.client.login(username="printer", password="ComplexPass123!")
        upload = SimpleUploadedFile(
            "manuscript.pdf", b"%PDF-1.4 fake", content_type="application/pdf"
        )
        resp = self.client.post(
            reverse("pod:request"),
            {
                "title": "My Book",
                "document": upload,
                "paper_size": "a4",
                "paper_type": "standard",
                "binding_type": "perfect",
                "quantity": 5,
                "notes": "",
            },
        )
        self.assertRedirects(resp, reverse("pod:list"))
        self.assertEqual(PODOrder.objects.count(), 1)
        self.assertTrue(PODOrder.objects.get().reference.startswith("POD-"))

    def test_reject_bad_file_type(self):
        User.objects.create_user(
            username="printer2", email="p2@example.com", password="ComplexPass123!"
        )
        self.client.login(username="printer2", password="ComplexPass123!")
        upload = SimpleUploadedFile(
            "evil.exe", b"MZ", content_type="application/octet-stream"
        )
        resp = self.client.post(
            reverse("pod:request"),
            {
                "title": "Bad",
                "document": upload,
                "paper_size": "a4",
                "paper_type": "standard",
                "binding_type": "perfect",
                "quantity": 1,
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(PODOrder.objects.count(), 0)
