# SPDX-License-Identifier: MIT
"""Pure GPA arithmetic. No database needed, so these run fast."""

from decimal import Decimal as D

from django.test import SimpleTestCase

from academics.services.gpa import BELOW_CLASSIFICATION, degree_class, round2, weighted_gpa


class WeightedGpaTests(SimpleTestCase):
    def test_credit_weighted_average(self):
        # (3 x 5) + (2 x 3) + (1 x 0) = 21 points over 6 units = 3.50
        self.assertEqual(weighted_gpa([(3, D("5")), (2, D("3")), (1, D("0"))]), D("3.50"))

    def test_no_units_gives_zero(self):
        self.assertEqual(weighted_gpa([]), D("0.00"))

    def test_rounds_half_up_to_two_places(self):
        # 1 x 5 + 2 x 4 = 13 / 3 = 4.3333 -> 4.33
        self.assertEqual(weighted_gpa([(1, D("5")), (2, D("4"))]), D("4.33"))
        self.assertEqual(round2(D("4.495")), D("4.50"))
        self.assertEqual(round2(D("4.494")), D("4.49"))


class DegreeClassTests(SimpleTestCase):
    """Boundaries from the Babcock Academic Policies Manual 2023-2027."""

    def test_boundaries(self):
        cases = {
            "5.00": "First Class Honours",
            "4.50": "First Class Honours",
            "4.49": "Second Class Honours (Upper Division)",
            "3.50": "Second Class Honours (Upper Division)",
            "3.49": "Second Class Honours (Lower Division)",
            "2.50": "Second Class Honours (Lower Division)",
            "2.49": "Third Class Honours",
            "2.00": "Third Class Honours",
            "1.99": BELOW_CLASSIFICATION,
        }
        for cgpa, expected in cases.items():
            with self.subTest(cgpa=cgpa):
                self.assertEqual(degree_class(D(cgpa)), expected)

    def test_rounding_happens_before_classification(self):
        self.assertEqual(degree_class(D("4.495")), "First Class Honours")
