# Roadmap

Milestones follow the course weeks, so each one puts the next lecture topic into practice.

| Milestone | Weeks | Lecture topic | Goal | Status |
| --- | --- | --- | --- | --- |
| M1 Foundation | 1–2 (lecture weeks 3–4) | Organisation, team, project tools | Repository, roles, tools, requirements, working clearance workflow and transcript view | Done (v0.1.0) |
| M2 Transcripts and architecture | 3–4 (lecture weeks 5–6) | Architecture, security, concurrency, refactoring | Transcript requests and Registry processing, CSV result import, code-metrics review | Next |
| M3 Interface and support | 5–6 (lecture weeks 7–8) | User interface, user support | PDF transcripts, email notifications, accessibility pass, help and FAQ, user guide | Planned |
| M4 Release | 7–8 (lecture weeks 9–10) | Project governance | Public deployment, v1.0 release notes, final demo and report | Planned |

## M2 backlog

| Issue | Owner | Depends on |
| --- | --- | --- |
| `TranscriptRequest` model (destination, copies, status, fee) | Oretuyi Oluwanifemi | — |
| Request transcript page, shown only when fully cleared | Otude Maureen | TranscriptRequest model |
| Registry transcript queue: Processing → Ready → Dispatched | Oweidenmo Emmanuel | TranscriptRequest model |
| CSV import of results with an error report | Samuel Olukoremiwa | — |
| Password reset and "change password" page | Onikosi Emmanuel | — |
| Rate-limit failed logins | Onikosi Emmanuel | — |
| Interview the Registry: answer the three open questions in requirements.md | Okpala Chisom | — |
| Measure code metrics (complexity, coupling) and refactor the worst function | Umo Shawn | — |
| Test plan for M2 and regression tests for each bug | Vincent Favour | — |
| Decide hosting (PythonAnywhere vs Render) and write the deploy guide | Samuel Nnah | — |
| Meeting notes for each stand-up; update user guide | Olomu Faith | — |
