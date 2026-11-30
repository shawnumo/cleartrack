#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
#
# One-time setup of the GitHub tracker: labels, milestones and the M2 backlog.
# Run by the Team Lead from the repository root, after:
#   1. installing the GitHub CLI (https://cli.github.com) and running `gh auth login`
#   2. pushing the repository to GitHub and running `gh repo set-default`
#
# Usage:  bash scripts/setup_github.sh
# Safe to re-run for labels; milestones and issues would be created twice.

set -euo pipefail

label() { gh label create "$1" --color "$2" --description "$3" --force >/dev/null && echo "label: $1"; }

echo "== Labels =="
label "bug" "d73a4a" "Something is not working"
label "enhancement" "a2eeef" "New feature or request"
label "documentation" "0075ca" "Docs, help page, README"
label "question" "d876e3" "Needs discussion"
label "good first issue" "7057ff" "Good for newcomers"
label "status: new" "ededed" "Not yet triaged"
label "status: triaged" "c5def5" "Severity, priority and owner set"
label "status: in progress" "fbca04" "Someone is working on it"
label "status: in review" "0e8a16" "Pull request open"
label "severity: blocker" "b60205" "App unusable"
label "severity: critical" "d93f0b" "Data wrong or lost"
label "severity: major" "e99695" "Feature broken"
label "severity: minor" "f9d0c4" "Workaround exists"
label "severity: trivial" "fef2c0" "Cosmetic"
label "priority: P1" "b60205" "This week"
label "priority: P2" "fbca04" "This milestone"
label "priority: P3" "c2e0c6" "Later"
label "area: accounts" "1d76db" "Login, roles, permissions"
label "area: academics" "1d76db" "Results, GPA, transcripts"
label "area: clearance" "1d76db" "Units, decisions, audit trail"
label "area: ui" "1d76db" "Templates and CSS"
label "area: devops" "1d76db" "Setup, CI, hosting"

echo "== Milestones =="
milestone() {
  gh api "repos/{owner}/{repo}/milestones" -f title="$1" -f description="$2" --silent && echo "milestone: $1"
}
milestone "M1 Foundation" "Repository, roles, tools, clearance workflow, transcript view (v0.1.0)"
milestone "M2 Transcripts and architecture" "Transcript requests, Registry processing, CSV import, metrics review"
milestone "M3 Interface and support" "PDF transcripts, notifications, accessibility, help and FAQ"
milestone "M4 Release" "Deployment, v1.0, final demo and report"

echo "== M2 backlog =="
issue() {  # title, labels, owner, body
  gh issue create --title "$1" --label "$2" --milestone "M2 Transcripts and architecture" \
    --body "$4

**Owner:** $3" >/dev/null && echo "issue: $1"
}
issue "Add TranscriptRequest model" "enhancement,area: academics,priority: P1,status: triaged" "Oretuyi Oluwanifemi" \
  "Fields: student, destination institution, address/email, copies, fee, status (submitted, processing, ready, dispatched), timestamps. First copy free. US-08."
issue "Request transcript page for fully cleared students" "enhancement,area: ui,priority: P1,status: triaged" "Otude Maureen" \
  "Show a Request transcript button only when clearance status is Cleared. Depends on the TranscriptRequest model. US-08."
issue "Registry transcript queue" "enhancement,area: clearance,priority: P1,status: triaged" "Oweidenmo Emmanuel" \
  "Registry moves requests Processing -> Ready -> Dispatched; student sees each change. Lock the row while updating. US-09."
issue "Import results from CSV" "enhancement,area: academics,priority: P2,status: triaged" "Samuel Olukoremiwa" \
  "Columns: matric_no, course_code, session, semester, score. Report every invalid row with its line number; import nothing if any row fails. US-10."
issue "Password change and reset pages" "enhancement,area: accounts,priority: P2,status: triaged" "Onikosi Emmanuel" \
  "Use Django's built-in password views with ClearTrack templates."
issue "Limit repeated failed logins" "enhancement,area: accounts,priority: P3,status: triaged" "Onikosi Emmanuel" \
  "Slow down or lock an account after several failed attempts (Week 5-6 security)."
issue "Answer the open questions with the Registry" "question,documentation,priority: P1,status: triaged" "Okpala Chisom" \
  "See docs/requirements.md: CGPA rounding, retaken courses, list and order of clearance units."
issue "Measure code metrics and refactor" "enhancement,priority: P2,status: triaged" "Umo Shawn" \
  "Run a complexity/coupling report (e.g. radon), record results in docs/metrics.md, refactor the worst function. Week 5-6."
issue "M2 test plan" "documentation,priority: P2,status: triaged" "Vincent Favour" \
  "Write docs/test-plan.md for M2 features and add regression tests for every bug fixed."
issue "Choose hosting and write deploy guide" "area: devops,priority: P2,status: triaged" "Samuel Nnah" \
  "Compare PythonAnywhere and Render free tiers; document environment variables and steps in docs/deploy.md."
issue "Stand-up notes and user guide update" "documentation,priority: P3,status: triaged" "Olomu Faith" \
  "One file per stand-up in docs/meetings/; update the help page as M2 features land."

echo "Done. Assign each issue to its owner's GitHub account on the website."
