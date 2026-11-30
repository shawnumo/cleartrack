# Contributing to ClearTrack

Thank you for helping. This guide is for team members and outside contributors alike.

## 1. Find or open an issue

All work starts from a GitHub issue, so nobody does the same task twice.

- **Bug?** Use the *Bug report* form. It asks for the component, severity, steps to reproduce, and your browser and OS.
- **New idea?** Use the *Feature request* form and describe the user story ("As a … I want … so that …").
- Comment "I'll take this" on an issue before starting. The QA lead or Team Lead will assign it to you.

## 2. Set up your machine

Follow [docs/setup.md](docs/setup.md). In short: Python 3.10+, a virtual environment, `pip install -r requirements-dev.txt`, `python manage.py migrate`, `python manage.py seed_demo`.

## 3. Branch, code, commit

```bash
git checkout main && git pull            # update your working copy
git checkout -b feature/12-transcript-request   # issue number + short name
# ... make your change, with tests ...
ruff check . && ruff format . && python manage.py test
git add -A
git commit -m "Add transcript request form (#12)"
git push -u origin feature/12-transcript-request
```

Branch names: `feature/<issue>-<name>`, `fix/<issue>-<name>`, `docs/<name>`.

Commit messages: start with a verb in the present tense ("Add", "Fix", "Update"), keep the first line under 72 characters, and mention the issue number.

## 4. Open a pull request

- Fill in the pull request template. Link the issue with `Closes #12`.
- Ask your **review buddy** (see [MAINTAINERS.md](MAINTAINERS.md)) to review.
- A pull request merges when CI is green and one reviewer approves. The Team Lead merges it.
- Reply to every review comment, either with a change or an explanation.

## 5. Coding standards

Read [docs/coding-standards.md](docs/coding-standards.md). The essentials:

- Follow PEP 8; `ruff` checks this automatically.
- Business rules go in a `services` module, not in views or templates.
- Every new rule gets a test. Every bug fix starts with a test that fails before the fix.
- Start each new source file with `# SPDX-License-Identifier: MIT`.
- Never commit secrets, real student data or `db.sqlite3`.

## 6. Database changes

If you change a model, run `python manage.py makemigrations`, commit the migration file, and say so in the pull request. Do not edit a migration that is already on `main`; add a new one instead.

## Questions

Ask in GitHub Discussions (preferred, so answers are kept) or the team WhatsApp group.
