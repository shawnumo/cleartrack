# 0003: Store the grading scale as data, and copy grades onto results

- **Status:** Accepted (Milestone 1)

## Context

Babcock's grading scale (Academic Policies Manual 2023–2027) differs from other Nigerian universities: an A starts at 80, not 70. Scales also change over time.

## Decision

- The scale lives in the `GradeBand` table, loaded by a data migration with the Babcock values. Administrators can edit it in the admin panel.
- When a result is saved, its letter grade and points are **copied onto the result**.

## Why

- Another university can adopt ClearTrack by editing six rows, with no code change.
- Copying the grade means a future scale change cannot silently rewrite an old student's transcript.

## Trade-off

If a result was entered under the wrong scale, it must be re-saved to pick up the corrected grade. A management command for this is on the backlog.
