"""Catalog URLs: shop, categories, authors, search and book detail."""

from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("shop/", views.BookListView.as_view(), name="book_list"),
    path("search/suggest/", views.search_suggestions, name="search_suggest"),
    path("category/<slug:slug>/", views.CategoryDetailView.as_view(), name="category"),
    path("author/<slug:slug>/", views.AuthorDetailView.as_view(), name="author"),
    path("book/<slug:slug>/", views.BookDetailView.as_view(), name="book_detail"),
    path("book/<slug:slug>/review/", views.add_review, name="add_review"),
]
