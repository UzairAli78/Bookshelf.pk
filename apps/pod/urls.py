"""POD URLs."""

from django.urls import path

from . import views

app_name = "pod"

urlpatterns = [
    path("", views.PODServiceView.as_view(), name="service"),
    path("request/", views.PODOrderCreateView.as_view(), name="request"),
    path("requests/", views.PODOrderListView.as_view(), name="list"),
    path(
        "requests/<str:reference>/", views.PODOrderDetailView.as_view(), name="detail"
    ),
]
