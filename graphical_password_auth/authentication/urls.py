from django.urls import path

from . import views

app_name = "authentication"

urlpatterns = [
    path("login/", views.login_start, name="login"),
    path("graphical-login/", views.graphical_login, name="graphical_login"),
    path("graphical-verify/", views.graphical_verify, name="graphical_verify"),
    path("graphical-enrollment/", views.enroll, name="enroll"),
    path("graphical-enrollment/save/", views.enroll_save, name="enroll_save"),
    path("graphical-password/change/", views.change_password, name="change_password"),
    path("logout/", views.logout_view, name="logout"),
]
