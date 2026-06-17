"""Admin for print-on-demand requests."""

from django.contrib import admin

from .models import PODOrder


@admin.register(PODOrder)
class PODOrderAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "title",
        "user",
        "paper_size",
        "binding_type",
        "quantity",
        "status",
        "quoted_price",
        "created_at",
    )
    list_filter = ("status", "paper_size", "binding_type", "color", "created_at")
    search_fields = ("reference", "title", "user__username", "user__email")
    list_editable = ("status", "quoted_price")
    readonly_fields = ("reference", "created_at", "updated_at")
