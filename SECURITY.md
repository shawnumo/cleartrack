# Security policy

ClearTrack handles student records, so we take security reports seriously.

## Reporting a vulnerability

Do **not** open a public issue. Message the Team Lead privately (see [MAINTAINERS.md](MAINTAINERS.md)) with the steps to reproduce. We aim to reply within three days.

## What the code already does

- **Role checks on every page.** `accounts.permissions.role_required` stops users opening pages for other roles (403).
- **Object checks.** A student only ever sees their own clearance and transcript. An officer can only open or decide requests for their own unit. Guessing another record's id in the URL returns 404.
- **No double decisions.** A decision locks the request (a row lock on PostgreSQL, SQLite's write lock in development), so two officers cannot both decide the same request. `scripts/race_check.py` demonstrates it.
- **Audit trail.** Every submission and decision is stored in `ClearanceEvent`, which cannot be edited or deleted, even from the admin.
- **Django protections** against CSRF, SQL injection (the ORM uses parameters), cross-site scripting (templates escape output) and clickjacking.
- **Secrets from the environment.** `DJANGO_SECRET_KEY` must be set in production; secure cookies switch on when `DJANGO_DEBUG=False`.

## Before going live

- Set `DJANGO_DEBUG=False`, a long random `DJANGO_SECRET_KEY`, and `DJANGO_ALLOWED_HOSTS`.
- Never run `seed_demo` on a live server; it refuses to when `DEBUG` is off.
- Serve over HTTPS only. Once the host is chosen (M4), set `SECURE_SSL_REDIRECT` and `SECURE_HSTS_SECONDS` as `python manage.py check --deploy` recommends.
