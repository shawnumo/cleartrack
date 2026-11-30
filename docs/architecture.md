# Architecture

ClearTrack is a **client-server**, **multi-tier** web application organised with the **Model-View-Controller** pattern (Week 5–6 lecture). Django calls its version Model-Template-View: Django *views* play the controller role and *templates* are the view.

## Layers

```mermaid
flowchart TB
    B["Browser (student, officer, registry)"] -->|HTTP request| U["URL routing<br/>config/urls.py, */urls.py"]
    U --> V["Views (controllers)<br/>check role, read form, pick template"]
    V --> S["Services (business rules)<br/>clearance/services.py, academics/services/"]
    S --> M["Models (domain + database classes)<br/>*/models.py"]
    M --> D[("Database<br/>SQLite / PostgreSQL")]
    V --> T["Templates (user interface)<br/>templates/"]
    T -->|HTML page| B
```

Each layer only talks to the layer next to it (the **layering principle**). Views never write clearance records directly: they call a service, so the web pages, admin panel and tests all obey the same rules.

## Modules

| App | Concept it owns (maximum cohesion) | Depends on |
| --- | --- | --- |
| `accounts` | Users and roles, the `role_required` check | nothing |
| `academics` | Departments, courses, students, results, grading scale, GPA engine, transcript | `accounts` |
| `clearance` | Units, clearance requests, decisions, audit trail | `accounts`, `academics` |
| `core` | Dashboard routing, help page, demo data | all of the above |

Dependencies point one way only (minimum coupling): `accounts` knows nothing about clearance. For example, the link between an officer and their unit lives on `ClearanceUnit.officers`, not on the user.

## Security design

- **Authentication**: Django sessions; each logged-in user has a session id until they log out.
- **Role check**: `@role_required(...)` on every view (403 otherwise).
- **Object check**: querysets are filtered to what the user may see before looking up an id, so guessing another id returns 404 (prevents IDOR).
- **Input validation**: Django forms and model validators; the ORM uses parameterised SQL; templates escape output.
- **CSRF**: every form has a CSRF token; logout is a POST.

## Concurrency

When an officer approves or rejects, `clearance.services.decide` opens a transaction, reads the request, checks it is still pending, and writes the decision. If two officers act on the same request at once, the second must wait for the first and then be refused ("This request was already approved. Refresh the page."), never overwrite it.

- **PostgreSQL** (deployment): `select_for_update()` locks just that request's row until the transaction ends.
- **SQLite** (development): SQLite ignores `select_for_update()`, so `config/settings.py` sets `"transaction_mode": "IMMEDIATE"`. Each transaction takes SQLite's write lock as it starts, so the second decision waits and then sees the first. Without this setting the second officer got a "database is locked" error instead of a clear message.

Run `python scripts/race_check.py` on demo data to see it: two threads decide the same Bursary request at the same moment, one is accepted, the other is refused, and only one decision is recorded.

Deadlock is avoided because each decision locks one request only, always in the same way, and holds the lock for milliseconds.

## Where to add things

| You want to... | Put it in |
| --- | --- |
| Add a rule about clearance | `clearance/services.py` + a test in `clearance/tests/test_services.py` |
| Change GPA maths | `academics/services/gpa.py` + `academics/tests/test_gpa.py` |
| Add a page | a view in the app's `views.py`, a URL in its `urls.py`, a template in `templates/<app>/` |
| Change the grading scale | Admin panel → Grade bands (no code) |
