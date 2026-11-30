# SPDX-License-Identifier: MIT
"""Turn a score into a letter grade using the GradeBand table."""

from decimal import Decimal

from academics.models import GradeBand


class GradeScaleError(Exception):
    """Raised when the grading scale has no band for a score (a setup mistake)."""


def grade_for_score(score) -> GradeBand:
    score = Decimal(str(score))
    if score < 0 or score > 100:
        raise GradeScaleError(f"Score {score} is outside 0-100.")
    band = GradeBand.objects.filter(min_score__lte=score, max_score__gte=score).order_by("-min_score").first()
    if band is None:
        # Gaps such as 79.995 between 79.99 and 80 fall to the band below.
        band = GradeBand.objects.filter(min_score__lte=score).order_by("-min_score").first()
    if band is None:
        raise GradeScaleError(f"No grade band covers a score of {score}. Check the grading scale.")
    return band
