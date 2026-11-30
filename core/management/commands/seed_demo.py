# SPDX-License-Identifier: MIT
"""Load demo data so anyone can try ClearTrack in one minute.

    python manage.py seed_demo

Safe to run more than once. All demo people are fictional. Every demo account
uses the same password (printed at the end), so this command refuses to run
when DEBUG is off.
"""

import random
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from academics.models import AcademicSession, Course, Department, Result, Semester, StudentProfile
from accounts.models import User
from clearance import services
from clearance.models import ClearanceUnit

DEMO_PASSWORD = "ClearTrack#2026"

SESSIONS = ["2022/2023", "2023/2024", "2024/2025", "2025/2026"]

# (code, title, units, level, semester)
COURSES = [
    ("COSC 101", "Introduction to Computer Science", 3, 100, "1"),
    ("MATH 101", "General Mathematics I", 3, 100, "1"),
    ("PHYS 101", "General Physics I", 3, 100, "1"),
    ("GEDS 105", "Use of English I", 2, 100, "1"),
    ("COSC 102", "Introduction to Programming", 3, 100, "2"),
    ("MATH 102", "General Mathematics II", 3, 100, "2"),
    ("PHYS 102", "General Physics II", 3, 100, "2"),
    ("GEDS 106", "Use of English II", 2, 100, "2"),
    ("SENG 201", "Software Engineering Principles", 3, 200, "1"),
    ("COSC 203", "Data Structures", 3, 200, "1"),
    ("MATH 201", "Discrete Mathematics", 3, 200, "1"),
    ("GEDS 201", "Entrepreneurship I", 2, 200, "1"),
    ("SENG 202", "Object-Oriented Programming", 3, 200, "2"),
    ("COSC 204", "Computer Architecture", 3, 200, "2"),
    ("STAT 202", "Probability and Statistics", 3, 200, "2"),
    ("SENG 204", "Requirements Engineering", 2, 200, "2"),
    ("SENG 301", "Software Design and Architecture", 3, 300, "1"),
    ("COSC 305", "Database Systems", 3, 300, "1"),
    ("SENG 303", "Web Application Development", 3, 300, "1"),
    ("COSC 307", "Operating Systems", 3, 300, "1"),
    ("SENG 302", "Software Testing", 3, 300, "2"),
    ("SENG 304", "Human-Computer Interaction", 3, 300, "2"),
    ("COSC 306", "Computer Networks", 3, 300, "2"),
    ("SENG 399", "Industrial Training (SIWES)", 6, 300, "2"),
    ("SENG 411", "Open Source Software Development", 3, 400, "1"),
    ("SENG 401", "Software Project Management", 3, 400, "1"),
    ("SENG 403", "Software Quality Assurance", 3, 400, "1"),
    ("SENG 405", "Cloud Computing", 3, 400, "1"),
]

# (code, name, order, is_final, officer username, description)
UNITS = [
    ("department", "Department (HOD)", 10, False, "hod.seng", "No outstanding courses or project work."),
    ("school", "School Office", 20, False, "school.office", "School records and dues settled."),
    ("library", "Library", 30, False, "library", "All borrowed books returned; no fines."),
    ("bursary", "Bursary (Student Accounts)", 40, False, "bursary", "All fees and charges paid."),
    ("hall", "Hall of Residence", 50, False, "hall", "Room inspected and keys returned."),
    ("student-affairs", "Student Affairs", 60, False, "student.affairs", "No pending disciplinary matters."),
    ("health", "Health Centre", 70, False, "health", "Medical records closed."),
    ("alumni", "Alumni Relations", 80, False, "alumni", "Alumni registration completed."),
    ("registry", "Registry (Final sign-off)", 90, True, None, "Final check after every other unit."),
]

# (matric, first, last, ability mean, what to do with their clearance)
STUDENTS = [
    ("22/0101", "Adaeze", "Nwosu", 82, "almost"),
    ("22/0102", "Tunde", "Bakare", 63, "rejected"),
    ("22/0103", "Esther", "Okon", 55, "not_started"),
    ("22/0104", "Ibrahim", "Yusuf", 71, "cleared"),
]


class Command(BaseCommand):
    help = "Load fictional demo data (departments, courses, results, units, users, clearances)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--allow-production", action="store_true", help="Run even when DEBUG is False (not advised)."
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG and not options["allow_production"]:
            raise CommandError("Demo accounts share one password. Refusing to run with DEBUG off.")

        sessions = self._sessions()
        seng, _ = Department.objects.get_or_create(
            code="SENG", defaults={"name": "Software Engineering", "school": "School of Computing"}
        )
        courses = self._courses(seng)
        units = self._units()
        registry = self._user("registry", "Grace", "Adebayo", User.Role.REGISTRY)
        admin = self._user("admin", "Site", "Admin", User.Role.ADMIN)
        admin.is_staff = admin.is_superuser = True
        admin.save()

        for matric, first, last, ability, plan in STUDENTS:
            user = self._user(matric, first, last, User.Role.STUDENT)
            student, _ = StudentProfile.objects.get_or_create(
                matric_no=matric,
                defaults={
                    "user": user,
                    "department": seng,
                    "programme": "B.Sc. Software Engineering",
                    "level": 400,
                    "entry_session": sessions[0],
                },
            )
            self._results(student, courses, sessions, ability)
            self._clearance(student, plan, units, registry)

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write(f"Password for every demo account: {DEMO_PASSWORD}")
        self.stdout.write("Students: 22/0101, 22/0102, 22/0103, 22/0104")
        officers = ", ".join(u[4] for u in UNITS if u[4])
        self.stdout.write(f"Officers: {officers}")
        self.stdout.write("Registry: registry    Admin: admin")

    # --- helpers -----------------------------------------------------------------

    def _sessions(self):
        sessions = []
        for name in SESSIONS:
            session, _ = AcademicSession.objects.get_or_create(name=name)
            sessions.append(session)
        AcademicSession.objects.update(is_current=False)
        AcademicSession.objects.filter(name=SESSIONS[-1]).update(is_current=True)
        return sessions

    def _courses(self, department):
        courses = []
        for code, title, units, level, semester in COURSES:
            course, _ = Course.objects.get_or_create(
                code=code,
                defaults={"title": title, "credit_units": units, "level": level, "department": department},
            )
            courses.append((course, level, semester))
        return courses

    def _units(self):
        units = {}
        for code, name, order, is_final, officer_name, description in UNITS:
            unit, _ = ClearanceUnit.objects.get_or_create(
                code=code,
                defaults={"name": name, "order": order, "is_final_signoff": is_final, "description": description},
            )
            if officer_name:
                officer = self._user(officer_name, name.split(" (")[0], "Officer", User.Role.OFFICER)
                unit.officers.add(officer)
            units[code] = unit
        return units

    def _user(self, username, first, last, role):
        user, created = User.objects.get_or_create(
            username=username, defaults={"first_name": first, "last_name": last, "role": role}
        )
        if created:
            user.set_password(DEMO_PASSWORD)
            user.save()
        return user

    def _results(self, student, courses, sessions, ability):
        rng = random.Random(student.matric_no)  # same scores every run
        for course, level, semester in courses:
            session = sessions[level // 100 - 1]
            score = max(30, min(98, rng.gauss(ability, 9)))
            Result.objects.update_or_create(
                student=student,
                course=course,
                session=session,
                semester=Semester(semester),
                defaults={"score": Decimal(str(round(score, 2)))},
            )

    def _clearance(self, student, plan, units, registry):
        if plan == "not_started" or hasattr(student, "clearance"):
            return
        clearance = services.start_clearance(student, actor=student.user)
        for item in clearance.items.select_related("unit"):
            unit = item.unit
            officer = unit.officers.first()
            if unit.is_final_signoff:
                continue
            if plan == "almost" and unit.code == "bursary":
                continue  # still pending
            if plan == "rejected" and unit.code == "library":
                services.decide(
                    item.pk,
                    officer,
                    approve=False,
                    remark="Overdue book: 'Software Testing' (due 14 Oct). Return it and pay the N2,000 fine.",
                )
                continue
            if plan == "rejected" and unit.code in {"hall", "health", "alumni"}:
                continue  # still pending
            services.decide(item.pk, officer, approve=True, remark="")
        if plan == "cleared":
            final = clearance.items.get(unit__is_final_signoff=True)
            services.decide(final.pk, registry, approve=True, remark="All units cleared.")
