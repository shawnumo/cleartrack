# SPDX-License-Identifier: MIT
"""Small helpers that build test records. Shared by every app's tests."""

from decimal import Decimal

from academics.models import AcademicSession, Course, Department, Result, StudentProfile
from accounts.models import User
from clearance.models import ClearanceUnit

PASSWORD = "test-pass-123"

_counter = {"n": 0}


def _next() -> int:
    _counter["n"] += 1
    return _counter["n"]


def make_user(role=User.Role.STUDENT, username=None, **extra) -> User:
    n = _next()
    user = User.objects.create_user(
        username=username or f"user{n}",
        password=PASSWORD,
        role=role,
        first_name=f"First{n}",
        last_name=f"Last{n}",
        **extra,
    )
    return user


def make_department() -> Department:
    n = _next()
    return Department.objects.create(code=f"D{n}", name=f"Department {n}", school="School of Computing")


def make_session(name=None) -> AcademicSession:
    n = _next()
    return AcademicSession.objects.create(name=name or f"20{n:02d}/X")


def make_student(username=None, department=None, session=None) -> StudentProfile:
    n = _next()
    matric = username or f"23/{n:04d}"
    user = make_user(User.Role.STUDENT, username=matric)
    return StudentProfile.objects.create(
        user=user,
        matric_no=matric,
        department=department or make_department(),
        programme="B.Sc. Software Engineering",
        level=400,
        entry_session=session or make_session(),
    )


def make_course(units=3, department=None) -> Course:
    n = _next()
    return Course.objects.create(
        code=f"TST {n}", title=f"Test course {n}", credit_units=units, department=department or make_department()
    )


def add_result(student, score, units=3, session=None, semester="1") -> Result:
    return Result.objects.create(
        student=student,
        course=make_course(units=units, department=student.department),
        session=session or student.entry_session,
        semester=semester,
        score=Decimal(str(score)),
    )


def make_unit(name=None, order=10, final=False, officers=()) -> ClearanceUnit:
    n = _next()
    unit = ClearanceUnit.objects.create(code=f"unit-{n}", name=name or f"Unit {n}", order=order, is_final_signoff=final)
    for officer in officers:
        unit.officers.add(officer)
    return unit
