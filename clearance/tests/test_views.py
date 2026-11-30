# SPDX-License-Identifier: MIT
"""Page-level tests: who can see and do what (user-level security)."""

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from clearance import services
from clearance.models import ClearanceItem
from core.tests import factories as f


class ClearancePageTests(TestCase):
    def setUp(self):
        self.librarian = f.make_user(User.Role.OFFICER)
        self.bursar = f.make_user(User.Role.OFFICER)
        self.library = f.make_unit("Library", officers=[self.librarian])
        self.bursary = f.make_unit("Bursary", officers=[self.bursar])
        self.student = f.make_student()

    def login(self, user):
        self.client.login(username=user.username, password=f.PASSWORD)

    def test_student_starts_clearance_from_the_page(self):
        self.login(self.student.user)
        response = self.client.post(reverse("clearance:start"), follow=True)
        self.assertContains(response, "Library")
        self.assertContains(response, "Bursary")
        self.assertEqual(ClearanceItem.objects.count(), 2)

    def test_start_requires_post(self):
        self.login(self.student.user)
        self.assertEqual(self.client.get(reverse("clearance:start")).status_code, 405)

    def test_officer_queue_shows_only_own_unit(self):
        services.start_clearance(self.student, actor=self.student.user)
        self.login(self.librarian)
        response = self.client.get(reverse("clearance:queue"))
        self.assertContains(response, self.student.matric_no)
        self.assertContains(response, "Library")
        self.assertNotContains(response, "Bursary</td>")

    def test_officer_decides_through_the_page(self):
        clearance = services.start_clearance(self.student, actor=self.student.user)
        item = clearance.items.get(unit=self.library)
        self.login(self.librarian)
        response = self.client.post(
            reverse("clearance:decide", args=[item.pk]), {"action": "reject", "remark": "Overdue book"}
        )
        self.assertRedirects(response, reverse("clearance:queue"))
        item.refresh_from_db()
        self.assertEqual((item.status, item.remark), ("rejected", "Overdue book"))

    def test_officer_cannot_open_or_decide_other_units_item(self):
        """Changing the id in the URL must not reach another unit's request (IDOR)."""
        clearance = services.start_clearance(self.student, actor=self.student.user)
        bursary_item = clearance.items.get(unit=self.bursary)
        self.login(self.librarian)
        self.assertEqual(self.client.get(reverse("clearance:item", args=[bursary_item.pk])).status_code, 404)
        response = self.client.post(reverse("clearance:decide", args=[bursary_item.pk]), {"action": "approve"})
        self.assertEqual(response.status_code, 404)
        bursary_item.refresh_from_db()
        self.assertEqual(bursary_item.status, "pending")

    def test_student_cannot_open_officer_pages(self):
        self.login(self.student.user)
        self.assertEqual(self.client.get(reverse("clearance:queue")).status_code, 403)
        self.assertEqual(self.client.get(reverse("clearance:overview")).status_code, 403)

    def test_officer_cannot_open_registry_overview(self):
        self.login(self.librarian)
        self.assertEqual(self.client.get(reverse("clearance:overview")).status_code, 403)

    def test_registry_overview_lists_students(self):
        services.start_clearance(self.student, actor=self.student.user)
        registry = f.make_user(User.Role.REGISTRY)
        self.login(registry)
        response = self.client.get(reverse("clearance:overview"))
        self.assertContains(response, self.student.matric_no)
        self.assertContains(response, "0 / 2")

    def test_registry_queue_shows_whether_final_signoff_is_ready(self):
        f.make_unit("Registry", order=90, final=True)
        clearance = services.start_clearance(self.student, actor=self.student.user)
        registry = f.make_user(User.Role.REGISTRY)
        self.login(registry)
        self.assertContains(self.client.get(reverse("clearance:queue")), "Waiting for 2 units")
        services.decide(clearance.items.get(unit=self.library).pk, self.librarian, approve=True)
        services.decide(clearance.items.get(unit=self.bursary).pk, self.bursar, approve=True)
        self.assertContains(self.client.get(reverse("clearance:queue")), "Ready for sign-off")

    def test_student_cannot_resubmit_someone_elses_item(self):
        clearance = services.start_clearance(self.student, actor=self.student.user)
        item = clearance.items.get(unit=self.library)
        services.decide(item.pk, self.librarian, approve=False, remark="Fine unpaid")
        intruder = f.make_student()
        self.login(intruder.user)
        self.assertEqual(self.client.post(reverse("clearance:resubmit", args=[item.pk])).status_code, 404)
