# Use of the feedback contexts

- **Question:** Which feedback messages were used, how often, and for whom?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the paragraph "Semantic Feedback Protocol" and the feedback part of section "Threats to Validity".
- **Script:** `analysis/scripts/feedback/context_usage.py`
- **As CSV:** [`context_usage.csv`](context_usage.csv)

## Overview

- 531 corrections (executed, incorrect responses answered with contexts) with 1062 uses of contexts; a context repeated within one message counts once.
- Uses by prompt variant: large API low 358, high 43; self-deployed low 468, high 193.
- Contexts used only for large API models: 6; only for self-deployed models: 30; for both: 27.
- Contexts never used: none (CTX-063 was withdrawn as invalid and is not counted here).
- Rotation of the three wordings (wording r in repetition r at the first use, then the next one): 976 of 1062 uses follow it; of the others, 72 differ at the first use and 14 at a later one.

## Contexts per correction

| Contexts in the message | Corrections |
|---|---|
| 1 | 252 |
| 2 | 107 |
| 3 | 114 |
| 4 | 44 |
| 5 | 6 |
| 6 | 8 |

## Every context

Uptake as defined in `correction_uptake.md`; uses that cannot be judged are left out of it. All three wordings of each message: `docs/feedback.md`.

| Context | Error it corrects | Family | Uses | Uses, large API | Taken up | of | Uses, self-deployed | Taken up | of |
|---|---|---|---|---|---|---|---|---|---|
| CTX-007 | Project must be of type 'project' | business filter | 128 | 74 | 72 | 74 | 54 | 35 | 54 |
| CTX-004 | Project must be active | business filter | 119 | 71 | 69 | 71 | 48 | 33 | 48 |
| CTX-011 | User must be active | business filter | 88 | 42 | 40 | 42 | 46 | 22 | 45 |
| CTX-026 | Incorrect interpretation of duplicated project data | misleading element | 60 | 41 | 17 | 35 | 19 | 1 | 17 |
| CTX-010 | Incorrect interpretation of notification status | business term | 49 | 16 | 15 | 16 | 33 | 6 | 31 |
| CTX-014 | No changes made to the SQL query | repeated query | 43 | 2 | 1 | 1 | 41 | 2 | 18 |
| CTX-002 | Incorrect interpretation of edition | misleading element | 41 | 21 | 21 | 21 | 20 | 4 | 19 |
| CTX-009 | Incorrect table join | relational path | 41 | 11 | 8 | 11 | 30 | 1 | 26 |
| CTX-012 | Incorrect identification of teachers | misleading element | 38 | 12 | 10 | 12 | 26 | 1 | 24 |
| CTX-029 | Incorrect inclusion of inactive point categories | business filter | 31 | 12 | 12 | 12 | 19 | 2 | 18 |
| CTX-013 | Project must remain active in the partner program | business filter | 30 | 12 | 12 | 12 | 18 | 6 | 17 |
| CTX-001 | Incorrect interpretation of finalist | business term | 26 | 10 | 10 | 10 | 16 | 2 | 15 |
| CTX-033 | Incorrect interpretation of project stage entry dates | misleading element | 24 | 7 | 4 | 7 | 17 | 3 | 14 |
| CTX-023 | Incorrect interpretation of SSO authentication | business term | 21 | 8 | 6 | 8 | 13 | 4 | 12 |
| CTX-032 | Incorrect interpretation of project roles | business term | 19 | 4 | 3 | 4 | 15 | 0 | 11 |
| CTX-005 | Project must be completed | business filter | 17 | 0 | 0 | 0 | 17 | 9 | 17 |
| CTX-025 | Incorrect interpretation of project stages | business term | 17 | 1 | 1 | 1 | 16 | 1 | 13 |
| CTX-021 | Incorrect interpretation of student location | misleading element | 15 | 8 | 7 | 8 | 7 | 1 | 7 |
| CTX-041 | Incorrect interpretation of partner program participation | business filter | 15 | 0 | 0 | 0 | 15 | 6 | 14 |
| CTX-028 | Incorrect interpretation of project supervisor status | business filter | 14 | 12 | 12 | 12 | 2 | 0 | 2 |
| CTX-047 | Incorrect interpretation of point categories | relational path | 14 | 0 | 0 | 0 | 14 | 3 | 14 |
| CTX-024 | Incorrect interpretation of stage names and slugs | business term | 13 | 9 | 5 | 8 | 4 | 0 | 3 |
| CTX-039 | Incorrect comparison of awarded and total projects | business term | 13 | 0 | 0 | 0 | 13 | 0 | 9 |
| CTX-050 | Incorrect relationship between quizzes and course stages | relational path | 13 | 0 | 0 | 0 | 13 | 0 | 9 |
| CTX-035 | Missing project metrics | aggregation (wrong result) | 12 | 6 | 6 | 6 | 6 | 3 | 6 |
| CTX-038 | Incorrect aggregation of results | aggregation (wrong result) | 12 | 0 | 0 | 0 | 12 | 4 | 10 |
| CTX-036 | Incorrect filtering of notification types | business filter | 11 | 0 | 0 | 0 | 11 | 1 | 10 |
| CTX-020 | teacher | business term | 10 | 2 | 2 | 2 | 8 | 3 | 8 |
| CTX-031 | Incorrect interpretation of awarded project counts | aggregation (wrong result) | 10 | 0 | 0 | 0 | 10 | 2 | 8 |
| CTX-015 | Incorrect interpretation of e-learning completion | business filter | 7 | 2 | 2 | 2 | 5 | 2 | 5 |
| CTX-042 | Incorrect inclusion of students in teacher counts | business term | 7 | 0 | 0 | 0 | 7 | 5 | 7 |
| CTX-006 | Project must not be completed | business filter | 6 | 1 | 1 | 1 | 5 | 3 | 5 |
| CTX-008 | Incorrect interpretation of project visibility | misleading element | 6 | 1 | 1 | 1 | 5 | 3 | 5 |
| CTX-016 | Incorrect project-edition relationship | misleading element | 6 | 2 | 2 | 2 | 4 | 0 | 2 |
| CTX-017 | Incorrect interpretation of team membership | relational path | 6 | 1 | 1 | 1 | 5 | 0 | 4 |
| CTX-040 | Incorrect aggregation of teachers and students | aggregation (wrong result) | 6 | 0 | 0 | 0 | 6 | 0 | 5 |
| CTX-049 | Incorrect inclusion of inactive courses | business filter | 6 | 0 | 0 | 0 | 6 | 4 | 5 |
| CTX-003 | Only counting project owners | business term | 5 | 0 | 0 | 0 | 5 | 2 | 5 |
| CTX-057 | Incorrect assumptions about edition dates | misleading element | 5 | 0 | 0 | 0 | 5 | 1 | 3 |
| CTX-018 | Incorrect counting of distinct entities | aggregation (wrong result) | 4 | 1 | 1 | 1 | 3 | 3 | 3 |
| CTX-019 | Incorrect interpretation of student participation | business term | 4 | 4 | 4 | 4 | 0 | 0 | 0 |
| CTX-030 | Incorrect interpretation of project point awards | aggregation (wrong result) | 4 | 4 | 3 | 4 | 0 | 0 | 0 |
| CTX-048 | Incorrect interpretation of total quiz counts | business term | 4 | 0 | 0 | 0 | 4 | 1 | 3 |
| CTX-051 | Counting quiz questions or answers instead of quizzes | business term | 4 | 0 | 0 | 0 | 4 | 1 | 3 |
| CTX-052 | Incorrect interpretation of partner program relationships | relational path | 4 | 0 | 0 | 0 | 4 | 0 | 4 |
| CTX-037 | Incorrect filtering of projects by completion status | business filter | 3 | 0 | 0 | 0 | 3 | 0 | 3 |
| CTX-044 | Incorrect interpretation of current project stage | misleading element | 3 | 0 | 0 | 0 | 3 | 0 | 2 |
| CTX-045 | Incorrect approximation of date-based results | aggregation (wrong result) | 3 | 0 | 0 | 0 | 3 | 1 | 3 |
| CTX-053 | Incorrect interpretation of Olympiad participants | business term | 3 | 0 | 0 | 0 | 3 | 0 | 3 |
| CTX-056 | Incorrect interpretation of finalist status | business term | 3 | 0 | 0 | 0 | 3 | 1 | 3 |
| CTX-061 | Incorrect aggregation of project metrics | aggregation (wrong result) | 3 | 0 | 0 | 0 | 3 | 1 | 3 |
| CTX-043 | Incorrect use of historical project data | misleading element | 2 | 0 | 0 | 0 | 2 | 1 | 2 |
| CTX-054 | Incorrect interpretation of Facebook authentication | business term | 2 | 0 | 0 | 0 | 2 | 1 | 2 |
| CTX-058 | Incorrect interpretation of finalist status | business term | 2 | 0 | 0 | 0 | 2 | 0 | 1 |
| CTX-060 | Incorrect handling of duplicate records | aggregation (wrong result) | 2 | 0 | 0 | 0 | 2 | 0 | 1 |
| CTX-022 | Incorrect interpretation of program participation | business term | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| CTX-027 | Incorrect interpretation of quiz counts | business term | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| CTX-034 | Incorrect interpretation of project stage relationships | relational path | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| CTX-046 | Incorrect calculation of average values | aggregation (wrong result) | 1 | 0 | 0 | 0 | 1 | 1 | 1 |
| CTX-055 | Incorrect filtering by edition | business filter | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| CTX-059 | Incorrect inclusion of inactive project members | business filter | 1 | 0 | 0 | 0 | 1 | 1 | 1 |
| CTX-062 | Incorrect aggregation by region | aggregation (wrong result) | 1 | 0 | 0 | 0 | 1 | 0 | 1 |
| CTX-064 | Using names instead of identifiers | aggregation (wrong result) | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
