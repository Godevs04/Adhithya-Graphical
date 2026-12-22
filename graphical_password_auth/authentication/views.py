"""
Views for graphical password enrollment and login.

JSON endpoints (`graphical_verify`, `enroll_save`) accept POST requests only
and are protected by Django's CSRF middleware: the browser sends the CSRF
token in the `X-CSRFToken` header.
"""

import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST

from accounts.forms import RecoveryPasswordConfirmForm
from core.decorators import anonymous_only, user_required
from gallery.models import AuthenticationImage
from security.models import LoginAttempt, SecurityAuditLog
from security.services import is_throttled, record_audit_event, record_login_attempt

from . import flow, services
from .forms import IdentifierForm
from .models import GraphicalCredential
from .validators import PointValidationError, parse_points

BACKEND = "django.contrib.auth.backends.ModelBackend"


def _read_json(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None


def _image_payload(image):
    """Only public information about the image is sent to the browser."""
    return {
        "id": image.pk,
        "url": image.image.url,
        "width": image.width,
        "height": image.height,
        "alt": image.alt_text,
        "title": image.title,
    }


# ---------------------------------------------------------------------------
# Login (Module 04)
# ---------------------------------------------------------------------------
@anonymous_only
@require_http_methods(["GET", "POST"])
def login_start(request):
    """Step 1: the user types a username or e-mail address."""
    form = IdentifierForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        identifier = form.cleaned_data["identifier"]
        image = services.login_image_for(identifier)
        if image is None:
            messages.error(request, "No authentication images are configured yet. Please contact the administrator.")
        else:
            flow.start_login_challenge(request, identifier, image.pk)
            return redirect("authentication:graphical_login")
    return render(request, "authentication/login.html", {"form": form})


@anonymous_only
def graphical_login(request):
    """Step 2: show the image. Enrolled points are never sent to the browser."""
    challenge = flow.get_login_challenge(request)
    if not challenge:
        messages.info(request, "Please enter your username or e-mail to begin.")
        return redirect("authentication:login")
    image = AuthenticationImage.objects.filter(pk=challenge["image_id"]).first()
    if image is None:
        flow.clear_login_challenge(request)
        return redirect("authentication:login")
    context = {
        "identifier": challenge["identifier"],
        "image": image,
        "policy_max": settings.GRAPHICAL_PASSWORD["MAX_FAILED_ATTEMPTS"],
        "login_config": {
            "image": _image_payload(image),
            "maxPoints": settings.GRAPHICAL_PASSWORD["CLICK_POINTS"],
            "verifyUrl": reverse("authentication:graphical_verify"),
        },
    }
    return render(request, "authentication/graphical_login.html", context)


@require_POST
def graphical_verify(request):
    """Step 3: check the submitted click sequence (JSON in, JSON out)."""
    if is_throttled(request):
        record_login_attempt(attempted_username="", success=False, reason=LoginAttempt.FailureReason.THROTTLED)
        return JsonResponse(
            {"success": False, "message": "Too many attempts from this device. Please wait a minute."}, status=429
        )

    challenge = flow.get_login_challenge(request)
    if not challenge:
        record_login_attempt(success=False, reason=LoginAttempt.FailureReason.CHALLENGE_EXPIRED)
        return JsonResponse(
            {
                "success": False,
                "message": "Your login session expired. Please start again.",
                "redirect": reverse("authentication:login"),
            },
            status=400,
        )

    data = _read_json(request)
    if data is None:
        data = {}
    try:
        points = parse_points(data.get("points"))
    except PointValidationError as error:
        points = error

    completion_time_ms = data.get("duration_ms")
    try:
        completion_time_ms = max(0, min(int(completion_time_ms), 10 * 60 * 1000))
    except (TypeError, ValueError):
        completion_time_ms = None

    result = services.attempt_graphical_login(
        challenge["identifier"], data.get("image_id"), points, completion_time_ms=completion_time_ms
    )

    if result.success:
        flow.clear_login_challenge(request)
        login(request, result.user, backend=BACKEND)  # rotates the session key
        next_url = reverse("dashboard:admin_home") if result.user.is_administrator else reverse("dashboard:home")
        messages.success(request, f"Welcome back, {result.user.display_name}!")
        return JsonResponse({"success": True, "redirect": next_url})

    status = 423 if result.locked else 401
    return JsonResponse(
        {
            "success": False,
            "locked": result.locked,
            "lock_seconds": result.lock_seconds_remaining,
            "message": result.message,
        },
        status=status,
    )


@require_POST
def logout_view(request):
    """Secure logout: POST only, the whole session is flushed."""
    if request.user.is_authenticated:
        record_audit_event(
            SecurityAuditLog.EventType.LOGOUT, "Signed out.", actor=request.user, target_user=request.user
        )
    logout(request)
    messages.success(request, "You have been signed out securely.")
    return redirect("core:home")


# ---------------------------------------------------------------------------
# Enrollment (Modules 02, 03, 07, 12)
# ---------------------------------------------------------------------------
def enroll(request):
    """
    Choose an image (gallery) and then click the points on it.

    Allowed only inside a valid enrollment flow (registration, recovery or a
    confirmed credential change).
    """
    user, purpose = flow.get_enrollment(request)
    if user is None:
        if request.user.is_authenticated:
            return redirect("authentication:change_password")
        messages.error(request, "Your enrollment session has expired. Please sign in or recover your account.")
        return redirect("authentication:login")

    images = services.active_images()
    selected = None
    image_id = request.GET.get("image")
    if image_id:
        selected = images.filter(pk=image_id).first() if image_id.isdigit() else None
        if selected is None:
            messages.error(request, "That image is not available. Please choose another one.")
            return redirect("authentication:enroll")

    if selected is None:
        category = request.GET.get("category", "")
        if category in AuthenticationImage.Category.values:
            images = images.filter(category=category)
        context = {
            "images": images,
            "categories": AuthenticationImage.Category.choices,
            "active_category": category,
            "purpose": purpose,
            "enroll_user": user,
        }
        return render(request, "authentication/enroll_gallery.html", context)

    tolerance = settings.GRAPHICAL_PASSWORD["TOLERANCE_PERCENT"]
    context = {
        "image": selected,
        "purpose": purpose,
        "enroll_user": user,
        "tolerance_percent": tolerance,
        "enroll_config": {
            "image": _image_payload(selected),
            "maxPoints": settings.GRAPHICAL_PASSWORD["CLICK_POINTS"],
            "tolerancePercent": tolerance,
            "saveUrl": reverse("authentication:enroll_save"),
        },
    }
    return render(request, "authentication/enroll_canvas.html", context)


@require_POST
def enroll_save(request):
    """Receive the chosen points + confirmation clicks and store the credential."""
    user, purpose = flow.get_enrollment(request)
    if user is None:
        return JsonResponse(
            {"success": False, "message": "Your enrollment session has expired. Please start again."}, status=403
        )
    data = _read_json(request)
    if data is None:
        return JsonResponse({"success": False, "message": "Invalid request."}, status=400)
    try:
        points = parse_points(data.get("points"))
        confirmation = parse_points(data.get("confirmation_points"))
        services.enroll_graphical_password(user, data.get("image_id"), points, confirmation, purpose=purpose)
    except (PointValidationError, services.EnrollmentError) as error:
        return JsonResponse({"success": False, "message": str(error)}, status=400)

    flow.finish_enrollment(request)
    if purpose == "registration":
        login(request, user, backend=BACKEND)
        messages.success(request, "Your graphical password is ready. Welcome to your dashboard!")
        next_url = reverse("dashboard:home")
    elif purpose == "change":
        messages.success(request, "Your graphical password has been changed. Use the new image and points next time.")
        next_url = reverse("dashboard:home")
    else:  # recovery
        if request.user.is_authenticated:
            logout(request)
        messages.success(request, "Account recovered. Please sign in with your new graphical password.")
        next_url = reverse("authentication:login")
    return JsonResponse({"success": True, "redirect": next_url})


@user_required
@require_http_methods(["GET", "POST"])
def change_password(request):
    """
    Module 07: confirm identity with the recovery password, then re-enroll.
    The old click points are never displayed.
    """
    credential = GraphicalCredential.objects.select_related("authentication_image").filter(user=request.user).first()
    form = RecoveryPasswordConfirmForm(request.user, request.POST if request.method == "POST" else None)
    if request.method == "POST":
        if is_throttled(request, scope=f"confirm-{request.user.pk}"):
            messages.error(request, "Too many attempts. Please wait a minute and try again.")
        elif form.is_valid():
            flow.start_enrollment(request, request.user, purpose="change")
            return redirect("authentication:enroll")
        else:
            record_audit_event(
                SecurityAuditLog.EventType.CREDENTIAL_CONFIRMATION_FAILED,
                "Incorrect recovery password entered while changing the graphical password.",
                actor=request.user,
                target_user=request.user,
            )
    return render(request, "authentication/change_password.html", {"form": form, "credential": credential})
