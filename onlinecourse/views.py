"""Views for courses, enrollment, exam submission, and results."""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from .models import Choice, Course, Enrollment, Submission


def index(request):
    """List available courses."""
    return render(request, "onlinecourse/course_list_bootstrap.html", {"course_list": Course.objects.all()})


def course_details(request, course_id):
    """Display lessons and the assessment for one course."""
    course = get_object_or_404(Course, pk=course_id)
    return render(request, "onlinecourse/course_details_bootstrap.html", {"course": course})


@login_required
def enroll(request, course_id):
    """Enroll the signed-in learner in a course."""
    course = get_object_or_404(Course, pk=course_id)
    Enrollment.objects.get_or_create(user=request.user, course=course)
    return HttpResponseRedirect(reverse("onlinecourse:course_details", args=(course.id,)))


def extract_answers(request):
    """Collect every selected choice identifier from the submitted exam form."""
    return [int(value) for key, value in request.POST.items() if key.startswith("choice_")]


@login_required
def submit(request, course_id):
    """Create an exam submission and redirect to its evaluated result."""
    course = get_object_or_404(Course, pk=course_id)
    enrollment = get_object_or_404(Enrollment, user=request.user, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    selected_ids = extract_answers(request)
    submission.choices.set(Choice.objects.filter(id__in=selected_ids))
    return HttpResponseRedirect(
        reverse("onlinecourse:show_exam_result", args=(course.id, submission.id))
    )


@login_required
def show_exam_result(request, course_id, submission_id):
    """Evaluate an exam submission and display question-level results."""
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(
        Submission,
        pk=submission_id,
        enrollment__user=request.user,
        enrollment__course=course,
    )
    selected_ids = list(submission.choices.values_list("id", flat=True))
    questions = course.question_set.prefetch_related("choice_set")
    score = sum(question.grade for question in questions if question.is_get_score(selected_ids))
    possible_score = sum(question.grade for question in questions)
    percentage = round((score / possible_score) * 100) if possible_score else 0
    return render(
        request,
        "onlinecourse/exam_result_bootstrap.html",
        {
            "course": course,
            "submission": submission,
            "selected_ids": selected_ids,
            "score": score,
            "possible_score": possible_score,
            "grade": percentage,
        },
    )
