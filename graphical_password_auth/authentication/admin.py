from django.contrib import admin

from .models import GraphicalCredential


@admin.register(GraphicalCredential)
class GraphicalCredentialAdmin(admin.ModelAdmin):
    """
    Read-only view. The encrypted coordinate data is deliberately excluded so
    that it is never displayed, even to administrators.
    """

    list_display = ("user", "authentication_image", "credential_version", "updated_at")
    fields = ("user", "authentication_image", "credential_version", "created_at", "updated_at")
    readonly_fields = fields
    search_fields = ("user__username",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
