# Changelog

All notable changes are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - Milestone 1 (Weeks 1–2)

### Added
- Project foundation: MIT licence, README, contributing guide, code of conduct, governance, maintainers list, issue forms, pull request template, GitHub Actions CI.
- Custom user model with four roles: student, clearance officer, registry officer, administrator. Students log in with their matric number.
- Academic records: departments, sessions, courses, student profiles and results.
- Grading scale stored as data, loaded with the Babcock University 2023–2027 scale (A 80–100 = 5 ... F 0–39.99 = 0).
- GPA, CGPA and class-of-degree engine, and an unofficial transcript page.
- Clearance workflow: start clearance, per-unit approve or reject with reason, resubmit after rejection, final Registry sign-off only after every other unit, read-only audit trail.
- Officer review queue, Registry overview, student dashboard, help page.
- `seed_demo` command with fictional demo data.
- 45 automated tests, plus `scripts/race_check.py` to show that two simultaneous decisions on one request are handled safely.

### Fixed
- On SQLite, a second officer deciding the same request at the same moment got "database is locked"; transactions now start in IMMEDIATE mode so the second officer is refused with a clear message.
