from django.conf import settings
from django.db import models
from django.utils import timezone


class LoginAttempt(models.Model):
    """
    One authentication event (success, failure or blocked attempt).

    Submitted click coordinates are NEVER stored here.
    """

    class EventType(models.TextChoices):
        GRAPHICAL_LOGIN = "GRAPHICAL_LOGIN", "Graphical login"
        ADMIN_LOGIN = "ADMIN_LOGIN", "Administrator login"
        ACCOUNT_LOCKED = "ACCOUNT_LOCKED", "Account locked"

    class FailureReason(models.TextChoices):
        # Safe classifications – they never reveal which point was wrong.
        INVALID_SEQUENCE = "INVALID_SEQUENCE", "Click sequence did not match"
        IMAGE_MISMATCH = "IMAGE_MISMATCH", "Wrong image submitted"
        INVALID_REQUEST = "INVALID_REQUEST", "Malformed or incomplete submission"
        UNKNOWN_ACCOUNT = "UNKNOWN_ACCOUNT", "Unknown account"
        ACCOUNT_INACTIVE = "ACCOUNT_INACTIVE", "Account inactive"
        ACCOUNT_LOCKED = "ACCOUNT_LOCKED", "Account temporarily locked"
        NO_CREDENTIAL = "NO_CREDENTIAL", "No graphical password enrolled"
        CREDENTIAL_ERROR = "CREDENTIAL_ERROR", "Stored credential could not be read"
        CHALLENGE_EXPIRED = "CHALLENGE_EXPIRED", "Login session expired"
        THROTTLED = "THROTTLED", "Too many requests"
        INVALID_PASSWORD = "INVALID_PASSWORD", "Invalid administrator credentials"
        NOT_ADMIN = "NOT_ADMIN", "Account is not an administrator"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="login_attempts",
    )
    attempted_username = models.CharField(max_length=254, blank=True)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    success = models.BooleanField(default=False)
    event_type = models.CharField(max_length=20, choices=EventType.choices, default=EventType.GRAPHICAL_LOGIN)
    lockout_status = models.BooleanField(default=False, help_text="Was the account locked after this event?")
    safe_failure_reason = models.CharField(max_length=20, choices=FailureReason.choices, blank=True)
    # Time between the login image appearing and the user submitting (milliseconds).
    completion_time_ms = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["user", "-timestamp"]),
            models.Index(fields=["success", "-timestamp"]),
            models.Index(fields=["event_type", "-timestamp"]),
        ]

    def __str__(self):
        result = "success" if self.success else "failure"
        return f"{self.attempted_username or self.user} – {result} @ {self.timestamp:%Y-%m-%d %H:%M}"

    @property
    def user_friendly_result(self):
        """Simplified description shown to ordinary users (no technical details)."""
        if self.event_type == self.EventType.ACCOUNT_LOCKED:
            return "Account temporarily locked"
        if self.success:
            return "Successful sign-in"
        if self.safe_failure_reason == self.FailureReason.ACCOUNT_LOCKED:
            return "Blocked – account was locked"
        return "Failed sign-in attempt"


class AccountLockout(models.Model):
    """Consecutive-failure counter and temporary lock state for one user."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lockout")
    failed_attempt_count = models.PositiveIntegerField(default=0)
    locked_at = models.DateTimeField(null=True, blank=True)
    lockout_until = models.DateTimeField(null=True, blank=True, db_index=True)
    is_locked = models.BooleanField(default=False, db_index=True)
    total_lockouts = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "account lockout"

    def __str__(self):
        state = "locked" if self.is_currently_locked else "unlocked"
        return f"{self.user} – {state} ({self.failed_attempt_count} failures)"

    @property
    def is_currently_locked(self):
        return bool(self.is_locked and self.lockout_until and self.lockout_until > timezone.now())

    @property
    def seconds_remaining(self):
        if not self.is_currently_locked:
            return 0
        return max(0, int((self.lockout_until - timezone.now()).total_seconds()))


class SecurityAuditLog(models.Model):
    """Record of security-relevant actions (enrollment, admin changes, unlocks...)."""

    class EventType(models.TextChoices):
        REGISTRATION = "REGISTRATION", "User registered"
        EMAIL_VERIFIED = "EMAIL_VERIFIED", "E-mail verified"
        ENROLLMENT = "ENROLLMENT", "Graphical password enrolled"
        CREDENTIAL_CHANGED = "CREDENTIAL_CHANGED", "Graphical password changed"
        RECOVERY_REQUESTED = "RECOVERY_REQUESTED", "Account recovery requested"
        RECOVERY_COMPLETED = "RECOVERY_COMPLETED", "Account recovery completed"
        PROFILE_UPDATED = "PROFILE_UPDATED", "Profile updated"
        LOGOUT = "LOGOUT", "Logged out"
        ACCOUNT_LOCKED = "ACCOUNT_LOCKED", "Account locked"
        ACCOUNT_UNLOCKED = "ACCOUNT_UNLOCKED", "Account unlocked by administrator"
        USER_ACTIVATED = "USER_ACTIVATED", "User activated"
        USER_DEACTIVATED = "USER_DEACTIVATED", "User deactivated"
        IMAGE_ADDED = "IMAGE_ADDED", "Image added"
        IMAGE_UPDATED = "IMAGE_UPDATED", "Image updated"
        IMAGE_REMOVED = "IMAGE_REMOVED", "Image removed"
        CREDENTIAL_CONFIRMATION_FAILED = "CONFIRM_FAILED", "Recovery-password confirmation failed"

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_actions",
        help_text="Who performed the action (empty for system actions).",
    )
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_events",
        help_text="Which account the action affected.",
    )
    event_type = models.CharField(max_length=20, choices=EventType.choices, db_index=True)
    description = models.CharField(max_length=255)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.get_event_type_display()} – {self.timestamp:%Y-%m-%d %H:%M}"
