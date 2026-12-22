"""
Statistics computed from real database records (Modules 09 and 11).
Nothing here is hard-coded: every number comes from a database query.
"""

from datetime import date, datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Q
from django.db.models.functions import TruncDate
from django.utils import timezone

from gallery.models import AuthenticationImage

from .models import LoginAttempt
from .services import currently_locked_queryset

User = get_user_model()
LOGIN_EVENTS = [LoginAttempt.EventType.GRAPHICAL_LOGIN, LoginAttempt.EventType.ADMIN_LOGIN]


def parse_date_range(request, default_days=30):
    """Read ?start=YYYY-MM-DD&end=YYYY-MM-DD; default to the last `default_days` days."""
    today = timezone.localdate()

    def _parse(value):
        try:
            return date.fromisoformat(value)
        except (TypeError, ValueError):
            return None

    end = _parse(request.GET.get("end")) or today
    start = _parse(request.GET.get("start")) or (end - timedelta(days=default_days - 1))
    if start > end:
        start, end = end, start
    if (end - start).days > 366:
        start = end - timedelta(days=366)
    return start, end


def _aware_bounds(start, end):
    tz = timezone.get_current_timezone()
    return (
        timezone.make_aware(datetime.combine(start, time.min), tz),
        timezone.make_aware(datetime.combine(end + timedelta(days=1), time.min), tz),
    )


def evaluation_summary(start, end, user=None):
    """
    Module 11 metrics for a date range, optionally for one user only.

    "Login attempts" are graphical/admin login events; ACCOUNT_LOCKED rows are
    counted separately as lockout events.
    """
    begin, finish = _aware_bounds(start, end)
    qs = LoginAttempt.objects.filter(timestamp__gte=begin, timestamp__lt=finish)
    if user is not None:
        qs = qs.filter(user=user)

    attempts = qs.filter(event_type__in=LOGIN_EVENTS)
    totals = attempts.aggregate(
        total=Count("id"),
        successful=Count("id", filter=Q(success=True)),
        failed=Count("id", filter=Q(success=False)),
        blocked=Count("id", filter=Q(safe_failure_reason=LoginAttempt.FailureReason.ACCOUNT_LOCKED)),
    )
    timing = attempts.filter(event_type=LoginAttempt.EventType.GRAPHICAL_LOGIN, completion_time_ms__isnull=False)
    avg_all = timing.aggregate(v=Avg("completion_time_ms"))["v"]
    avg_success = timing.filter(success=True).aggregate(v=Avg("completion_time_ms"))["v"]

    total = totals["total"] or 0
    success_rate = round(100 * totals["successful"] / total, 1) if total else None

    reasons = (
        attempts.filter(success=False).values("safe_failure_reason").annotate(count=Count("id")).order_by("-count")
    )
    reason_labels = dict(LoginAttempt.FailureReason.choices)

    return {
        "start": start,
        "end": end,
        "total": total,
        "successful": totals["successful"],
        "failed": totals["failed"],
        "blocked": totals["blocked"],
        "lockout_events": qs.filter(event_type=LoginAttempt.EventType.ACCOUNT_LOCKED).count(),
        "success_rate": success_rate,
        "avg_completion_seconds": round(avg_all / 1000, 1) if avg_all is not None else None,
        "avg_success_seconds": round(avg_success / 1000, 1) if avg_success is not None else None,
        "timed_attempts": timing.count(),
        "failure_reasons": [
            {"label": reason_labels.get(r["safe_failure_reason"], "Other"), "count": r["count"]} for r in reasons
        ],
        "daily": daily_activity(start, end, user=user),
    }


def daily_activity(start, end, user=None):
    """Successful and failed login attempts per day (for line/bar charts)."""
    begin, finish = _aware_bounds(start, end)
    qs = LoginAttempt.objects.filter(timestamp__gte=begin, timestamp__lt=finish, event_type__in=LOGIN_EVENTS)
    if user is not None:
        qs = qs.filter(user=user)
    rows = (
        qs.annotate(day=TruncDate("timestamp", tzinfo=timezone.get_current_timezone()))
        .values("day")
        .annotate(ok=Count("id", filter=Q(success=True)), bad=Count("id", filter=Q(success=False)))
    )
    by_day = {row["day"]: row for row in rows}
    labels, success, failed = [], [], []
    day = start
    while day <= end:
        row = by_day.get(day, {})
        labels.append(day.strftime("%d %b"))
        success.append(row.get("ok", 0))
        failed.append(row.get("bad", 0))
        day += timedelta(days=1)
    return {"labels": labels, "success": success, "failed": failed}


def registration_stats(days=30):
    """New ordinary users (not administrators) per day for the last `days` days."""
    end = timezone.localdate()
    start = end - timedelta(days=days - 1)
    begin, finish = _aware_bounds(start, end)
    rows = (
        User.objects.filter(date_joined__gte=begin, date_joined__lt=finish, is_staff=False, is_superuser=False)
        .annotate(day=TruncDate("date_joined", tzinfo=timezone.get_current_timezone()))
        .values("day")
        .annotate(count=Count("id"))
    )
    by_day = {row["day"]: row["count"] for row in rows}
    labels, counts = [], []
    day = start
    while day <= end:
        labels.append(day.strftime("%d %b"))
        counts.append(by_day.get(day, 0))
        day += timedelta(days=1)
    return {"labels": labels, "counts": counts}


def image_category_distribution():
    """Number of active images and enrolled users per category."""
    labels, images, users = [], [], []
    for value, label in AuthenticationImage.Category.choices:
        labels.append(label)
        images.append(AuthenticationImage.objects.filter(category=value, is_active=True).count())
        users.append(AuthenticationImage.objects.filter(category=value).aggregate(n=Count("credentials"))["n"])
    return {"labels": labels, "images": images, "users": users}


def admin_overview():
    """The eight headline statistics of the administrator dashboard."""
    users = User.objects.filter(is_staff=False, is_superuser=False)
    attempts = LoginAttempt.objects.filter(event_type__in=LOGIN_EVENTS)
    counts = attempts.aggregate(
        total=Count("id"),
        successful=Count("id", filter=Q(success=True)),
        failed=Count("id", filter=Q(success=False)),
    )
    return {
        "total_users": users.count(),
        "active_users": users.filter(is_active=True).count(),
        "inactive_users": users.filter(is_active=False).count(),
        "total_attempts": counts["total"],
        "successful_attempts": counts["successful"],
        "failed_attempts": counts["failed"],
        "locked_accounts": currently_locked_queryset().count(),
        "active_images": AuthenticationImage.objects.filter(is_active=True).count(),
    }
