"""Module 10 – security awareness page and educational quiz.

The quiz is purely educational: it never touches real credentials.
"""

import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .models import QuizQuestion, QuizResult


def security_awareness(request):
    return render(request, "awareness/security_awareness.html")


def quiz(request):
    questions = list(QuizQuestion.objects.filter(is_active=True)[:5])
    # Answers and explanations are educational content, so sending them to the
    # browser for instant feedback is acceptable. The final score is still
    # recalculated on the server.
    quiz_data = [
        {
            "id": q.id,
            "question": q.question,
            "options": [{"key": key, "text": text} for key, text in q.options()],
            "correct": q.correct_option,
            "explanation": q.explanation,
        }
        for q in questions
    ]
    previous = request.user.quiz_results.all()[:5] if request.user.is_authenticated else []
    return render(request, "awareness/quiz.html", {"quiz_data": quiz_data, "previous_results": previous})


@require_POST
def quiz_submit(request):
    """Score the answers on the server. Saves a QuizResult for signed-in users."""
    try:
        answers = json.loads(request.body.decode("utf-8")).get("answers", {})
        if not isinstance(answers, dict):
            raise ValueError
    except (ValueError, UnicodeDecodeError, AttributeError):
        return JsonResponse({"success": False, "message": "Invalid submission."}, status=400)

    questions = list(QuizQuestion.objects.filter(is_active=True)[:5])
    if not questions:
        return JsonResponse({"success": False, "message": "The quiz has no questions yet."}, status=400)
    correct = sum(1 for q in questions if str(answers.get(str(q.id), "")).upper() == q.correct_option)
    total = len(questions)
    score = round(100 * correct / total)
    saved = False
    if request.user.is_authenticated:
        QuizResult.objects.create(user=request.user, total_questions=total, correct_answers=correct, score=score)
        saved = True
    return JsonResponse({"success": True, "correct": correct, "total": total, "score": score, "saved": saved})
