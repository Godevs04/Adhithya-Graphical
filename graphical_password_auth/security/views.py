from django.core.paginator import Paginator
from django.shortcuts import render

from core.decorators import user_required

from . import analytics
from .models import LoginAttempt, SecurityAuditLog


@user_required
def security_history(request):
    """
    Module 08 – the signed-in user's own login history.

    The query is always filtered by request.user, so a user can never see
    another user's records (there is no user id in the URL to tamper with).
    """
    attempts = LoginAttempt.objects.filter(user=request.user)
    result = request.GET.get("result", "")
    if result == "success":
        attempts = attempts.filter(success=True)
    elif result == "failed":
        attempts = attempts.filter(success=False)
    page = Paginator(attempts, 15).get_page(request.GET.get("page"))
    activity = SecurityAuditLog.objects.filter(target_user=request.user)[:10]
    return render(
        request,
        "security/history.html",
        {"page_obj": page, "result": result, "activity": activity},
    )


@user_required
def evaluation(request):
    """Module 11 – evaluation metrics for the signed-in user's own account."""
    start, end = analytics.parse_date_range(request)
    summary = analytics.evaluation_summary(start, end, user=request.user)
    return render(request, "security/evaluation.html", {"summary": summary, "scope": "personal"})
