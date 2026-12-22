# Reference conditions that do not change the result

- **Question:** Can a query be counted as correct although it omits a business rule?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** "Six of the 39 predicates in the reference queries do not change the result" in section "Threats to Validity".
- **Script:** `analysis/scripts/robustness/redundant_predicates.py`
- **As CSV:** [`redundant_predicates.csv`](redundant_predicates.csv)

## The six conditions

The kind was assigned by the domain expert. How they were found: `tools/synthetic_db/predicate_check.md`.

| Task | Condition | Kind | Explanation |
|---|---|---|---|
| E1 | `project_type = 'project'` | legacy data | Other types (ambassador, leader, mentor projects) were run in the past; the application no longer supports them and they remain only in the database. |
| E2 | `project_type = 'project'` | organizational rule | Only projects of type 'project' have partners. |
| M3 | `course_active = true` | property of the snapshot | An inactive course with quizzes is possible, but the snapshot has none. |
| H1 | `project_active = 1` | property of the snapshot | A completed project can be deactivated (disqualified), but none completed in 2023/2024 has active members. |
| H1 | `project_completed_at IS NOT NULL` | logical redundancy | Implied by the join on the edition dates. |
| H3 | `user_active = true` | property of the snapshot | An inactive teacher with a Facebook login is possible, but the snapshot has none. |

## Correct queries that omit the condition

Last column: final queries that omit it and matched a reference automatically on the production snapshot, which shows that the omission did not change their result.

| Task | Condition | First responses, low | high | Final responses, low | high | Matched automatically |
|---|---|---|---|---|---|---|
| E1 | `project_type = 'project'` | 13 | 3 | 13 | 3 | 10 |
| E2 | `project_type = 'project'` | 0 | 0 | 0 | 0 | 0 |
| M3 | `course_active = true` | 18 | 3 | 18 | 3 | 7 |
| H1 | `project_active = 1` | 0 | 0 | 1 | 0 | 1 |
| H1 | `project_completed_at IS NOT NULL` | 0 | 3 | 14 | 12 | 26 |
| H3 | `user_active = true` | 6 | 0 | 6 | 0 | 6 |

## Correct queries that omit any of them

Without the H1 condition that is logically redundant.

| Response | Prompt | Models | Correct | Omit a condition | Contain all |
|---|---|---|---|---|---|
| first | low | large API | 28 | 28 | 0 |
| first | low | self-deployed | 9 | 9 | 0 |
| first | low | all models | 37 | 37 | 0 |
| first | high | large API | 103 | 0 | 103 |
| first | high | self-deployed | 15 | 6 | 9 |
| first | high | all models | 118 | 6 | 112 |
| final | low | large API | 139 | 29 | 110 |
| final | low | self-deployed | 38 | 9 | 29 |
| final | low | all models | 177 | 38 | 139 |
| final | high | large API | 141 | 0 | 141 |
| final | high | self-deployed | 34 | 6 | 28 |
| final | high | all models | 175 | 6 | 169 |

A correct result ended the trial, so these omissions received no correction. "Contain all" is therefore not the
accuracy the models would have reached had the omissions been corrected.

No counterexample rows were added to the synthetic database: the study evaluates answers on the production snapshot, and
the synthetic database reproduces its verdicts. For the conditions classified as properties of the snapshot, a query
without the condition could return a wrong answer on later data.
