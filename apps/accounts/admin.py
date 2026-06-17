"""Admin registration for the custom user and addresses."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Address, User


class AddressInline(admin.TabularInline):
    model = Address
    extra = 0


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "newsletter_opt_in",
    )
    list_filter = BaseUserAdmin.list_filter + ("newsletter_opt_in",)
    search_fields = ("username", "email", "first_name", "last_name")
    inlines = [AddressInline]
    fieldsets = BaseUserAdmin.fieldsets + (
        ("PageNest profile", {"fields": ("phone", "newsletter_opt_in")}),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "city", "country", "is_default")
    list_filter = ("country", "is_default")
    search_fields = ("full_name", "city", "user__username", "user__email")
