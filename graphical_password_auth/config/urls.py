"""Root URL configuration."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "GraphiPass – Django Administration"
admin.site.site_title = "GraphiPass Admin"

urlpatterns = [
    path("", include("core.urls")),
    path("", include("accounts.urls")),
    path("", include("authentication.urls")),
    path("", include("security.urls")),
    path("", include("dashboard.urls")),
    path("", include("awareness.urls")),
    # Django's built-in admin site (low-level data maintenance for superusers).
    path("django-admin/", admin.site.urls),
]

handler403 = "core.views.error_403"
handler404 = "core.views.error_404"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
