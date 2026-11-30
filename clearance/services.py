# SPDX-License-Identifier: MIT
"""Clearance business rules.

Views never change clearance records directly; they call these functions.
Keeping the rules in one module (maximum cohesion) means the web pages, the
admin and the tests all follow the same rules.

Concurrency (Week 5-6): `decide()` locks the item's row with
`select_for_update()` inside a transaction, so if two officers press
Approve/Reject on the same request at the same moment, the second one sees the
first decision and is refused instead of overwriting it.
"""

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from academics.models import StudentProfile
from accounts.models import User

from .models import Clearance, ClearanceEvent, ClearanceItem, ClearanceUnit


def start_clearance(student: StudentProfile, actor: User) -> Clearance:
    """Open a clearance for the student with one pending item per active unit.

    Safe to call twice: units already on the clearance are skipped, and units
    added later by the admin are attached.
    """
    with transaction.atomic():
        clearance, _ = Clearance.objects.get_or_create(student=student)
        existing = set(clearance.items.values_list("unit_id", flat=True))
        for unit in ClearanceUnit.objects.filter(is_active=True).exclude(id__in=existing):
            item = ClearanceItem.objects.create(clearance=clearance, unit=unit)
            ClearanceEvent.objects.create(item=item, actor=actor, action=ClearanceEvent.Action.SUBMITTED)
        _refresh_status(clearance)
    return clearance


def can_decide(user: User, item: ClearanceItem) -> bool:
    if user.is_system_admin:
        return True
    if user.is_registry and item.unit.is_final_signoff:
        return True
    return user.is_officer and item.unit.officers.filter(pk=user.pk).exists()


def decide(item_id: int, officer: User, approve: bool, remark: str = "") -> ClearanceItem:
    """Approve or reject one pending item.

    Raises PermissionDenied if the user does not work in the item's unit, and
    ValidationError if the item was already decided, a rejection has no
    reason, or a final sign-off is attempted too early.
    """
    remark = (remark or "").strip()
    with transaction.atomic():
        item = ClearanceItem.objects.select_for_update().select_related("unit", "clearance").get(pk=item_id)
        if not can_decide(officer, item):
            raise PermissionDenied("You are not an officer of this unit.")
        if item.status != ClearanceItem.Status.PENDING:
            raise ValidationError(f"This request was already {item.get_status_display().lower()}. Refresh the page.")
        if not approve and not remark:
            raise ValidationError("Give the student a reason when you reject.")
        if approve and item.unit.is_final_signoff:
            outstanding = item.clearance.items.exclude(pk=item.pk).exclude(status=ClearanceItem.Status.APPROVED)
            if outstanding.exists():
                names = ", ".join(outstanding.values_list("unit__name", flat=True))
                raise ValidationError(f"Final sign-off must wait for: {names}.")

        item.status = ClearanceItem.Status.APPROVED if approve else ClearanceItem.Status.REJECTED
        item.remark = remark
        item.decided_by = officer
        item.decided_at = timezone.now()
        item.save()
        ClearanceEvent.objects.create(
            item=item,
            actor=officer,
            action=ClearanceEvent.Action.APPROVED if approve else ClearanceEvent.Action.REJECTED,
            note=remark,
        )
        _refresh_status(item.clearance)
    return item


def resubmit(item_id: int, student_user: User, note: str = "") -> ClearanceItem:
    """Send a rejected item back to its unit after the student has fixed the issue."""
    with transaction.atomic():
        item = ClearanceItem.objects.select_for_update().select_related("clearance__student").get(pk=item_id)
        if item.clearance.student.user_id != student_user.pk:
            raise PermissionDenied("This is not your clearance.")
        if item.status != ClearanceItem.Status.REJECTED:
            raise ValidationError("Only a rejected request can be resubmitted.")
        item.status = ClearanceItem.Status.PENDING
        item.decided_by = None
        item.decided_at = None
        item.save()
        ClearanceEvent.objects.create(
            item=item, actor=student_user, action=ClearanceEvent.Action.RESUBMITTED, note=note.strip()
        )
    return item


def _refresh_status(clearance: Clearance) -> None:
    items = list(clearance.items.all())
    all_approved = bool(items) and all(i.status == ClearanceItem.Status.APPROVED for i in items)
    if all_approved and clearance.status != Clearance.Status.CLEARED:
        clearance.status = Clearance.Status.CLEARED
        clearance.completed_at = timezone.now()
        clearance.save(update_fields=["status", "completed_at"])
    elif not all_approved and clearance.status == Clearance.Status.CLEARED:
        clearance.status = Clearance.Status.IN_PROGRESS
        clearance.completed_at = None
        clearance.save(update_fields=["status", "completed_at"])
