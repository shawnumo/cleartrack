# 0001: Build a web app with Django

- **Status:** Accepted (Milestone 1)
- **Decided by:** Team, at the kick-off stand-up

## Context

The lecturer asked each group to choose web or mobile development and to use Python. Clearance officers work at office desktops; students mostly use phones. Several members' laptops are low on memory, so heavy tools (Anaconda, Android Studio emulators) are a problem.

## Decision

A responsive **web application** in **Python** with **Django 5.2 LTS**, SQLite for development and PostgreSQL for deployment.

## Why

- One codebase serves desktop officers and phone-using students; no app-store publishing.
- Django includes login, sessions, an admin panel, the database layer, migrations and a test runner, so we write business rules instead of plumbing.
- Django is a large, well-governed open-source project (Django Software Foundation), which fits the course.
- LTS release means security fixes until April 2028.

## Alternatives considered

- **Flask:** lighter, but we would have to add login, admin and migrations ourselves.
- **Mobile app (Kivy or Flutter):** officers would still need a desktop interface, doubling the work.
