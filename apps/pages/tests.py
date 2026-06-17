"""Tests for CMS pages, contact form and newsletter."""

from django.core import mail
from django.test import TestCase
from django.urls import reverse

from apps.pages.models import ContactMessage, NewsletterSubscriber, Page


class PagesTests(TestCase):
    def test_cms_page_renders(self):
        Page.objects.create(title="About", slug="about", body="<p>Hello</p>")
        resp = self.client.get(reverse("pages:page", args=["about"]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Hello")

    def test_contact_form_emails_owner(self):
        resp = self.client.post(
            reverse("pages:contact"),
            {
                "name": "Sam",
                "email": "sam@example.com",
                "subject": "Hi",
                "message": "Just saying hello.",
            },
        )
        self.assertRedirects(resp, reverse("pages:contact"))
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_contact_honeypot_blocks_spam(self):
        self.client.post(
            reverse("pages:contact"),
            {
                "name": "Bot",
                "email": "bot@example.com",
                "subject": "Spam",
                "message": "spam",
                "website": "http://spam.example",
            },
        )
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_newsletter_signup_ajax(self):
        resp = self.client.post(
            reverse("pages:newsletter"),
            {"email": "reader@example.com"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["ok"])
        self.assertTrue(
            NewsletterSubscriber.objects.filter(email="reader@example.com").exists()
        )
