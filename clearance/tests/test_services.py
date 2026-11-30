# SPDX-License-Identifier: MIT
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase

from accounts.models import User
from clearance import services
from clearance.models import Clearance, ClearanceEvent, ClearanceItem
from core.tests import factories as f


class ClearanceWorkflowTests(TestCase):
    def setUp(self):
        self.librarian = f.make_user(User.Role.OFFICER)
        self.bursar = f.make_user(User.Role.OFFICER)
        self.registry = f.make_user(User.Role.REGISTRY)
        self.library = f.make_unit("Library", order=10, officers=[self.librarian])
        self.bursary = f.make_unit("Bursary", order=20, officers=[self.bursar])
        self.final = f.make_unit("Registry", order=90, final=True)
        self.student = f.make_student()

    def start(self):
        return services.start_clearance(self.student, actor=self.student.user)

    def item(self, clearance, unit):
        return clearance.items.get(unit=unit)

    def test_start_creates_one_pending_item_per_active_unit(self):
        clearance = self.start()
        self.assertEqual(clearance.items.count(), 3)
        self.assertTrue(all(i.status == ClearanceItem.Status.PENDING for i in clearance.items.all()))
        self.assertEqual(ClearanceEvent.objects.filter(action="submitted").count(), 3)

    def test_starting_twice_does_not_duplicate(self):
        self.start()
        self.start()
        self.assertEqual(ClearanceItem.objects.count(), 3)

    def test_inactive_units_are_skipped(self):
        old_unit = f.make_unit("Old unit")
        old_unit.is_active = False
        old_unit.save()
        self.assertEqual(self.start().items.count(), 3)

    def test_officer_approves_own_unit(self):
        clearance = self.start()
        item = services.decide(self.item(clearance, self.library).pk, self.librarian, approve=True)
        self.assertEqual(item.status, ClearanceItem.Status.APPROVED)
        self.assertEqual(item.decided_by, self.librarian)
        self.assertTrue(item.events.filter(action="approved", actor=self.librarian).exists())

    def test_officer_cannot_decide_another_units_item(self):
        clearance = self.start()
        with self.assertRaises(PermissionDenied):
            services.decide(self.item(clearance, self.bursary).pk, self.librarian, approve=True)

    def test_student_cannot_decide(self):
        clearance = self.start()
        with self.assertRaises(PermissionDenied):
            services.decide(self.item(clearance, self.library).pk, self.student.user, approve=True)

    def test_rejection_needs_a_reason(self):
        clearance = self.start()
        with self.assertRaises(ValidationError):
            services.decide(self.item(clearance, self.library).pk, self.librarian, approve=False, remark="  ")

    def test_item_cannot_be_decided_twice(self):
        """Guards the race where two officers act on the same request."""
        clearance = self.start()
        item_id = self.item(clearance, self.library).pk
        services.decide(item_id, self.librarian, approve=True)
        with self.assertRaises(ValidationError):
            services.decide(item_id, self.librarian, approve=False, remark="Changed my mind")

    def test_final_signoff_waits_for_every_other_unit(self):
        clearance = self.start()
        final_id = self.item(clearance, self.final).pk
        services.decide(self.item(clearance, self.library).pk, self.librarian, approve=True)
        with self.assertRaisesMessage(ValidationError, "Bursary"):
            services.decide(final_id, self.registry, approve=True)

    def test_full_clearance_marks_student_cleared(self):
        clearance = self.start()
        services.decide(self.item(clearance, self.library).pk, self.librarian, approve=True)
        services.decide(self.item(clearance, self.bursary).pk, self.bursar, approve=True)
        services.decide(self.item(clearance, self.final).pk, self.registry, approve=True)
        clearance.refresh_from_db()
        self.assertEqual(clearance.status, Clearance.Status.CLEARED)
        self.assertIsNotNone(clearance.completed_at)
        self.assertEqual(clearance.percent, 100)

    def test_registry_can_reject_final_signoff(self):
        clearance = self.start()
        item = services.decide(
            self.item(clearance, self.final).pk, self.registry, approve=False, remark="Name mismatch"
        )
        self.assertEqual(item.status, ClearanceItem.Status.REJECTED)

    def test_rejected_item_can_be_resubmitted_by_its_student_only(self):
        clearance = self.start()
        item_id = self.item(clearance, self.library).pk
        services.decide(item_id, self.librarian, approve=False, remark="Overdue book")

        other = f.make_student()
        with self.assertRaises(PermissionDenied):
            services.resubmit(item_id, other.user)

        item = services.resubmit(item_id, self.student.user, note="Returned the book")
        self.assertEqual(item.status, ClearanceItem.Status.PENDING)
        self.assertEqual(list(item.events.values_list("action", flat=True)), ["submitted", "rejected", "resubmitted"])

    def test_pending_item_cannot_be_resubmitted(self):
        clearance = self.start()
        with self.assertRaises(ValidationError):
            services.resubmit(self.item(clearance, self.library).pk, self.student.user)
