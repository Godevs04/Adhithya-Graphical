"""Access-control decorators used by the views."""

from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def admin_required(view_func):
    """
    Allow only active staff/superusers (Django's built-in admin flags).

    * Anonymous visitors are sent to the administrator login page.
    * Signed-in ordinary users receive HTTP 403 Forbidden.
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), login_url="dashboard:admin_login")
        if not request.user.is_administrator:
            raise PermissionDenied("Administrator access is required.")
        return view_func(request, *args, **kwargs)

    return wrapper


def user_required(view_func):
    """A signed-in account is required; visitors are sent to the graphical login page."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), login_url="authentication:login")
        return view_func(request, *args, **kwargs)

    return wrapper


def anonymous_only(view_func):
    """Pages such as login/register make no sense for a signed-in user."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, "You are already signed in.")
            if request.user.is_administrator:
                return redirect("dashboard:admin_home")
            return redirect("dashboard:home")
        return view_func(request, *args, **kwargs)

    return wrapper
