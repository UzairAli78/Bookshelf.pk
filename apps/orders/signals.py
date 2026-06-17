"""Send a confirmation email to the customer when an order is created."""

from __future__ import annotations

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.template.loader import render_to_string

from .models import Order


@receiver(post_save, sender=Order)
def send_order_confirmation(sender, instance: Order, created: bool, **kwargs):
    if not created:
        return
    # Render later, when items exist, is tricky; items are added right after.
    # We send a lightweight confirmation that references the order number.
    subject = f"Your {settings.SITE_NAME} order {instance.number}"
    try:
        body = render_to_string(
            "orders/emails/order_confirmation.txt",
            {"order": instance, "site_name": settings.SITE_NAME},
        )
    except Exception:  # pragma: no cover - template safety net
        body = (
            f"Thank you for your order {instance.number} at {settings.SITE_NAME}. "
            "We'll be in touch soon."
        )

    from django.core.mail import send_mail

    recipients = [instance.email]
    send_mail(
        subject,
        body,
        settings.DEFAULT_FROM_EMAIL,
        recipients,
        fail_silently=True,
    )
