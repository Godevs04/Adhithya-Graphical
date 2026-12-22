"""Module 10 – security awareness and quiz tests."""

import json

from core.testing import GraphiPassTestCase

from .models import QuizQuestion, QuizResult


class QuizTests(GraphiPassTestCase):
    def test_awareness_page_and_seeded_questions(self):
        """TC-QUIZ-01 | Open awareness page and quiz | Both load; five active questions exist (data migration)"""
        self.assertContains(self.client.get("/security-awareness/"), "Shoulder-surfing")
        self.assertEqual(QuizQuestion.objects.filter(is_active=True).count(), 5)
        self.assertEqual(len(self.client.get("/quiz/").context["quiz_data"]), 5)

    def test_quiz_scored_on_server_and_saved(self):
        """TC-QUIZ-02 | Signed-in user submits all-correct answers | Score 100% computed by server, QuizResult saved"""
        user = self.make_user()
        self.client.force_login(user)
        answers = {str(q.id): q.correct_option for q in QuizQuestion.objects.all()}
        response = self.client.post("/quiz/submit/", json.dumps({"answers": answers}), content_type="application/json")
        self.assertEqual(response.json()["score"], 100)
        self.assertEqual(QuizResult.objects.get(user=user).correct_answers, 5)

    def test_anonymous_quiz_not_saved(self):
        """TC-QUIZ-03 | Anonymous visitor submits one wrong answer set | Score returned (0%), nothing saved"""
        answers = {str(q.id): "Z" for q in QuizQuestion.objects.all()}
        response = self.client.post("/quiz/submit/", json.dumps({"answers": answers}), content_type="application/json")
        self.assertEqual(response.json()["score"], 0)
        self.assertFalse(response.json()["saved"])
        self.assertEqual(QuizResult.objects.count(), 0)
