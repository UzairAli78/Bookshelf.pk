"""Admin for orders with inline line items and useful filters."""

from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("book", "title", "price", "quantity", "total_price")

    @admin.display(description="Line total")
    def total_price(self, obj):
        return obj.total_price


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "number",
        "full_name",
        "email",
        "status",
        "payment_method",
        "total",
        "created_at",
    )
    list_filter = ("status", "payment_method", "created_at")
    search_fields = ("number", "full_name", "email", "phone")
    readonly_fields = (
        "number",
        "subtotal",
        "discount",
        "shipping",
        "total",
        "promo_code",
        "created_at",
        "updated_at",
    )
    inlines = [OrderItemInline]
    list_editable = ("status",)
    date_hierarchy = "created_at"
