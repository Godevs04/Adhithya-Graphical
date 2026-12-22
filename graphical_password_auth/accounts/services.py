"""Account-related business logic: registration e-mails and account recovery."""

import logging

from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from security.models import SecurityAuditLog
from security.services import record_audit_event

from .tokens import email_verification_token_generator, recovery_token_generator

logger = logging.getLogger("graphipass.accounts")
User = get_user_model()


def _build_link(request, url_name, user, token):
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    path = reverse(url_name, kwargs={"uidb64": uidb64, "token": token})
    return request.build_absolute_uri(path)


def user_from_uidb64(uidb64):
    try:
        pk = force_str(urlsafe_base64_decode(uidb64))
        return User.objects.get(pk=pk)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None


def register_user(form):
    """Save a new user from a valid RegistrationForm and write an audit entry."""
    user = form.save()
    record_audit_event(
        SecurityAuditLog.EventType.REGISTRATION,
        f"New account '{user.username}' registered.",
        actor=user,
        target_user=user,
    )
    return user


# ---------------------------------------------------------------------------
# E-mail verification
# ---------------------------------------------------------------------------
def send_verification_email(request, user):
    token = email_verification_token_generator.make_token(user)
    link = _build_link(request, "accounts:verify_email", user, token)
    body = render_to_string("emails/verify_email.txt", {"user": user, "link": link})
    send_mail("Verify your GraphiPass e-mail address", body, None, [user.email], fail_silently=True)


def verify_email(uidb64, token):
    """Mark the e-mail as verified if the link is valid. Returns the user or None."""
    user = user_from_uidb64(uidb64)
    if user is None or not email_verification_token_generator.check_token(user, token):
        return None
    if not user.email_verified:
        user.email_verified = True
        user.save(update_fields=["email_verified"])
        record_audit_event(
            SecurityAuditLog.EventType.EMAIL_VERIFIED, "E-mail address verified.", actor=user, target_user=user
        )
    return user


# ---------------------------------------------------------------------------
# Account recovery
# ---------------------------------------------------------------------------
def send_recovery_email(request, email):
    """
    Send a recovery link if an active account uses this e-mail address.

    The caller always shows the same "check your inbox" message, whether or
    not the account exists, so the page cannot be used to discover accounts.
    """
    user = User.objects.filter(email__iexact=email.strip(), is_active=True).first()
    if user is None:
        return False
    token = recovery_token_generator.make_token(user)
    link = _build_link(request, "accounts:recovery_confirm", user, token)
    body = render_to_string("emails/recovery_email.txt", {"user": user, "link": link})
    send_mail("Recover your GraphiPass account", body, None, [user.email], fail_silently=True)
    record_audit_event(
        SecurityAuditLog.EventType.RECOVERY_REQUESTED, "Account recovery link e-mailed.", target_user=user
    )
    logger.info("Recovery e-mail sent to user %s.", user.pk)
    return True


def check_recovery_link(uidb64, token):
    """Return the user if the recovery link is valid and not expired, else None."""
    user = user_from_uidb64(uidb64)
    if user is None or not user.is_active:
        return None
    if not recovery_token_generator.check_token(user, token):
        return None
    return user
