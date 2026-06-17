"""Catalog views: shop listing with filters, detail page, search & reviews."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView

from .forms import ReviewForm
from .models import Author, Book, Category

SORT_OPTIONS = {
    "newest": "-created_at",
    "price_low": "price",
    "price_high": "-price",
    "title": "title",
}


class BookListView(ListView):
    """Shop page: grid of books with filtering, sorting and pagination."""

    model = Book
    template_name = "catalog/book_list.html"
    context_object_name = "books"
    paginate_by = 12

    def get_queryset(self):
        qs = Book.objects.active().with_rating().select_related("author", "category")

        category_slug = self.request.GET.get("category")
        if category_slug:
            qs = qs.filter(category__slug=category_slug)

        author_slug = self.request.GET.get("author")
        if author_slug:
            qs = qs.filter(author__slug=author_slug)

        binding = self.request.GET.get("binding")
        if binding:
            qs = qs.filter(binding=binding)

        if self.request.GET.get("availability") == "in_stock":
            qs = qs.in_stock()

        min_price = self._to_decimal(self.request.GET.get("min_price"))
        if min_price is not None:
            qs = qs.filter(price__gte=min_price)
        max_price = self._to_decimal(self.request.GET.get("max_price"))
        if max_price is not None:
            qs = qs.filter(price__lte=max_price)

        query = self.request.GET.get("q")
        if query:
            qs = qs.filter(
                Q(title__icontains=query)
                | Q(author__name__icontains=query)
                | Q(description__icontains=query)
            )

        sort = self.request.GET.get("sort", "newest")
        qs = qs.order_by(SORT_OPTIONS.get(sort, "-created_at"))
        return qs

    @staticmethod
    def _to_decimal(value):
        if not value:
            return None
        try:
            return Decimal(value)
        except (InvalidOperation, TypeError):
            return None

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.filter(is_active=True)
        ctx["authors"] = Author.objects.all()
        ctx["binding_choices"] = Book.BINDING_CHOICES
        ctx["current_sort"] = self.request.GET.get("sort", "newest")
        ctx["filters"] = self.request.GET
        # Preserve filters across pagination links.
        params = self.request.GET.copy()
        params.pop("page", None)
        ctx["querystring"] = params.urlencode()
        return ctx


class CategoryDetailView(BookListView):
    """Category page reuses the shop listing, pre-filtered by category."""

    template_name = "catalog/category_detail.html"

    def get_queryset(self):
        self.category = get_object_or_404(
            Category, slug=self.kwargs["slug"], is_active=True
        )
        qs = super().get_queryset()
        return qs.filter(category=self.category)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["category"] = self.category
        return ctx


class AuthorDetailView(BookListView):
    template_name = "catalog/author_detail.html"

    def get_queryset(self):
        self.author = get_object_or_404(Author, slug=self.kwargs["slug"])
        qs = super().get_queryset()
        return qs.filter(author=self.author)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["author"] = self.author
        return ctx


class BookDetailView(DetailView):
    model = Book
    template_name = "catalog/book_detail.html"
    context_object_name = "book"

    def get_queryset(self):
        return (
            Book.objects.active()
            .select_related("author", "category")
            .prefetch_related("images", "reviews__user")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        book = self.object
        ctx["related_books"] = (
            Book.objects.active()
            .with_rating()
            .filter(category=book.category)
            .exclude(pk=book.pk)
            .select_related("author")[:4]
        )
        ctx["reviews"] = book.reviews.all()
        ctx["review_form"] = ReviewForm()
        if self.request.user.is_authenticated:
            ctx["user_has_reviewed"] = book.reviews.filter(
                user=self.request.user
            ).exists()
        return ctx


@login_required
def add_review(request, slug):
    """Handle review submission from the product detail page."""

    book = get_object_or_404(Book.objects.active(), slug=slug)
    if book.reviews.filter(user=request.user).exists():
        messages.info(request, "You have already reviewed this book.")
        return redirect(book.get_absolute_url())

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.book = book
            review.user = request.user
            review.save()
            messages.success(request, "Thanks for your review!")
            return redirect(book.get_absolute_url())
        messages.error(request, "Please correct the errors in your review.")
        return render(
            request,
            "catalog/book_detail.html",
            {"book": book, "review_form": form, "reviews": book.reviews.all()},
        )
    return redirect(book.get_absolute_url())


def search_suggestions(request):
    """AJAX endpoint returning live title/author suggestions as JSON."""

    query = request.GET.get("q", "").strip()
    results = []
    if len(query) >= 2:
        books = (
            Book.objects.active()
            .filter(Q(title__icontains=query) | Q(author__name__icontains=query))
            .select_related("author")[:6]
        )
        results = [
            {
                "title": b.title,
                "author": b.author.name,
                "url": b.get_absolute_url(),
                "price": str(b.price),
            }
            for b in books
        ]
    return JsonResponse({"results": results})
