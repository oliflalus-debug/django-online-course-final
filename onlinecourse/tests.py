"""Tests for assessment scoring and result rendering."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Choice, Course, Enrollment, Question, Submission


class AssessmentTests(TestCase):
    """Exercise the successful assessment workflow."""

    def setUp(self):
        self.user = User.objects.create_user("dian", password="course-test")
        self.course = Course.objects.create(
            name="Django Application Development",
            description="Build database-backed web applications.",
        )
        self.enrollment = Enrollment.objects.create(user=self.user, course=self.course)
        self.question = Question.objects.create(
            course=self.course,
            content="Which framework is used by this application?",
            grade=100,
        )
        self.correct_choice = Choice.objects.create(
            question=self.question,
            content="Django",
            is_correct=True,
        )
        Choice.objects.create(
            question=self.question,
            content="Express",
            is_correct=False,
        )

    def test_question_scores_only_exact_correct_choices(self):
        self.assertTrue(self.question.is_get_score([self.correct_choice.id]))
        self.assertFalse(self.question.is_get_score([]))

    def test_successful_result_contains_congratulations_and_score(self):
        submission = Submission.objects.create(enrollment=self.enrollment)
        submission.choices.add(self.correct_choice)
        self.client.force_login(self.user)
        response = self.client.get(
            reverse(
                "onlinecourse:show_exam_result",
                args=(self.course.id, submission.id),
            )
        )
        self.assertContains(response, "Congratulations")
        self.assertContains(response, "100%")
        self.assertContains(response, "Exam Results")
