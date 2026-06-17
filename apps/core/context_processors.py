"""Inject site-wide branding/config into every template."""

from __future__ import annotations

from django.conf import settings


def site_settings(request):
    return {
        "SITE_NAME": getattr(settings, "SITE_NAME", "PageNest"),
        "SITE_TAGLINE": getattr(settings, "SITE_TAGLINE", ""),
        "STRIPE_PUBLISHABLE_KEY": getattr(settings, "STRIPE_PUBLISHABLE_KEY", ""),
    }
