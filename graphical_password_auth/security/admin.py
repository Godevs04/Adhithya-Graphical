from django.contrib import admin

from .models import AccountLockout, LoginAttempt, SecurityAuditLog


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "timestamp",
        "attempted_username",
        "user",
        "success",
        "event_type",
        "safe_failure_reason",
        "lockout_status",
    )
    list_filter = ("success", "event_type", "safe_failure_reason")
    search_fields = ("attempted_username", "user__username")
    date_hierarchy = "timestamp"

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(AccountLockout)
class AccountLockoutAdmin(admin.ModelAdmin):
    list_display = ("user", "failed_attempt_count", "is_locked", "locked_at", "lockout_until", "total_lockouts")
    list_filter = ("is_locked",)
    search_fields = ("user__username",)


@admin.register(SecurityAuditLog)
class SecurityAuditLogAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "event_type", "actor", "target_user", "description")
    list_filter = ("event_type",)
    search_fields = ("description", "actor__username", "target_user__username")
    date_hierarchy = "timestamp"

    def has_change_permission(self, request, obj=None):
        return False
