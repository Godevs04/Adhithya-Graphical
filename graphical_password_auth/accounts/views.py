from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from authentication import flow
from authentication.models import GraphicalCredential
from core.decorators import anonymous_only, user_required
from security.models import SecurityAuditLog
from security.services import is_throttled, record_audit_event

from . import services
from .forms import ProfileForm, RecoveryRequestForm, RegistrationForm


@anonymous_only
@require_http_methods(["GET", "POST"])
def register(request):
    """Module 01 – create an account, then continue to graphical password enrollment."""
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = services.register_user(form)
        services.send_verification_email(request, user)
        flow.start_enrollment(request, user, purpose="registration")
        messages.success(
            request,
            "Account created! Now choose an image and create your graphical password. "
            "A verification link has also been sent to your e-mail.",
        )
        return redirect("authentication:enroll")
    return render(request, "accounts/register.html", {"form": form})


@user_required
@require_http_methods(["GET", "POST"])
def profile(request):
    """View and update the signed-in user's profile."""
    form = ProfileForm(request.POST if request.method == "POST" else None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        email_changed = "email" in form.changed_data
        user = form.save(commit=False)
        if email_changed:
            user.email_verified = False
        user.save()
        record_audit_event(
            SecurityAuditLog.EventType.PROFILE_UPDATED,
            "Profile details updated" + (" (e-mail changed)." if email_changed else "."),
            actor=user,
            target_user=user,
        )
        if email_changed:
            services.send_verification_email(request, user)
            messages.info(request, "Your e-mail changed. Please verify the new address using the link we sent.")
        messages.success(request, "Profile updated successfully.")
        return redirect("accounts:profile")
    credential = GraphicalCredential.objects.select_related("authentication_image").filter(user=request.user).first()
    return render(request, "accounts/profile.html", {"form": form, "credential": credential})


def verify_email(request, uidb64, token):
    user = services.verify_email(uidb64, token)
    if user is None:
        messages.error(request, "This verification link is invalid or has expired.")
    else:
        messages.success(request, "Thank you – your e-mail address is verified.")
    return redirect("dashboard:home" if request.user.is_authenticated else "authentication:login")


@user_required
@require_POST
def resend_verification(request):
    if request.user.email_verified:
        messages.info(request, "Your e-mail address is already verified.")
    elif is_throttled(request, scope=f"resend-verify-{request.user.pk}"):
        messages.error(request, "Too many requests. Please wait a minute and try again.")
    else:
        services.send_verification_email(request, request.user)
        messages.success(request, "A new verification link has been sent to your e-mail address.")
    return redirect("dashboard:home")


@require_http_methods(["GET", "POST"])
def recovery_request(request):
    """Module 12 – step 1: ask for the registered e-mail address."""
    form = RecoveryRequestForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        if is_throttled(request, scope="recovery"):
            messages.error(request, "Too many recovery requests. Please wait a minute and try again.")
        else:
            services.send_recovery_email(request, form.cleaned_data["email"])
            # Same response whether or not the address exists.
            return redirect("accounts:recovery_sent")
    return render(request, "accounts/recovery_request.html", {"form": form})


def recovery_sent(request):
    return render(request, "accounts/recovery_sent.html")


def recovery_confirm(request, uidb64, token):
    """
    Module 12 – step 2: the user opened the e-mailed link.

    A valid link starts a "recovery" enrollment flow. The previous graphical
    password is never shown; it is replaced when the new one is confirmed.
    """
    user = services.check_recovery_link(uidb64, token)
    if user is None:
        return render(request, "accounts/recovery_invalid.html", status=400)
    flow.clear_login_challenge(request)
    flow.start_enrollment(request, user, purpose="recovery")
    messages.success(request, "Identity verified. Please create a new graphical password.")
    return redirect("authentication:enroll")
