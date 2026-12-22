"""User dashboard (Module 06) and administrator dashboard (Module 09)."""

from datetime import date, timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.core.paginator import Paginator
from django.db.models import Count, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from authentication.models import GraphicalCredential
from core.decorators import admin_required, anonymous_only, user_required
from gallery.forms import AuthenticationImageForm
from gallery.models import AuthenticationImage
from security import analytics
from security.models import AccountLockout, LoginAttempt, SecurityAuditLog
from security.services import admin_unlock_account, currently_locked_queryset, is_throttled, record_audit_event

from . import services
from .forms import AdminLoginForm

User = get_user_model()
PAGE_SIZE = 15


def _page(request, queryset):
    return Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))


# ---------------------------------------------------------------------------
# User dashboard
# ---------------------------------------------------------------------------
@user_required
def home(request):
    context = services.user_dashboard_data(request.user)
    return render(request, "dashboard/home.html", context)


# ---------------------------------------------------------------------------
# Administrator login
# ---------------------------------------------------------------------------
@anonymous_only
@require_http_methods(["GET", "POST"])
def admin_login(request):
    form = AdminLoginForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        if is_throttled(request, scope="admin-login"):
            messages.error(request, "Too many attempts. Please wait a minute.")
        else:
            user, error = services.attempt_admin_login(
                request, form.cleaned_data["username"], form.cleaned_data["password"]
            )
            if user:
                login(request, user, backend="django.contrib.auth.backends.ModelBackend")
                messages.success(request, f"Welcome, {user.display_name}.")
                next_url = request.GET.get("next", "")
                if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                    return redirect(next_url)
                return redirect("dashboard:admin_home")
            messages.error(request, error)
    return render(request, "admin_dashboard/login.html", {"form": form})


# ---------------------------------------------------------------------------
# Administrator dashboard pages
# ---------------------------------------------------------------------------
@admin_required
def admin_home(request):
    today = timezone.localdate()
    start = today - timedelta(days=13)
    stats = analytics.admin_overview()
    # Each card: (label, value, Bootstrap icon, colour tone, optional link).
    stat_cards = [
        {"label": "Registered users", "value": stats["total_users"], "icon": "bi-people", "tone": "tone-blue"},
        {"label": "Active users", "value": stats["active_users"], "icon": "bi-person-check", "tone": "tone-green"},
        {"label": "Inactive users", "value": stats["inactive_users"], "icon": "bi-person-dash", "tone": "tone-slate"},
        {"label": "Active images", "value": stats["active_images"], "icon": "bi-images", "tone": "tone-violet"},
        {
            "label": "Authentication attempts",
            "value": stats["total_attempts"],
            "icon": "bi-arrow-left-right",
            "tone": "tone-blue",
        },
        {
            "label": "Successful attempts",
            "value": stats["successful_attempts"],
            "icon": "bi-check2-circle",
            "tone": "tone-green",
        },
        {
            "label": "Failed attempts",
            "value": stats["failed_attempts"],
            "icon": "bi-x-circle",
            "tone": "tone-red",
            "url": reverse("dashboard:admin_failed"),
        },
        {
            "label": "Locked accounts",
            "value": stats["locked_accounts"],
            "icon": "bi-lock",
            "tone": "tone-amber",
            "url": reverse("dashboard:admin_locked"),
        },
    ]
    context = {
        "stats": stats,
        "stat_cards": stat_cards,
        "daily": analytics.daily_activity(start, today),
        "registrations": analytics.registration_stats(30),
        "categories": analytics.image_category_distribution(),
        "recent_attempts": LoginAttempt.objects.select_related("user")[:8],
        "locked": currently_locked_queryset()[:5],
    }
    return render(request, "admin_dashboard/home.html", context)


@admin_required
def admin_users(request):
    users = (
        User.objects.annotate(
            attempts=Count("login_attempts"),
            failures=Count("login_attempts", filter=Q(login_attempts__success=False)),
        )
        .select_related("graphical_credential__authentication_image", "lockout")
        .order_by("-date_joined")
    )
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    role = request.GET.get("role", "")
    if query:
        users = users.filter(Q(username__icontains=query) | Q(full_name__icontains=query) | Q(email__icontains=query))
    if status == "active":
        users = users.filter(is_active=True)
    elif status == "inactive":
        users = users.filter(is_active=False)
    if role in User.Role.values:
        users = users.filter(role=role)
    context = {
        "page_obj": _page(request, users),
        "q": query,
        "status": status,
        "role": role,
        "roles": User.Role.choices,
    }
    return render(request, "admin_dashboard/users.html", context)


@admin_required
@require_POST
def admin_user_toggle(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    try:
        services.set_user_active(target, not target.is_active, request.user)
        messages.success(request, f"Account '{target.username}' is now {'active' if target.is_active else 'inactive'}.")
    except ValueError as error:
        messages.error(request, str(error))
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("dashboard:admin_users")


@admin_required
def admin_images(request):
    images = AuthenticationImage.objects.annotate(users=Count("credentials")).order_by("category", "title")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    status = request.GET.get("status", "")
    if query:
        images = images.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category in AuthenticationImage.Category.values:
        images = images.filter(category=category)
    if status == "active":
        images = images.filter(is_active=True)
    elif status == "inactive":
        images = images.filter(is_active=False)
    context = {
        "page_obj": Paginator(images, 12).get_page(request.GET.get("page")),
        "q": query,
        "category": category,
        "status": status,
        "categories": AuthenticationImage.Category.choices,
    }
    return render(request, "admin_dashboard/images.html", context)


@admin_required
@require_http_methods(["GET", "POST"])
def admin_image_form(request, image_id=None):
    image = get_object_or_404(AuthenticationImage, pk=image_id) if image_id else None
    in_use = image.credentials.count() if image else 0
    old_file = image.image.name if image else None
    form = AuthenticationImageForm(
        request.POST if request.method == "POST" else None, request.FILES or None, instance=image
    )
    if request.method == "POST" and form.is_valid():
        if image and in_use and "image" in form.changed_data:
            # Users' click points belong to the old picture; replacing it would lock them out.
            form.add_error(
                "image", f"This image is used by {in_use} user(s). Add a new image instead of replacing the file."
            )
        else:
            saved = form.save()
            event = SecurityAuditLog.EventType.IMAGE_UPDATED if image else SecurityAuditLog.EventType.IMAGE_ADDED
            record_audit_event(event, f"Image '{saved.title}' {'updated' if image else 'added'}.", actor=request.user)
            if image and old_file and old_file != saved.image.name:
                image.image.storage.delete(old_file)
            messages.success(request, f"Image '{saved.title}' saved.")
            return redirect("dashboard:admin_images")
    context = {
        "form": form,
        "image": image,
        "in_use": in_use,
        "max_mb": settings.AUTH_IMAGE_MAX_UPLOAD_MB,
    }
    return render(request, "admin_dashboard/image_form.html", context)


@admin_required
@require_POST
def admin_image_delete(request, image_id):
    image = get_object_or_404(AuthenticationImage, pk=image_id)
    title = image.title
    try:
        file_name = image.image.name
        storage = image.image.storage
        image.delete()
        storage.delete(file_name)
        record_audit_event(SecurityAuditLog.EventType.IMAGE_REMOVED, f"Image '{title}' removed.", actor=request.user)
        messages.success(request, f"Image '{title}' removed.")
    except ProtectedError:
        image.is_active = False
        image.save(update_fields=["is_active", "updated_at"])
        record_audit_event(
            SecurityAuditLog.EventType.IMAGE_UPDATED,
            f"Image '{title}' is in use, so it was deactivated instead of removed.",
            actor=request.user,
        )
        messages.warning(
            request, f"'{title}' is used by enrolled users, so it was deactivated (hidden from the gallery) instead."
        )
    return redirect("dashboard:admin_images")


def _filtered_attempts(request, base):
    query = request.GET.get("q", "").strip()
    result = request.GET.get("result", "")
    event = request.GET.get("event", "")
    start = request.GET.get("start", "")
    end = request.GET.get("end", "")
    qs = base.select_related("user")
    if query:
        qs = qs.filter(Q(attempted_username__icontains=query) | Q(user__username__icontains=query))
    if result == "success":
        qs = qs.filter(success=True)
    elif result == "failed":
        qs = qs.filter(success=False)
    if event in LoginAttempt.EventType.values:
        qs = qs.filter(event_type=event)
    if start:
        qs = qs.filter(timestamp__date__gte=start) if _valid_date(start) else qs
    if end:
        qs = qs.filter(timestamp__date__lte=end) if _valid_date(end) else qs
    filters = {"q": query, "result": result, "event": event, "start": start, "end": end}
    return qs, filters


def _valid_date(value):
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


@admin_required
def admin_login_activity(request):
    qs, filters = _filtered_attempts(request, LoginAttempt.objects.all())
    context = {
        "page_obj": _page(request, qs),
        "filters": filters,
        "events": LoginAttempt.EventType.choices,
        "title": "Login Activity",
        "mode": "all",
    }
    return render(request, "admin_dashboard/login_activity.html", context)


@admin_required
def admin_failed_attempts(request):
    qs, filters = _filtered_attempts(request, LoginAttempt.objects.filter(success=False))
    reason = request.GET.get("reason", "")
    if reason in LoginAttempt.FailureReason.values:
        qs = qs.filter(safe_failure_reason=reason)
    filters["reason"] = reason
    context = {
        "page_obj": _page(request, qs),
        "filters": filters,
        "events": LoginAttempt.EventType.choices,
        "reasons": LoginAttempt.FailureReason.choices,
        "title": "Failed Attempts",
        "mode": "failed",
    }
    return render(request, "admin_dashboard/login_activity.html", context)


@admin_required
def admin_locked_accounts(request):
    history = AccountLockout.objects.select_related("user").filter(total_lockouts__gt=0).order_by("-locked_at")
    context = {"locked": currently_locked_queryset().order_by("lockout_until"), "history": history[:20]}
    return render(request, "admin_dashboard/locked_accounts.html", context)


@admin_required
@require_POST
def admin_unlock(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    if admin_unlock_account(target, request.user):
        messages.success(request, f"Account '{target.username}' has been unlocked.")
    else:
        messages.info(request, f"Account '{target.username}' was not locked.")
    return redirect("dashboard:admin_locked")


@admin_required
def admin_analytics(request):
    start, end = analytics.parse_date_range(request)
    summary = analytics.evaluation_summary(start, end)
    return render(request, "admin_dashboard/analytics.html", {"summary": summary, "scope": "application"})


@admin_required
def admin_audit_logs(request):
    logs = SecurityAuditLog.objects.select_related("actor", "target_user")
    query = request.GET.get("q", "").strip()
    event = request.GET.get("event", "")
    if query:
        logs = logs.filter(
            Q(description__icontains=query)
            | Q(actor__username__icontains=query)
            | Q(target_user__username__icontains=query)
        )
    if event in SecurityAuditLog.EventType.values:
        logs = logs.filter(event_type=event)
    context = {
        "page_obj": _page(request, logs),
        "q": query,
        "event": event,
        "events": SecurityAuditLog.EventType.choices,
    }
    return render(request, "admin_dashboard/audit_logs.html", context)


@admin_required
def admin_settings(request):
    """Read-only view of the security configuration (changed via .env)."""
    context = {
        "policy": settings.GRAPHICAL_PASSWORD,
        "image_rules": {
            "max_mb": settings.AUTH_IMAGE_MAX_UPLOAD_MB,
            "formats": ", ".join(settings.AUTH_IMAGE_ALLOWED_FORMATS),
            "min_size": f"{settings.AUTH_IMAGE_MIN_WIDTH} × {settings.AUTH_IMAGE_MIN_HEIGHT} px",
        },
        "session_minutes": settings.SESSION_COOKIE_AGE // 60,
        "recovery_minutes": settings.PASSWORD_RESET_TIMEOUT // 60,
        "email_backend": settings.EMAIL_BACKEND.rsplit(".", 2)[-2],
        "debug": settings.DEBUG,
        "key_configured": bool(settings.GRAPHICAL_PASSWORD_ENCRYPTION_KEY),
        "credential_count": GraphicalCredential.objects.count(),
    }
    return render(request, "admin_dashboard/settings.html", context)
