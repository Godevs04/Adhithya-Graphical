from django.conf import settings


def site_context(request):
    """Values available in every template."""
    return {
        "SITE_NAME": "GraphiPass",
        "SITE_TAGLINE": "Graphical Password Authentication System",
        "GP_CLICK_POINTS": settings.GRAPHICAL_PASSWORD["CLICK_POINTS"],
    }
