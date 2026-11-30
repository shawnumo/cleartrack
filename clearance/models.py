# SPDX-License-Identifier: MIT
"""Graduation clearance.

A student has one Clearance. It holds one ClearanceItem per active
ClearanceUnit (Department, Library, Bursary, ...). Officers of a unit approve
or reject that unit's item. Every action is written to ClearanceEvent, which
is the audit trail.
"""

from django.conf import settings
from django.db import models

from academics.models import StudentProfile


class ClearanceUnit(models.Model):
    code = models.SlugField(max_length=30, unique=True)
    name = models.CharField(max_length=120)
    description = models.CharField(
        max_length=255, blank=True, help_text="What the student must have settled with this unit."
    )
    order = models.PositiveSmallIntegerField(default=10, help_text="Display order (lowest first).")
    is_active = models.BooleanField(default=True)
    is_final_signoff = models.BooleanField(
        default=False,
        help_text="The final unit (e.g. Registry). It can approve only after every other unit has.",
    )
    officers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="clearance_units",
        limit_choices_to={"role": "officer"},
    )

    class Meta:
        ordering = ["order", "name"]

    def __str__(self) -> str:
        return self.name


class Clearance(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In progress"
        CLEARED = "cleared", "Cleared"

    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE, related_name="clearance")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.IN_PROGRESS)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self) -> str:
        return f"Clearance for {self.student}"

    @property
    def progress(self) -> tuple[int, int]:
        """(approved items, total items)."""
        items = list(self.items.all())
        return sum(1 for i in items if i.status == ClearanceItem.Status.APPROVED), len(items)

    @property
    def percent(self) -> int:
        done, total = self.progress
        return round(100 * done / total) if total else 0


class ClearanceItem(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    clearance = models.ForeignKey(Clearance, on_delete=models.CASCADE, related_name="items")
    unit = models.ForeignKey(ClearanceUnit, on_delete=models.PROTECT, related_name="items")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    remark = models.TextField(blank=True, help_text="Reason for rejection, or a note on approval.")
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["unit__order", "unit__name"]
        constraints = [models.UniqueConstraint(fields=["clearance", "unit"], name="one_item_per_unit")]
        indexes = [models.Index(fields=["unit", "status"])]

    def __str__(self) -> str:
        return f"{self.clearance.student.matric_no} / {self.unit.name}: {self.get_status_display()}"


class ClearanceEvent(models.Model):
    """Audit trail: who did what to which item, and when. Never edited or deleted."""

    class Action(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        RESUBMITTED = "resubmitted", "Resubmitted"

    item = models.ForeignKey(ClearanceItem, on_delete=models.CASCADE, related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    action = models.CharField(max_length=12, choices=Action.choices)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self) -> str:
        return f"{self.created_at:%Y-%m-%d %H:%M} {self.get_action_display()} by {self.actor}"
