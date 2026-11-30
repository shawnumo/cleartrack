# SPDX-License-Identifier: MIT
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from core.tests import factories as f


class UsernameTests(TestCase):
    def test_matric_number_with_slash_is_a_valid_username(self):
        user = User(username="23/0043", role=User.Role.STUDENT)
        user.set_password(f.PASSWORD)
        user.full_clean()  # raises if the validator rejects "/"

    def test_student_logs_in_with_matric_number(self):
        f.make_student(username="23/0043")
        self.assertTrue(self.client.login(username="23/0043", password=f.PASSWORD))


class DashboardRoutingTests(TestCase):
    """Each role lands on its own home page after logging in."""

    def landing(self, user):
        self.client.login(username=user.username, password=f.PASSWORD)
        return self.client.get(reverse("core:dashboard"))

    def test_student_sees_dashboard(self):
        student = f.make_student()
        self.assertContains(self.landing(student.user), "Welcome")

    def test_officer_goes_to_queue(self):
        self.assertRedirects(self.landing(f.make_user(User.Role.OFFICER)), reverse("clearance:queue"))

    def test_registry_goes_to_overview(self):
        self.assertRedirects(self.landing(f.make_user(User.Role.REGISTRY)), reverse("clearance:overview"))

    def test_student_without_profile_gets_help_message(self):
        self.assertContains(self.landing(f.make_user(User.Role.STUDENT)), "not set up yet")

    def test_logout_needs_post(self):
        student = f.make_student()
        self.client.login(username=student.user.username, password=f.PASSWORD)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"))
