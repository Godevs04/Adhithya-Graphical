from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """Django's standard user admin plus our extra fields."""

    list_display = ("username", "full_name", "email", "role", "is_active", "email_verified", "date_joined")
    list_filter = ("role", "is_active", "is_staff", "email_verified")
    search_fields = ("username", "full_name", "email")
    readonly_fields = ("role", "date_joined", "last_login")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Graphical password project", {"fields": ("full_name", "mobile_number", "role", "email_verified")}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (("Profile", {"fields": ("full_name", "email", "mobile_number")}),)
