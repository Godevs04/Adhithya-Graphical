"""
Business logic for graphical passwords: enrollment and verification.

Coordinates
-----------
The browser sends every click as normalised coordinates (x, y) between 0 and 1,
measured on the *displayed image content*: x = 0 is the left edge of the
picture and x = 1 the right edge, whatever size the picture is shown at. This
makes the password independent of screen size.

Tolerance
---------
Two clicks "match" when the distance between them is at most
TOLERANCE_PERCENT % of the image diagonal. The distance is computed in the
image's real proportions (a 1.0 step in x on a wide image is longer than a
1.0 step in y), so the accepted area is a true circle on screen.
"""

import hashlib
import hmac
import logging
import math
from dataclasses import dataclass

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q

from gallery.models import AuthenticationImage
from security import services as security_services
from security.models import LoginAttempt, SecurityAuditLog

from .encryption import CredentialDecryptionError, decrypt_points, encrypt_points
from .models import GraphicalCredential
from .validators import PointValidationError, points_too_close

logger = logging.getLogger("graphipass.auth")
User = get_user_model()
Reason = LoginAttempt.FailureReason


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------
def tolerance_fraction():
    """Tolerance radius as a fraction of the diagonal (5 % -> 0.05)."""
    return settings.GRAPHICAL_PASSWORD["TOLERANCE_PERCENT"] / 100.0


def normalized_distance(point_a, point_b, image_width, image_height):
    """
    Distance between two normalised points divided by the image diagonal.

    Example: on an 800 x 600 image the diagonal is 1000 px. Points 30 px apart
    horizontally give 30 / 1000 = 0.03, i.e. 3 % of the diagonal.
    """
    width = image_width or 1
    height = image_height or 1
    diagonal = math.hypot(width, height)
    dx_pixels = (point_a[0] - point_b[0]) * width
    dy_pixels = (point_a[1] - point_b[1]) * height
    return math.hypot(dx_pixels, dy_pixels) / diagonal


def sequences_match(submitted, enrolled, image_width, image_height):
    """
    True only if both sequences have the same length and EVERY submitted point
    is within tolerance of the enrolled point at the same position (order matters).

    All points are always checked – the loop does not stop at the first wrong
    point – so the response time does not reveal which point was wrong.
    """
    if len(submitted) != len(enrolled):
        return False
    limit = tolerance_fraction()
    all_points_match = True
    for submitted_point, enrolled_point in zip(submitted, enrolled, strict=True):
        point_ok = normalized_distance(submitted_point, enrolled_point, image_width, image_height) <= limit
        all_points_match = all_points_match and point_ok
    return all_points_match


# ---------------------------------------------------------------------------
# Enrollment
# ---------------------------------------------------------------------------
class EnrollmentError(ValueError):
    """Enrollment could not be completed. The message is safe to display."""


def active_images():
    return AuthenticationImage.objects.filter(is_active=True)


@transaction.atomic
def enroll_graphical_password(user, image_id, points, confirmation_points, *, purpose="registration", actor=None):
    """
    Create or replace the user's graphical credential.

    * `points` – the new sequence (already validated by `parse_points`).
    * `confirmation_points` – the same sequence clicked a second time; it must
      match `points` within tolerance, like typing a new password twice.

    Re-enrollment replaces the old encrypted data and increases the version,
    which also invalidates any outstanding account-recovery link.
    """
    try:
        image = active_images().get(pk=image_id)
    except (AuthenticationImage.DoesNotExist, ValueError, TypeError) as error:
        raise EnrollmentError("The selected image is not available. Please choose another image.") from error

    if points_too_close(points, image.width, image.height):
        raise EnrollmentError("Two of your points are too close together. Choose clearly separate points.")

    if not sequences_match(confirmation_points, points, image.width, image.height):
        raise EnrollmentError("The confirmation clicks did not match your chosen points. Please try again.")

    encrypted = encrypt_points(image.pk, points)
    credential = GraphicalCredential.objects.select_for_update().filter(user=user).first()
    if credential is None:
        credential = GraphicalCredential.objects.create(
            user=user, authentication_image=image, encrypted_coordinate_data=encrypted
        )
        event = SecurityAuditLog.EventType.ENROLLMENT
        description = f"Graphical password enrolled using image '{image.title}'."
    else:
        credential.authentication_image = image
        credential.encrypted_coordinate_data = encrypted
        credential.credential_version += 1
        credential.save()
        event = SecurityAuditLog.EventType.CREDENTIAL_CHANGED
        description = (
            f"Graphical password replaced (version {credential.credential_version}) using image '{image.title}'."
        )

    if purpose == "recovery":
        event = SecurityAuditLog.EventType.RECOVERY_COMPLETED
        description = "Account recovered: " + description[0].lower() + description[1:]
        # A recovered account starts with a clean failure counter.
        lockout = security_services.get_lockout_for_update(user)
        security_services.reset_failed_attempts(lockout)

    security_services.record_audit_event(event, description, actor=actor or user, target_user=user)
    logger.info("Graphical credential saved for user %s (purpose=%s).", user.pk, purpose)
    return credential


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------
def find_user_by_identifier(identifier):
    """Look up an account by username or e-mail (case-insensitive)."""
    identifier = (identifier or "").strip()
    if not identifier:
        return None
    return User.objects.filter(Q(username__iexact=identifier) | Q(email__iexact=identifier)).first()


def decoy_image_for(identifier):
    """
    Choose a stable "decoy" image for an identifier that has no usable account.

    The same unknown username always gets the same picture, so an attacker
    cannot tell real and fake accounts apart by looking at the login page.
    """
    images = list(active_images().order_by("pk").values_list("pk", flat=True))
    if not images:
        return None
    digest = hmac.new(settings.SECRET_KEY.encode(), identifier.strip().lower().encode(), hashlib.sha256).digest()
    index = int.from_bytes(digest[:4], "big") % len(images)
    return AuthenticationImage.objects.get(pk=images[index])


def login_image_for(identifier):
    """Image to show on the login page: the user's own image or a decoy."""
    user = find_user_by_identifier(identifier)
    credential = None
    if user and user.is_active:
        credential = GraphicalCredential.objects.select_related("authentication_image").filter(user=user).first()
    if credential:
        return credential.authentication_image
    return decoy_image_for(identifier)


@dataclass
class LoginResult:
    success: bool
    user: object = None
    locked: bool = False
    lock_seconds_remaining: int = 0
    message: str = ""


GENERIC_FAILURE = "Authentication failed. Please check your image and click sequence and try again."


def _fail(reason, identifier, *, user=None, completion_time_ms=None):
    security_services.record_login_attempt(
        user=user,
        attempted_username=identifier,
        success=False,
        reason=reason,
        completion_time_ms=completion_time_ms,
    )
    return LoginResult(success=False, message=GENERIC_FAILURE)


def _locked_result(lockout):
    minutes = max(1, math.ceil(lockout.seconds_remaining / 60))
    return LoginResult(
        success=False,
        locked=True,
        lock_seconds_remaining=lockout.seconds_remaining,
        message=(
            "This account is temporarily locked because of repeated failed attempts. "
            f"Please try again in about {minutes} minute{'s' if minutes != 1 else ''}."
        ),
    )


def attempt_graphical_login(identifier, image_id, raw_points_or_error, completion_time_ms=None):
    """
    Verify a graphical login attempt.

    `raw_points_or_error` is either the parsed list of points or a
    PointValidationError raised while parsing (so that malformed submissions
    are still logged and counted as failures).

    The whole check runs inside one database transaction so that two
    simultaneous requests cannot both slip past the lockout counter.
    """
    with transaction.atomic():
        user = find_user_by_identifier(identifier)
        if user is None:
            return _fail(Reason.UNKNOWN_ACCOUNT, identifier, completion_time_ms=completion_time_ms)

        lockout = security_services.get_lockout_for_update(user)
        if lockout.is_currently_locked:
            security_services.record_login_attempt(
                user=user,
                attempted_username=identifier,
                success=False,
                reason=Reason.ACCOUNT_LOCKED,
                lockout_status=True,
                completion_time_ms=completion_time_ms,
            )
            return _locked_result(lockout)

        if not user.is_active:
            return _fail(Reason.ACCOUNT_INACTIVE, identifier, user=user, completion_time_ms=completion_time_ms)

        credential = GraphicalCredential.objects.select_related("authentication_image").filter(user=user).first()
        if credential is None:
            return _fail(Reason.NO_CREDENTIAL, identifier, user=user, completion_time_ms=completion_time_ms)

        # Decide whether the attempt is correct. Each branch sets a safe reason.
        reason = None
        if isinstance(raw_points_or_error, PointValidationError):
            reason = Reason.INVALID_REQUEST
        else:
            try:
                stored_image_id, stored_points = decrypt_points(credential.encrypted_coordinate_data)
            except CredentialDecryptionError:
                # Not the user's fault (e.g. key changed). Do not count towards lockout.
                logger.error("Credential for user %s could not be decrypted.", user.pk)
                return _fail(Reason.CREDENTIAL_ERROR, identifier, user=user, completion_time_ms=completion_time_ms)

            image = credential.authentication_image
            try:
                submitted_image_id = int(image_id)
            except (TypeError, ValueError):
                submitted_image_id = None

            image_ok = submitted_image_id == stored_image_id == image.pk
            points_ok = sequences_match(raw_points_or_error, stored_points, image.width, image.height)
            if not image_ok:
                reason = Reason.IMAGE_MISMATCH
            elif not points_ok:
                reason = Reason.INVALID_SEQUENCE

        if reason is None:
            security_services.reset_failed_attempts(lockout)
            security_services.record_login_attempt(
                user=user, attempted_username=identifier, success=True, completion_time_ms=completion_time_ms
            )
            return LoginResult(success=True, user=user, message="Welcome back!")

        newly_locked = security_services.register_failed_attempt(lockout)
        security_services.record_login_attempt(
            user=user,
            attempted_username=identifier,
            success=False,
            reason=reason,
            lockout_status=newly_locked,
            completion_time_ms=completion_time_ms,
        )
        if newly_locked:
            security_services.record_lockout_event(user)
            return _locked_result(lockout)
        return LoginResult(success=False, message=GENERIC_FAILURE)
