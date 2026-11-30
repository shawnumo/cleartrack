# Bug tracking

Owner: QA and Release Manager. We use GitHub Issues, set up to work like the Bugzilla process from the Week 3–4 lecture.

## Life cycle of an issue

```mermaid
stateDiagram-v2
    [*] --> New: reported with the issue form
    New --> Triaged: QA sets severity, priority, component, milestone
    Triaged --> InProgress: assigned member starts a branch
    InProgress --> InReview: pull request opened
    InReview --> InProgress: changes requested
    InReview --> Closed: merged (fixed)
    New --> Closed: duplicate / won't fix / not a bug
    Closed --> New: reopened (bug came back)
```

## Labels

| Group | Labels |
| --- | --- |
| Type | `bug`, `enhancement`, `documentation`, `question` |
| Status | `status: new`, `status: triaged`, `status: in progress`, `status: in review` |
| Severity | `severity: blocker`, `severity: critical`, `severity: major`, `severity: minor`, `severity: trivial` |
| Priority | `priority: P1` (this week), `priority: P2` (this milestone), `priority: P3` (later) |
| Component | `area: accounts`, `area: academics`, `area: clearance`, `area: ui`, `area: devops` |
| Newcomers | `good first issue` |

`scripts/setup_github.sh` creates all of these, plus the milestones and the starting backlog.

## Bug attributes we record

Summary, component, severity, priority, assignee, platform and browser, version, steps to reproduce, expected vs actual result, attachments, and links to issues it depends on or blocks. Most come from the bug report form; the rest are labels and fields on the issue.

## Triage rhythm

The QA lead triages new issues twice a week (Tuesday and Friday) and raises anything `severity: blocker` in the WhatsApp group straight away.
