# SPDX-License-Identifier: MIT
"""GPA, CGPA and class-of-degree calculations.

The functions at the top are pure (plain numbers in, numbers out) so they can
be unit-tested without a database. `build_transcript` gathers a student's
results from the database and uses them.

Formula (credit-weighted average):
    GPA = sum(credit_units x grade_points) / sum(credit_units)
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

TWO_PLACES = Decimal("0.01")

# Babcock University Academic Policies Manual 2023-2027, degree classification.
# (lowest CGPA for the class, name). Checked from the top down.
DEGREE_CLASSES: list[tuple[Decimal, str]] = [
    (Decimal("4.50"), "First Class Honours"),
    (Decimal("3.50"), "Second Class Honours (Upper Division)"),
    (Decimal("2.50"), "Second Class Honours (Lower Division)"),
    (Decimal("2.00"), "Third Class Honours"),
]
BELOW_CLASSIFICATION = "Below graduation requirement"


def round2(value: Decimal) -> Decimal:
    """Round half up to two decimal places (4.495 -> 4.50)."""
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def weighted_gpa(items: Iterable[tuple[int, Decimal]]) -> Decimal:
    """GPA from (credit_units, grade_points) pairs. Returns 0.00 when there are no units."""
    total_units = 0
    total_points = Decimal("0")
    for units, points in items:
        total_units += units
        total_points += Decimal(units) * Decimal(points)
    if total_units == 0:
        return Decimal("0.00")
    return round2(total_points / total_units)


def degree_class(cgpa: Decimal) -> str:
    cgpa = round2(Decimal(cgpa))
    for minimum, name in DEGREE_CLASSES:
        if cgpa >= minimum:
            return name
    return BELOW_CLASSIFICATION


# --- Transcript ----------------------------------------------------------------


@dataclass
class TranscriptLine:
    code: str
    title: str
    units: int
    score: Decimal
    grade: str
    points: Decimal

    @property
    def weighted_points(self) -> Decimal:
        return Decimal(self.units) * self.points


@dataclass
class TranscriptTerm:
    session: str
    semester: str
    lines: list[TranscriptLine] = field(default_factory=list)
    gpa: Decimal = Decimal("0.00")
    cgpa: Decimal = Decimal("0.00")
    cumulative_units: int = 0

    @property
    def total_units(self) -> int:
        return sum(line.units for line in self.lines)

    @property
    def total_points(self) -> Decimal:
        return sum((line.weighted_points for line in self.lines), Decimal("0"))


@dataclass
class Transcript:
    terms: list[TranscriptTerm]
    cgpa: Decimal
    total_units: int
    degree_class: str


def build_transcript(student) -> Transcript:
    """Collect a student's results into semesters with GPA and running CGPA.

    Every attempt counts towards CGPA, including failed attempts that were
    later retaken (open question for the Registry: see docs/requirements.md).
    """
    results = student.results.select_related("course", "session").order_by("session__name", "semester", "course__code")
    terms: list[TranscriptTerm] = []
    running: list[tuple[int, Decimal]] = []
    current: TranscriptTerm | None = None

    for result in results:
        key = (result.session.name, result.get_semester_display())
        if current is None or (current.session, current.semester) != key:
            current = TranscriptTerm(session=key[0], semester=key[1])
            terms.append(current)
        current.lines.append(
            TranscriptLine(
                code=result.course.code,
                title=result.course.title,
                units=result.course.credit_units,
                score=result.score,
                grade=result.grade,
                points=result.grade_points,
            )
        )

    for term in terms:
        pairs = [(line.units, line.points) for line in term.lines]
        term.gpa = weighted_gpa(pairs)
        running.extend(pairs)
        term.cgpa = weighted_gpa(running)
        term.cumulative_units = sum(units for units, _ in running)

    cgpa = weighted_gpa(running)
    return Transcript(
        terms=terms,
        cgpa=cgpa,
        total_units=sum(units for units, _ in running),
        degree_class=degree_class(cgpa) if running else "No results yet",
    )
