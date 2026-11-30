# 0004: Custom user model with one role per user

- **Status:** Accepted (Milestone 1)

## Decision

A custom `accounts.User` (set up before the first migration, as Django recommends) with a `role` field: student, officer, registry, admin. The username allows `/` so students log in with matric numbers such as `23/0043`.

## Why

- Changing the user model after the first migration is painful in Django, so it was done on day one.
- A single role field is simpler to check and explain than Django groups for four fixed roles.
- Officers are linked to their unit from the unit side (`ClearanceUnit.officers`), so `accounts` does not depend on `clearance` (minimum coupling).
