"""
Small helpers that keep track of multi-step flows in the Django session.

Enrollment flow
    Who is allowed to enroll a graphical password, and why:
      * "registration" – a user who has just registered;
      * "recovery"     – a user who opened a valid recovery e-mail link;
      * "change"       – a signed-in user who re-entered their recovery password.
    The session stores only the user id, the purpose and an expiry time.

Login challenge
    After the user types their username/e-mail, the session remembers that
    identifier and which image was shown, so the verification request cannot
    switch to a different account.
"""

import time

from django.conf import settings
from django.contrib.auth import get_user_model

ENROLLMENT_KEY = "gp_enrollment"
LOGIN_KEY = "gp_login_challenge"
ENROLLMENT_SECONDS = 30 * 60

User = get_user_model()


def start_enrollment(request, user, purpose):
    request.session[ENROLLMENT_KEY] = {
        "user_id": user.pk,
        "purpose": purpose,
        "expires": time.time() + ENROLLMENT_SECONDS,
    }


def get_enrollment(request):
    """
    Return (user, purpose) for a valid enrollment flow, otherwise (None, None).

    A "change" flow is valid only while the same user is signed in.
    """
    data = request.session.get(ENROLLMENT_KEY)
    if not data or data.get("expires", 0) < time.time():
        request.session.pop(ENROLLMENT_KEY, None)
        return None, None
    user = User.objects.filter(pk=data.get("user_id"), is_active=True).first()
    if user is None:
        return None, None
    purpose = data.get("purpose")
    if purpose == "change" and (not request.user.is_authenticated or request.user.pk != user.pk):
        return None, None
    return user, purpose


def finish_enrollment(request):
    request.session.pop(ENROLLMENT_KEY, None)


def start_login_challenge(request, identifier, image_id):
    request.session[LOGIN_KEY] = {
        "identifier": identifier,
        "image_id": image_id,
        "issued_at": time.time(),
    }


def get_login_challenge(request):
    """Return the challenge dict if it exists and has not expired."""
    data = request.session.get(LOGIN_KEY)
    if not data:
        return None
    max_age = settings.GRAPHICAL_PASSWORD["LOGIN_CHALLENGE_SECONDS"]
    if time.time() - data.get("issued_at", 0) > max_age:
        request.session.pop(LOGIN_KEY, None)
        return None
    return data


def clear_login_challenge(request):
    request.session.pop(LOGIN_KEY, None)
