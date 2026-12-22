from django.contrib import admin

from .models import QuizQuestion, QuizResult


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ("question", "correct_option", "display_order", "is_active")
    list_filter = ("is_active",)


@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):
    list_display = ("user", "score", "correct_answers", "total_questions", "completed_at")
