"""Admin for catalog: branded list views, filters, search, inline editing."""

from django.contrib import admin
from django.utils.html import format_html

from .models import Author, Book, BookImage, Category, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "book_count")
    list_filter = ("is_active",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Books")
    def book_count(self, obj):
        return obj.books.count()


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


class BookImageInline(admin.TabularInline):
    model = BookImage
    extra = 1


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ("user", "rating", "title", "comment", "created_at")
    can_delete = True


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author",
        "category",
        "price",
        "stock",
        "is_active",
        "is_featured",
        "is_bestseller",
        "is_new_arrival",
    )
    list_filter = (
        "is_active",
        "is_featured",
        "is_bestseller",
        "is_new_arrival",
        "binding",
        "category",
    )
    list_editable = (
        "price",
        "stock",
        "is_active",
        "is_featured",
        "is_bestseller",
        "is_new_arrival",
    )
    search_fields = ("title", "author__name", "isbn")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("author", "category")
    inlines = [BookImageInline, ReviewInline]
    readonly_fields = ("cover_preview", "created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("title", "slug", "author", "category", "isbn")}),
        ("Content", {"fields": ("description", "cover", "cover_preview")}),
        (
            "Pricing & stock",
            {"fields": ("price", "compare_at_price", "stock")},
        ),
        (
            "Details",
            {"fields": ("binding", "pages", "language", "publisher")},
        ),
        (
            "Flags",
            {
                "fields": (
                    "is_active",
                    "is_featured",
                    "is_bestseller",
                    "is_new_arrival",
                )
            },
        ),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )

    @admin.display(description="Preview")
    def cover_preview(self, obj):
        if obj.cover:
            return format_html(
                '<img src="{}" style="height:120px;border-radius:6px;" />',
                obj.cover.url,
            )
        return "No cover uploaded"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("book", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("book__title", "user__username", "comment")
