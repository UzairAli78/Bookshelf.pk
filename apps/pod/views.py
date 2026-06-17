"""POD views: service landing page, request submission and history."""

from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from .forms import PODOrderForm
from .models import PODOrder


class PODServiceView(TemplateView):
    """Public marketing/service page explaining print-on-demand."""

    template_name = "pod/service.html"


class PODOrderCreateView(LoginRequiredMixin, CreateView):
    form_class = PODOrderForm
    template_name = "pod/request.html"
    success_url = reverse_lazy("pod:list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(
            self.request,
            "Your print request was submitted. We'll review it and send a quote.",
        )
        return super().form_valid(form)


class PODOrderListView(LoginRequiredMixin, ListView):
    template_name = "pod/list.html"
    context_object_name = "pod_orders"
    paginate_by = 10

    def get_queryset(self):
        return PODOrder.objects.filter(user=self.request.user)


class PODOrderDetailView(LoginRequiredMixin, DetailView):
    template_name = "pod/detail.html"
    context_object_name = "pod_order"
    slug_field = "reference"
    slug_url_kwarg = "reference"

    def get_queryset(self):
        return PODOrder.objects.filter(user=self.request.user)
