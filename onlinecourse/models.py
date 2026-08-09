"""Database models for the Online Course assessment application."""

from django.conf import settings
from django.db import models
from django.utils.timezone import now


class Instructor(models.Model):
    """Instructor profile linked to a Django user."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_time = models.BooleanField(default=True)
    total_learners = models.IntegerField(default=0)

    def __str__(self):
        return self.user.username


class Learner(models.Model):
    """Learner profile linked to a Django user."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    occupation = models.CharField(max_length=40, default="student")
    social_link = models.URLField(blank=True)

    def __str__(self):
        return self.user.username


class Course(models.Model):
    """An online course containing lessons and exam questions."""

    name = models.CharField(max_length=100)
    description = models.TextField()
    pub_date = models.DateField(null=True, blank=True)
    instructors = models.ManyToManyField(Instructor, blank=True)
    users = models.ManyToManyField(settings.AUTH_USER_MODEL, through="Enrollment")
    total_enrollment = models.IntegerField(default=0)

    def __str__(self):
        return self.name


class Lesson(models.Model):
    """Ordered learning content belonging to a course."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)
    content = models.TextField()

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    """Relationship between an enrolled user and course."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    date_enrolled = models.DateField(default=now)
    mode = models.CharField(max_length=10, default="honor")

    def __str__(self):
        return f"{self.user.username} - {self.course.name}"


class Question(models.Model):
    """A graded exam question for a course."""

    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    content = models.CharField(max_length=500)
    grade = models.PositiveIntegerField(default=10)

    def __str__(self):
        return self.content

    def is_get_score(self, selected_ids):
        """Return true only when every and only correct choice is selected."""
        correct_ids = set(
            self.choice_set.filter(is_correct=True).values_list("id", flat=True)
        )
        selected_for_question = set(
            self.choice_set.filter(id__in=selected_ids).values_list("id", flat=True)
        )
        return correct_ids == selected_for_question


class Choice(models.Model):
    """A possible answer for a question."""

    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    content = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.content


class Submission(models.Model):
    """A learner's selected exam choices."""

    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE)
    choices = models.ManyToManyField(Choice)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Submission {self.pk}"
