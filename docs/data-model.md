# Data model

Owner: Database Designer. GitHub renders the diagram below automatically.

```mermaid
erDiagram
    USER ||--o| STUDENT_PROFILE : "has"
    DEPARTMENT ||--o{ STUDENT_PROFILE : "enrols"
    DEPARTMENT ||--o{ COURSE : "offers"
    ACADEMIC_SESSION ||--o{ RESULT : "in"
    STUDENT_PROFILE ||--o{ RESULT : "earns"
    COURSE ||--o{ RESULT : "graded in"
    STUDENT_PROFILE ||--o| CLEARANCE : "opens"
    CLEARANCE ||--|{ CLEARANCE_ITEM : "has one per unit"
    CLEARANCE_UNIT ||--o{ CLEARANCE_ITEM : "reviews"
    USER }o--o{ CLEARANCE_UNIT : "officer of"
    CLEARANCE_ITEM ||--o{ CLEARANCE_EVENT : "logged in"
    USER ||--o{ CLEARANCE_EVENT : "acted"

    USER {
        string username "matric no for students"
        string role "student|officer|registry|admin"
    }
    STUDENT_PROFILE {
        string matric_no "unique"
        string programme
        int level
    }
    COURSE {
        string code "unique"
        string title
        int credit_units
        int level
    }
    RESULT {
        decimal score "0-100"
        string grade "copied on save"
        decimal grade_points "copied on save"
        string semester
    }
    GRADE_BAND {
        string letter
        decimal min_score
        decimal max_score
        decimal points
    }
    CLEARANCE_UNIT {
        string code
        string name
        int order
        bool is_final_signoff
        bool is_active
    }
    CLEARANCE {
        string status "in_progress|cleared"
        datetime completed_at
    }
    CLEARANCE_ITEM {
        string status "pending|approved|rejected"
        text remark
        datetime decided_at
    }
    CLEARANCE_EVENT {
        string action "submitted|approved|rejected|resubmitted"
        text note
        datetime created_at
    }
```

## Data dictionary

| Table | Key rules |
| --- | --- |
| `accounts_user` | Username allows `/` so students log in with matric numbers. One role per user. |
| `academics_studentprofile` | One per student user; `matric_no` unique. |
| `academics_result` | One per student + course + session + semester. `grade` and `grade_points` are copied from the scale when saved, so changing the scale later does not rewrite old transcripts. |
| `academics_gradeband` | The grading scale. Bands must not overlap (checked in `clean()`). Loaded by migration `0003`. |
| `clearance_clearanceunit` | Exactly one unit should have `is_final_signoff` (the Registry). |
| `clearance_clearanceitem` | One per clearance + unit (database constraint). Indexed on unit + status for fast queues. |
| `clearance_clearanceevent` | Append-only audit trail; read-only in the admin. |

## Migrations

Run `python manage.py makemigrations` after changing a model and commit the file. CI fails if a model change has no migration.
