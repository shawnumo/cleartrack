# SPDX-License-Identifier: MIT
"""User accounts and roles.

ClearTrack has four roles. A user has exactly one role; what each role may do
is enforced in `accounts.permissions` and in each app's service layer.
"""

from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

# Django's default username validator does not allow "/", but Babcock matric
# numbers look like "23/0043". Students log in with their matric number.
username_validator = RegexValidator(
    regex=r"^[\w.@+/-]+\Z",
    message="Use letters, digits and @ . + - _ / only.",
)


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        OFFICER = "officer", "Clearance officer"
        REGISTRY = "registry", "Registry officer"
        ADMIN = "admin", "System administrator"

    username = models.CharField(
        "username",
        max_length=150,
        unique=True,
        help_text="Students: your matric number, e.g. 23/0043.",
        validators=[username_validator],
        error_messages={"unique": "A user with that username already exists."},
    )
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.STUDENT)

    class Meta:
        ordering = ["username"]

    def __str__(self) -> str:
        full_name = self.get_full_name()
        return f"{full_name} ({self.username})" if full_name else self.username

    @property
    def is_student(self) -> bool:
        return self.role == self.Role.STUDENT

    @property
    def is_officer(self) -> bool:
        return self.role == self.Role.OFFICER

    @property
    def is_registry(self) -> bool:
        return self.role == self.Role.REGISTRY

    @property
    def is_system_admin(self) -> bool:
        return self.role == self.Role.ADMIN or self.is_superuser
