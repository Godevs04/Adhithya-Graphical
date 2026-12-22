from django.urls import path

from . import views

app_name = "security"

urlpatterns = [
    path("security-history/", views.security_history, name="history"),
    path("evaluation/", views.evaluation, name="evaluation"),
]
