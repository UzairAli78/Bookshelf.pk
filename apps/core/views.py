"""Core views: homepage and simple error handlers."""

from __future__ import annotations

from django.shortcuts import render
from django.views.generic import TemplateView

from apps.catalog.models import Book, Category
from apps.pages.forms import NewsletterForm


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        active = Book.objects.active().with_rating().select_related("author")
        ctx["featured_books"] = active.filter(is_featured=True)[:8]
        ctx["bestsellers"] = active.filter(is_bestseller=True)[:8]
        ctx["new_arrivals"] = active.filter(is_new_arrival=True)[:8]
        # Fallbacks so the homepage is never empty.
        if not ctx["featured_books"]:
            ctx["featured_books"] = active[:8]
        ctx["featured_categories"] = Category.objects.filter(is_active=True)[:6]
        ctx["newsletter_form"] = NewsletterForm()
        return ctx


def handler404(request, exception):  # pragma: no cover - thin wrapper
    return render(request, "404.html", status=404)


def handler500(request):  # pragma: no cover - thin wrapper
    return render(request, "500.html", status=500)
