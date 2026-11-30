# SPDX-License-Identifier: MIT
"""Academic records: departments, courses, students, results and the grade scale."""

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Department(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=120)
    school = models.CharField(max_length=120, help_text="School/faculty, e.g. Computing")

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class AcademicSession(models.Model):
    name = models.CharField(max_length=9, unique=True, help_text="e.g. 2025/2026")
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Semester(models.TextChoices):
    FIRST = "1", "First semester"
    SECOND = "2", "Second semester"
    SUMMER = "3", "Summer"


class Course(models.Model):
    code = models.CharField(max_length=12, unique=True, help_text="e.g. SENG 411")
    title = models.CharField(max_length=200)
    credit_units = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)])
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="courses")
    level = models.PositiveSmallIntegerField(default=100)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} {self.title}"


class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile")
    matric_no = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="students")
    programme = models.CharField(max_length=120, help_text="e.g. B.Sc. Software Engineering")
    level = models.PositiveSmallIntegerField(default=400)
    entry_session = models.ForeignKey(AcademicSession, on_delete=models.PROTECT, related_name="entrants")

    class Meta:
        ordering = ["matric_no"]

    def __str__(self) -> str:
        return f"{self.user.get_full_name() or self.user.username} ({self.matric_no})"

    @property
    def full_name(self) -> str:
        return self.user.get_full_name() or self.user.username


class GradeBand(models.Model):
    """One row of the grading scale, e.g. A = 80-100 = 5 points.

    The scale is data, not code, so the Registry can change it in the admin
    without a developer. The default rows come from the Babcock University
    Academic Policies Manual 2023-2027 (see migration 0002).
    """

    letter = models.CharField(max_length=2, unique=True)
    min_score = models.DecimalField(max_digits=5, decimal_places=2)
    max_score = models.DecimalField(max_digits=5, decimal_places=2)
    points = models.DecimalField(max_digits=3, decimal_places=2)
    remark = models.CharField(max_length=40)

    class Meta:
        ordering = ["-min_score"]

    def __str__(self) -> str:
        return f"{self.letter} ({self.min_score}-{self.max_score}) = {self.points}"

    def clean(self):
        if self.min_score > self.max_score:
            raise ValidationError("Minimum score cannot be above maximum score.")
        overlapping = GradeBand.objects.exclude(pk=self.pk).filter(
            min_score__lte=self.max_score, max_score__gte=self.min_score
        )
        if overlapping.exists():
            raise ValidationError(f"Overlaps with grade {overlapping.first().letter}.")


class Result(models.Model):
    """A student's score in one course in one semester.

    The letter grade and points are copied in when the result is saved, so a
    later change to the grading scale does not silently rewrite old transcripts.
    """

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="results")
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="results")
    session = models.ForeignKey(AcademicSession, on_delete=models.PROTECT, related_name="results")
    semester = models.CharField(max_length=1, choices=Semester.choices)
    score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("100"))],
    )
    grade = models.CharField(max_length=2, editable=False)
    grade_points = models.DecimalField(max_digits=3, decimal_places=2, editable=False)

    class Meta:
        ordering = ["session__name", "semester", "course__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "course", "session", "semester"], name="one_result_per_course_sitting"
            )
        ]

    def __str__(self) -> str:
        return f"{self.student.matric_no} {self.course.code} {self.score} ({self.grade})"

    def save(self, *args, **kwargs):
        from .services.grading import grade_for_score  # local import avoids a cycle

        band = grade_for_score(self.score)
        self.grade, self.grade_points = band.letter, band.points
        super().save(*args, **kwargs)
