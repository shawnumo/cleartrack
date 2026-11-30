# Governance

ClearTrack is a **client-oriented** open-source project (Week 2 lecture): a small team building for one client, the university's clearance offices and Registry. It is run so that it could later become **community-oriented**, with other universities contributing.

## Roles and access

| Access | Who | Can |
| --- | --- | --- |
| Read | Everyone | Clone the code, open issues, comment, open pull requests from a fork or branch |
| Write | All ten team members | Push branches to the main repository |
| Merge | Team Lead (maintainer) | Merge approved pull requests into `main` |
| Admin | Team Lead | Change repository settings, branch protection and access |

This follows the open-source pattern from the Week 3–4 lecture: everyone can read, a select few can write, and fewer still are admins.

`main` is protected: no direct pushes, CI must pass, and one approving review is required.

## How decisions are made

1. **Small decisions** (naming, a bug fix approach): the person doing the work decides; the reviewer can object in the pull request.
2. **Medium decisions** (a new library, a model change): propose in GitHub Discussions. If nobody objects within 48 hours, it is accepted ("lazy consensus").
3. **Big decisions** (architecture, licence, scope): discussed at the weekly stand-up. If the team cannot agree, the Team Lead decides.

Every medium or big decision is written up as a short record in [`docs/decisions/`](docs/decisions/), saying what was decided, why, and what else was considered.

## Meetings

- Weekly stand-up on Google Meet (about 30 minutes): what each person finished, what is next, what is blocking them.
- Notes go in `docs/meetings/` using the template there, written by the Documentation and Community Lead.

## Changing roles

Roles in [MAINTAINERS.md](MAINTAINERS.md) can change by agreement at a stand-up. Update the file in a pull request.
