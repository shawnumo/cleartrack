# SPDX-License-Identifier: MIT
from decimal import Decimal as D

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from academics.models import GradeBand
from academics.services.gpa import build_transcript
from academics.services.grading import grade_for_score
from accounts.models import User
from core.tests import factories as f


class GradeScaleTests(TestCase):
    """The Babcock scale is loaded by migration 0003."""

    def test_boundary_scores(self):
        cases = {
            "100": "A",
            "80": "A",
            "79.99": "B",
            "60": "B",
            "59.99": "C",
            "50": "C",
            "49.99": "D",
            "45": "D",
            "44.99": "E",
            "40": "E",
            "39.99": "F",
            "0": "F",
        }
        for score, letter in cases.items():
            with self.subTest(score=score):
                self.assertEqual(grade_for_score(D(score)).letter, letter)

    def test_points(self):
        self.assertEqual(
            list(GradeBand.objects.values_list("letter", "points")),
            [
                ("A", D("5.00")),
                ("B", D("4.00")),
                ("C", D("3.00")),
                ("D", D("2.00")),
                ("E", D("1.00")),
                ("F", D("0.00")),
            ],
        )

    def test_overlapping_band_is_rejected(self):
        band = GradeBand(letter="X", min_score=D("75"), max_score=D("85"), points=D("4.5"), remark="x")
        with self.assertRaises(ValidationError):
            band.clean()


class ResultAndTranscriptTests(TestCase):
    def test_result_stores_grade_when_saved(self):
        student = f.make_student()
        result = f.add_result(student, "72.5")
        self.assertEqual((result.grade, result.grade_points), ("B", D("4.00")))

    def test_transcript_gpa_and_cgpa(self):
        student = f.make_student()
        second = f.make_session("9999/9999")  # sorts after the entry session
        # Semester 1: 3 units A (15) + 2 units C (6) = 21 / 5 = 4.20
        f.add_result(student, 85, units=3, semester="1")
        f.add_result(student, 55, units=2, semester="1")
        # Semester 2 (later session): 3 units F (0) + 3 units B (12) = 12 / 6 = 2.00
        f.add_result(student, 30, units=3, session=second, semester="1")
        f.add_result(student, 65, units=3, session=second, semester="1")

        transcript = build_transcript(student)
        self.assertEqual([t.gpa for t in transcript.terms], [D("4.20"), D("2.00")])
        # CGPA = (21 + 12) / 11 = 3.00
        self.assertEqual(transcript.terms[-1].cgpa, D("3.00"))
        self.assertEqual(transcript.cgpa, D("3.00"))
        self.assertEqual(transcript.total_units, 11)
        self.assertEqual(transcript.degree_class, "Second Class Honours (Lower Division)")

    def test_empty_transcript(self):
        transcript = build_transcript(f.make_student())
        self.assertEqual((transcript.cgpa, transcript.degree_class), (D("0.00"), "No results yet"))


class TranscriptAccessTests(TestCase):
    def setUp(self):
        self.student = f.make_student()
        f.add_result(self.student, 90)
        self.other = f.make_student()

    def test_student_sees_own_transcript(self):
        self.client.login(username=self.student.user.username, password=f.PASSWORD)
        response = self.client.get(reverse("academics:my_transcript"))
        self.assertContains(response, self.student.matric_no)
        self.assertContains(response, "5.00")

    def test_student_cannot_open_registry_transcript_url(self):
        self.client.login(username=self.student.user.username, password=f.PASSWORD)
        response = self.client.get(reverse("academics:student_transcript", args=[self.other.pk]))
        self.assertEqual(response.status_code, 403)

    def test_registry_can_open_any_transcript(self):
        registry = f.make_user(User.Role.REGISTRY)
        self.client.login(username=registry.username, password=f.PASSWORD)
        response = self.client.get(reverse("academics:student_transcript", args=[self.student.pk]))
        self.assertContains(response, self.student.matric_no)

    def test_anonymous_is_sent_to_login(self):
        response = self.client.get(reverse("academics:my_transcript"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)
