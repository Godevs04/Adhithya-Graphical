from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("dashboard/", views.home, name="home"),
    path("admin-dashboard/login/", views.admin_login, name="admin_login"),
    path("admin-dashboard/", views.admin_home, name="admin_home"),
    path("admin-dashboard/users/", views.admin_users, name="admin_users"),
    path("admin-dashboard/users/<int:user_id>/toggle/", views.admin_user_toggle, name="admin_user_toggle"),
    path("admin-dashboard/images/", views.admin_images, name="admin_images"),
    path("admin-dashboard/images/add/", views.admin_image_form, name="admin_image_add"),
    path("admin-dashboard/images/<int:image_id>/edit/", views.admin_image_form, name="admin_image_edit"),
    path("admin-dashboard/images/<int:image_id>/delete/", views.admin_image_delete, name="admin_image_delete"),
    path("admin-dashboard/login-activity/", views.admin_login_activity, name="admin_activity"),
    path("admin-dashboard/failed-attempts/", views.admin_failed_attempts, name="admin_failed"),
    path("admin-dashboard/locked-accounts/", views.admin_locked_accounts, name="admin_locked"),
    path("admin-dashboard/locked-accounts/<int:user_id>/unlock/", views.admin_unlock, name="admin_unlock"),
    path("admin-dashboard/analytics/", views.admin_analytics, name="admin_analytics"),
    path("admin-dashboard/audit-logs/", views.admin_audit_logs, name="admin_audit"),
    path("admin-dashboard/settings/", views.admin_settings, name="admin_settings"),
]
