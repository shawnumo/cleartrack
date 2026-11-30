# Requirements

Owner: Requirements Analyst. Source of policy rules: [Babcock University Academic Policies Manual 2023–2027](https://babcock.edu.ng/storage/media/9ee40d02-2069-4ecf-90c3-885ce5536eef.pdf).

## Actors

| Actor | Description |
| --- | --- |
| Student | Final-year student who needs to be cleared and wants a transcript |
| Clearance officer | Staff member of one unit (Department, Library, Bursary, Hall, ...) |
| Registry officer | Sees every student, gives the final sign-off, processes transcripts |
| System administrator | Manages units, officers, courses, results and the grading scale |

## User stories

| ID | Story | Acceptance criteria | Milestone |
| --- | --- | --- | --- |
| US-01 | As a student, I can log in and see my clearance progress across every unit | Login with matric number; dashboard shows % and per-unit status | M1 ✅ |
| US-02 | As a student, I can start my clearance with one click | One pending request is created per active unit; pressing twice creates no duplicates | M1 ✅ |
| US-03 | As a student, I can see why a unit rejected me and resubmit | Rejection reason shown word for word; Resubmit returns it to Pending | M1 ✅ |
| US-04 | As an officer, I see pending requests for my own unit only | Other units' requests never appear; opening their URL gives 404 | M1 ✅ |
| US-05 | As an officer, I can approve, or reject with a reason | Rejection without a reason is refused; every decision is logged with name and time | M1 ✅ |
| US-06 | As a registry officer, I see all students and give the final sign-off | Final sign-off is refused until every other unit has approved | M1 ✅ |
| US-07 | As a student, I can view my unofficial transcript | Results by semester, GPA, CGPA, class of degree, grading key | M1 ✅ |
| US-08 | As a cleared student, I can request an official transcript and name the receiving institution | Button only appears when fully cleared; first copy free | M2 |
| US-09 | As a registry officer, I can move a transcript request through Processing → Ready → Dispatched | Student sees each status change | M2 |
| US-10 | As a registry officer, I can import results from a CSV file | Invalid rows are reported, not silently skipped | M2 |
| US-11 | As a student, I can download my transcript as a PDF | PDF matches the on-screen transcript | M3 |
| US-12 | As any user, I get an email when a status changes | Email sent on approve, reject, cleared, transcript ready | M3 |
| US-13 | As any user, I can read help for my role | Help page and FAQ for students and officers | M3 |

## Business rules

1. **Grading scale** (5-point): A 80–100 = 5, B 60–79.99 = 4, C 50–59.99 = 3, D 45–49.99 = 2, E 40–44.99 = 1, F 0–39.99 = 0. Stored in the `GradeBand` table so it can change without code.
2. **GPA** = Σ(credit units × grade points) ÷ Σ credit units, rounded half up to two decimal places. CGPA uses all semesters.
3. **Class of degree**: First Class 4.50–5.00, Second Class Upper 3.50–4.49, Second Class Lower 2.50–3.49, Third Class 2.00–2.49.
4. **Final sign-off**: the Registry unit can approve only after every other unit has approved.
5. **Transcripts** (M2): written request; none released until all financial obligations are met (so the Bursary must have approved); first copy free; later copies carry a fee and go only to institutions the student names.

## Non-functional requirements

| Area | Requirement |
| --- | --- |
| Security | Every page checks the user's role; students see only their own records; officers only their unit's requests |
| Integrity | Two officers cannot both decide the same request (row locking) |
| Audit | Every submission and decision is kept and cannot be edited |
| Usability | Works on a phone screen; status colours also have text labels; keyboard focus is visible |
| Portability | Runs on Windows, macOS, Linux and Google Colab with Python 3.10+ |

## Open questions for the Registry

1. Is CGPA rounded or truncated to two decimal places before deciding the class of degree? (We round half up.)
2. When a failed course is retaken, do both attempts count towards CGPA? (We count both.)
3. Which units must clear a student, and in what order? (Demo data uses eight units plus Registry.)
