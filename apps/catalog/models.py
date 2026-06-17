"""Catalog models: categories, authors, books and customer reviews."""

from __future__ import annotations

from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Count
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    """A browsable book category (e.g. Fiction, Business, Self-Help)."""

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("catalog:category", args=[self.slug])


class Author(models.Model):
    name = models.CharField(max_length=160, unique=True)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="authors/", blank=True, null=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("catalog:author", args=[self.slug])


class BookQuerySet(models.QuerySet):
    def active(self) -> BookQuerySet:
        return self.filter(is_active=True)

    def in_stock(self) -> BookQuerySet:
        return self.filter(stock__gt=0)

    def with_rating(self) -> BookQuerySet:
        # Annotation names intentionally differ from the model's
        # ``average_rating`` / ``review_count`` properties to avoid clashes.
        return self.annotate(
            avg_rating=Avg("reviews__rating"),
            num_reviews=Count("reviews"),
        )


class Book(models.Model):
    """A purchasable book / product."""

    BINDING_CHOICES = [
        ("paperback", "Paperback"),
        ("hardcover", "Hardcover"),
        ("ebook", "eBook"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=275, unique=True, blank=True)
    author = models.ForeignKey(Author, related_name="books", on_delete=models.PROTECT)
    category = models.ForeignKey(
        Category, related_name="books", on_delete=models.PROTECT
    )
    isbn = models.CharField("ISBN", max_length=20, blank=True)
    description = models.TextField()
    cover = models.ImageField(upload_to="books/", blank=True, null=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    compare_at_price = models.DecimalField(
        "compare-at price",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Original price, shown struck-through when on sale.",
    )
    binding = models.CharField(
        max_length=20, choices=BINDING_CHOICES, default="paperback"
    )
    pages = models.PositiveIntegerField(null=True, blank=True)
    language = models.CharField(max_length=40, default="English")
    publisher = models.CharField(max_length=160, blank=True)
    stock = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_bestseller = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = BookQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_active", "is_featured"]),
        ]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            counter = 1
            while Book.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                counter += 1
                slug = f"{base}-{counter}"
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("catalog:book_detail", args=[self.slug])

    @property
    def in_stock(self) -> bool:
        return self.stock > 0

    @property
    def is_on_sale(self) -> bool:
        return bool(self.compare_at_price and self.compare_at_price > self.price)

    @property
    def discount_percent(self) -> int:
        if not self.is_on_sale:
            return 0
        return int(
            round((self.compare_at_price - self.price) / self.compare_at_price * 100)
        )

    @property
    def average_rating(self) -> float:
        avg = self.reviews.aggregate(avg=Avg("rating"))["avg"]
        return round(avg, 1) if avg else 0.0

    @property
    def review_count(self) -> int:
        return self.reviews.count()


class BookImage(models.Model):
    """Additional gallery images for a book."""

    book = models.ForeignKey(Book, related_name="images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="books/gallery/")
    alt_text = models.CharField(max_length=255, blank=True)

    def __str__(self) -> str:
        return f"Image for {self.book.title}"


class Review(models.Model):
    """A star rating + comment left by a registered customer."""

    book = models.ForeignKey(Book, related_name="reviews", on_delete=models.CASCADE)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="reviews", on_delete=models.CASCADE
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=160, blank=True)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["book", "user"], name="one_review_per_user_per_book"
            )
        ]

    def __str__(self) -> str:
        return f"{self.rating}\u2605 by {self.user} on {self.book}"
