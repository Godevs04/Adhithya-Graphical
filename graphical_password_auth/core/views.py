from django.conf import settings
from django.shortcuts import render

from gallery.models import AuthenticationImage


def home(request):
    """Landing page."""
    context = {
        # A photograph (not an abstract pattern) for the hero illustration.
        "showcase_images": AuthenticationImage.objects.filter(is_active=True)
        .exclude(category=AuthenticationImage.Category.ABSTRACT)
        .order_by("-category", "title")[:3],
        "policy": settings.GRAPHICAL_PASSWORD,
    }
    return render(request, "public/home.html", context)


def about(request):
    """About the project page."""
    return render(request, "public/about.html", {"policy": settings.GRAPHICAL_PASSWORD})


def error_403(request, exception=None):
    return render(request, "errors/403.html", status=403)


def error_404(request, exception=None):
    return render(request, "errors/404.html", status=404)
