"""Sitemaps for SEO: static pages, books, categories and CMS pages."""

from __future__ import annotations

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.catalog.models import Book, Category
from apps.pages.models import Page


class StaticViewSitemap(Sitemap):
    priority = 0.6
    changefreq = "weekly"

    def items(self):
        return ["core:home", "catalog:book_list", "pod:service", "pages:contact"]

    def location(self, item):
        return reverse(item)


class BookSitemap(Sitemap):
    priority = 0.8
    changefreq = "daily"

    def items(self):
        return Book.objects.active()

    def lastmod(self, obj):
        return obj.updated_at


class CategorySitemap(Sitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return Category.objects.filter(is_active=True)


class PageSitemap(Sitemap):
    priority = 0.4
    changefreq = "monthly"

    def items(self):
        return Page.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at


sitemaps = {
    "static": StaticViewSitemap,
    "books": BookSitemap,
    "categories": CategorySitemap,
    "pages": PageSitemap,
}
