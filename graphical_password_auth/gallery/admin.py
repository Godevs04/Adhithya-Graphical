from django.contrib import admin

from .models import AuthenticationImage


@admin.register(AuthenticationImage)
class AuthenticationImageAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "width", "height", "is_active", "updated_at")
    list_filter = ("category", "is_active")
    search_fields = ("title", "description")
    readonly_fields = ("width", "height", "created_at", "updated_at")
