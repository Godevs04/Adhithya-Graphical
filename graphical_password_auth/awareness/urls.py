from django.urls import path

from . import views

app_name = "awareness"

urlpatterns = [
    path("security-awareness/", views.security_awareness, name="security_awareness"),
    path("quiz/", views.quiz, name="quiz"),
    path("quiz/submit/", views.quiz_submit, name="quiz_submit"),
]
