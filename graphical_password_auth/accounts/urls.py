from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("account/verify-email/resend/", views.resend_verification, name="resend_verification"),
    path("account/verify-email/<uidb64>/<token>/", views.verify_email, name="verify_email"),
    path("account/recovery/", views.recovery_request, name="recovery"),
    path("account/recovery/sent/", views.recovery_sent, name="recovery_sent"),
    path("account/recovery/<uidb64>/<token>/", views.recovery_confirm, name="recovery_confirm"),
]
