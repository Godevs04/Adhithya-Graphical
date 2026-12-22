"""Data and actions for the user dashboard and the administrator dashboard."""

from django.contrib.auth import authenticate, get_user_model
from django.db import transaction

from authentication.models import GraphicalCredential
from security import services as security_services
from security.models import AccountLockout, LoginAttempt, SecurityAuditLog

User = get_user_model()
Reason = LoginAttempt.FailureReason


def user_dashboard_data(user):
    """Everything shown on the user dashboard (Module 06)."""
    attempts = LoginAttempt.objects.filter(user=user)
    successes = attempts.filter(success=True, event_type=LoginAttempt.EventType.GRAPHICAL_LOGIN)
    # The newest success is the current sign-in, so "last login" is the one before it.
    recent_successes = list(successes[:2])
    previous_login = recent_successes[1] if len(recent_successes) > 1 else None
    lockout = AccountLockout.objects.filter(user=user).first()
    return {
        "credential": GraphicalCredential.objects.select_related("authentication_image").filter(user=user).first(),
        "previous_login": previous_login,
        "success_count": successes.count(),
        "recent_failures": attempts.filter(success=False)[:5],
        "failure_count": attempts.filter(success=False, event_type=LoginAttempt.EventType.GRAPHICAL_LOGIN).count(),
        "recent_activity": SecurityAuditLog.objects.filter(target_user=user)[:6],
        "lockout": lockout,
        "latest_quiz": user.quiz_results.first(),
    }


def attempt_admin_login(request, username, password):
    """
    Username + password login for administrators, with the same lockout
    policy as graphical login. Returns (user or None, error message).
    """
    generic = "Invalid administrator credentials."
    with transaction.atomic():
        account = User.objects.filter(username__iexact=username.strip()).first()
        lockout = security_services.get_lockout_for_update(account) if account else None
        if lockout and lockout.is_currently_locked:
            security_services.record_login_attempt(
                user=account,
                attempted_username=username,
                success=False,
                reason=Reason.ACCOUNT_LOCKED,
                event_type=LoginAttempt.EventType.ADMIN_LOGIN,
                lockout_status=True,
            )
            return None, "This account is temporarily locked because of repeated failed attempts."

        user = authenticate(request, username=account.username if account else username, password=password)
        if user is not None and user.is_administrator:
            security_services.reset_failed_attempts(lockout)
            security_services.record_login_attempt(
                user=user, attempted_username=username, success=True, event_type=LoginAttempt.EventType.ADMIN_LOGIN
            )
            return user, ""

        reason = Reason.NOT_ADMIN if user is not None else Reason.INVALID_PASSWORD
        if account is None:
            reason = Reason.UNKNOWN_ACCOUNT
        newly_locked = security_services.register_failed_attempt(lockout) if lockout else False
        security_services.record_login_attempt(
            user=account,
            attempted_username=username,
            success=False,
            reason=reason,
            event_type=LoginAttempt.EventType.ADMIN_LOGIN,
            lockout_status=newly_locked,
        )
        if newly_locked:
            security_services.record_lockout_event(account)
            return None, "This account is temporarily locked because of repeated failed attempts."
        return None, generic


def set_user_active(target, active, admin_user):
    """Activate or deactivate an ordinary user account."""
    if target.pk == admin_user.pk:
        raise ValueError("You cannot change the status of your own account.")
    if target.is_superuser and not admin_user.is_superuser:
        raise ValueError("Only a superuser can change another superuser.")
    target.is_active = active
    target.save(update_fields=["is_active", "role"])
    event = SecurityAuditLog.EventType.USER_ACTIVATED if active else SecurityAuditLog.EventType.USER_DEACTIVATED
    verb = "activated" if active else "deactivated"
    security_services.record_audit_event(
        event, f"Account '{target.username}' {verb} by '{admin_user.username}'.", actor=admin_user, target_user=target
    )
