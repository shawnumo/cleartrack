# ClearTrack

**Graduation clearance and transcripts, without the queues.**

ClearTrack is an open-source web application for universities. Final-year students start their clearance once and follow every unit (Department, Library, Bursary, Hall and the others) on one page instead of walking from office to office. Officers approve or reject requests for their own unit, and every decision is logged. Students can also view their transcript, with GPA per semester, CGPA and class of degree.

It is built by a SENG411 (Open Source Software Development) group at Babcock University and released under the [MIT licence](LICENSE).

> **Status:** v0.1.0, end of Milestone 1 (Weeks 1–2). See the [roadmap](docs/roadmap.md).

| Student clearance | Officer decision | Registry overview |
| --- | --- | --- |
| ![Student clearance page](docs/screenshots/student-clearance.png) | ![Officer approve or reject page](docs/screenshots/officer-decision.png) | ![Registry overview](docs/screenshots/registry-overview.png) |

## Features (v0.1.0)

| For | What works today |
| --- | --- |
| Students | Log in with matric number · start clearance with one click · see each unit's status and rejection reason · resubmit after fixing · view unofficial transcript with GPA, CGPA and class of degree |
| Clearance officers | Review queue for their own unit only · approve, or reject with a required reason · full history of every request |
| Registry | Overview of all students' progress · final sign-off, allowed only after every other unit approves · open any student's transcript |
| Administrators | Manage units, officers, courses, results and the grading scale in the admin panel |

The default grading scale and degree classes follow the Babcock University Academic Policies Manual 2023–2027 and can be changed in the admin panel.

## Quick start

You need **Python 3.10 or newer** and **Git**.

```bash
git clone https://github.com/<your-org>/cleartrack.git
cd cleartrack
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py seed_demo        # fictional demo data
python manage.py runserver
```

Open http://127.0.0.1:8000 and log in with any demo account. The password for all of them is `ClearTrack#2026`.

| Try as | Username |
| --- | --- |
| Student (mostly cleared, Bursary pending) | `22/0101` |
| Student (rejected by the Library) | `22/0102` |
| Student (has not started) | `22/0103` |
| Student (fully cleared) | `22/0104` |
| Library officer | `library` (also `bursary`, `hall`, `hod.seng`, ...) |
| Registry officer | `registry` |
| Administrator | `admin` (opens `/admin/`) |

No Python on your laptop? Use the [Google Colab notebook](notebooks/ClearTrack_on_Colab.ipynb). Full setup notes are in [docs/setup.md](docs/setup.md).

## Running the checks

```bash
ruff check .            # coding standard
ruff format --check .   # formatting
python manage.py test   # 45 automated tests
```

The same checks run on every pull request through GitHub Actions.

## Project layout

```
config/       settings and URL routing
accounts/     users and roles (student, officer, registry, admin)
academics/    departments, courses, results, grading scale, GPA engine, transcript
clearance/    clearance units, requests, decisions, audit trail
core/         dashboard, help page, demo data command
templates/    HTML pages            static/   CSS
docs/         requirements, architecture, data model, decisions, setup
```

Read [docs/architecture.md](docs/architecture.md) before changing code.

## Contributing

We welcome issues and pull requests. Start with [CONTRIBUTING.md](CONTRIBUTING.md), follow the [Code of Conduct](CODE_OF_CONDUCT.md), and see [GOVERNANCE.md](GOVERNANCE.md) for how decisions are made. Team members and their roles are listed in [MAINTAINERS.md](MAINTAINERS.md).

## Licence

MIT. See [LICENSE](LICENSE). Every source file starts with `SPDX-License-Identifier: MIT` so licence scanners such as FOSSology can read it.
