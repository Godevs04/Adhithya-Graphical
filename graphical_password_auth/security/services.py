"""
Security services: login-attempt logging, audit logging, account lockout and
request throttling.

All lockout state is kept in the database (AccountLockout), never only in the
browser session, so clearing cookies or opening a new browser does not reset it.
"""

import logging
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.utils import timezone

from .models import AccountLockout, LoginAttempt, SecurityAuditLog

logger = logging.getLogger("graphipass.security")


def _policy():
    return settings.GRAPHICAL_PASSWORD


# ---------------------------------------------------------------------------
# Logging helpers
# ---------------------------------------------------------------------------
def record_login_attempt(
    *,
    user=None,
    attempted_username="",
    success,
    reason="",
    event_type=LoginAttempt.EventType.GRAPHICAL_LOGIN,
    lockout_status=False,
    completion_time_ms=None,
):
    """Save one authentication event. Coordinates are never passed in here."""
    return LoginAttempt.objects.create(
        user=user,
        attempted_username=(attempted_username or "")[:254],
        success=success,
        event_type=event_type,
        safe_failure_reason="" if success else reason,
        lockout_status=lockout_status,
        completion_time_ms=completion_time_ms,
    )


def record_audit_event(event_type, description, *, actor=None, target_user=None):
    """Save a security audit-log entry."""
    return SecurityAuditLog.objects.create(
        event_type=event_type, description=description[:255], actor=actor, target_user=target_user
    )


# ---------------------------------------------------------------------------
# Account lockout
# ---------------------------------------------------------------------------
def get_lockout_for_update(user):
    """
    Fetch (or create) the user's lockout row and lock it for this transaction.

    Must be called inside `transaction.atomic()`. `select_for_update()` locks
    the row on databases that support row locks; on SQLite the IMMEDIATE
    transaction mode (see settings) serialises the whole transaction.
    """
    AccountLockout.objects.get_or_create(user=user)
    lockout = AccountLockout.objects.select_for_update().get(user=user)
    _expire_if_needed(lockout)
    return lockout


def _expire_if_needed(lockout):
    """Automatically lift a lock whose time has passed."""
    if lockout.is_locked and lockout.lockout_until and lockout.lockout_until <= timezone.now():
        lockout.is_locked = False
        lockout.failed_attempt_count = 0
        lockout.locked_at = None
        lockout.lockout_until = None
        lockout.save(update_fields=["is_locked", "failed_attempt_count", "locked_at", "lockout_until", "updated_at"])


def is_account_locked(user):
    """Read-only check used by views (e.g. to show a banner)."""
    lockout = AccountLockout.objects.filter(user=user).first()
    return bool(lockout and lockout.is_currently_locked)


def register_failed_attempt(lockout):
    """
    Add one consecutive failure. Locks the account when the maximum is reached.
    Returns True if this failure caused the account to be locked.
    """
    policy = _policy()
    lockout.failed_attempt_count += 1
    newly_locked = False
    if lockout.failed_attempt_count >= policy["MAX_FAILED_ATTEMPTS"]:
        now = timezone.now()
        lockout.is_locked = True
        lockout.locked_at = now
        lockout.lockout_until = now + timedelta(minutes=policy["LOCKOUT_MINUTES"])
        lockout.total_lockouts += 1
        newly_locked = True
    lockout.save()

    if newly_locked:
        record_audit_event(
            SecurityAuditLog.EventType.ACCOUNT_LOCKED,
            f"Account locked for {policy['LOCKOUT_MINUTES']} minutes after "
            f"{lockout.failed_attempt_count} consecutive failed attempts.",
            target_user=lockout.user,
        )
        logger.info("Account %s locked after repeated failures.", lockout.user.pk)
    return newly_locked


def record_lockout_event(user):
    """Add an ACCOUNT_LOCKED row to the login history (used for lockout statistics)."""
    return record_login_attempt(
        user=user,
        attempted_username=user.username,
        success=False,
        reason=LoginAttempt.FailureReason.ACCOUNT_LOCKED,
        event_type=LoginAttempt.EventType.ACCOUNT_LOCKED,
        lockout_status=True,
    )


def reset_failed_attempts(lockout):
    """A successful login clears the consecutive-failure counter."""
    if lockout.failed_attempt_count or lockout.is_locked:
        lockout.failed_attempt_count = 0
        lockout.is_locked = False
        lockout.locked_at = None
        lockout.lockout_until = None
        lockout.save()


@transaction.atomic
def admin_unlock_account(user, admin_user):
    """Administrator removes a lock before it expires."""
    lockout = get_lockout_for_update(user)
    was_locked = lockout.is_currently_locked
    reset_failed_attempts(lockout)
    if was_locked:
        record_audit_event(
            SecurityAuditLog.EventType.ACCOUNT_UNLOCKED,
            f"Account '{user.username}' unlocked by administrator '{admin_user.username}'.",
            actor=admin_user,
            target_user=user,
        )
    return was_locked


def currently_locked_queryset():
    return AccountLockout.objects.select_related("user").filter(is_locked=True, lockout_until__gt=timezone.now())


# ---------------------------------------------------------------------------
# Request throttling (fixed window, stored in Django's cache)
# ---------------------------------------------------------------------------
def client_ip(request):
    """
    Best-effort client address. Used only as a temporary throttle key in the
    cache; it is not written to the database.
    """
    return request.META.get("REMOTE_ADDR", "unknown")


def is_throttled(request, scope="graphical-verify"):
    """
    Count requests from one IP address. Returns True when the client has made
    more than THROTTLE_MAX_REQUESTS requests within THROTTLE_WINDOW_SECONDS.
    """
    policy = _policy()
    key = f"throttle:{scope}:{client_ip(request)}"
    window = policy["THROTTLE_WINDOW_SECONDS"]
    # add() only sets the key if it does not exist, starting a new window.
    cache.add(key, 0, timeout=window)
    try:
        count = cache.incr(key)
    except ValueError:  # key expired between add() and incr()
        cache.set(key, 1, timeout=window)
        count = 1
    return count > policy["THROTTLE_MAX_REQUESTS"]
