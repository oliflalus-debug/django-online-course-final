"""Django admin configuration for OnlineCourse models."""

from django.contrib import admin

from .models import Choice, Course, Instructor, Learner, Lesson, Question, Submission


class LessonInline(admin.StackedInline):
    """Edit lessons inside a course."""

    model = Lesson
    extra = 1


class QuestionInline(admin.StackedInline):
    """Edit exam questions inside a course."""

    model = Question
    extra = 1


class ChoiceInline(admin.StackedInline):
    """Edit choices inside a question."""

    model = Choice
    extra = 2


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Course administration with lesson and question inlines."""

    inlines = [LessonInline, QuestionInline]
    list_display = ("name", "pub_date", "total_enrollment")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Question administration with choice inlines."""

    inlines = [ChoiceInline]
    list_display = ("content", "course", "grade")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    """Lesson administration ordered by course and lesson order."""

    list_display = ("title", "course", "order")
    ordering = ("course", "order")


admin.site.register(Instructor)
admin.site.register(Learner)
admin.site.register(Choice)
admin.site.register(Submission)
