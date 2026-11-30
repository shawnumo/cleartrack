# Coding standards

These are the Python versions of the standards in the Week 2 lecture. `ruff` checks most of them automatically (`ruff check .` and `ruff format .`).

## Naming

| Thing | Style | Example |
| --- | --- | --- |
| Class | `CapWords` | `ClearanceItem`, `GradeBand` |
| Function, variable | `lower_case_with_underscores` | `weighted_gpa`, `total_units` |
| Constant | `UPPER_CASE` | `DEGREE_CLASSES`, `DEMO_PASSWORD` |
| Module, app | short lower case | `clearance`, `services.py` |
| Template | `templates/<app>/<page>.html` | `templates/clearance/queue.html` |
| URL name | `app:name` | `clearance:queue` |

Use descriptive English words: `schedule`, not `sch`.

## Layout

- Four spaces per indent, never tabs. Maximum line length 120.
- One statement per line. Break long calls across lines inside brackets.
- Imports grouped: standard library, Django, then our apps (ruff sorts them).

## Structure (avoid bad smells)

- **Business rules live in services**, not views or templates. A view should read input, call one service, and render.
- **Keep functions short**: one job each. If a function needs "and" to describe it, split it.
- **No duplicate code**: if you copy a block twice, make it a function.
- **Comments explain why, not what.** Every module starts with a docstring saying what it is for.
- Use `Decimal` for scores and GPA, never `float`.

## Tests

- Every rule has a test; every bug fix starts with a failing test.
- Pure calculations use `SimpleTestCase` (no database, fast). Anything touching models uses `TestCase`.
- Build test data with `core/tests/factories.py`.

## Licence header

Every source file begins with:

```python
# SPDX-License-Identifier: MIT
```
