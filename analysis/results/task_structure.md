# Structure of the ground-truth queries

| Task | tables | joins | subqueries | nesting | predicates | aggregates | tokens | Spider 1.0 | Undeclared join conditions | First attempt (/48) |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 2 | 1 | 0 | 0 | 3 | 1 | 29 | hard | - | 31 |
| E2 | 3 | 2 | 0 | 0 | 4 | 1 | 42 | extra | - | 11 |
| E3 | 2 | 1 | 0 | 0 | 2 | 1 | 26 | hard | - | 3 |
| E4 | 3 | 2 | 0 | 0 | 2 | 1 | 35 | extra | - | 9 |
| M1 | 4 | 3 | 0 | 0 | 3 | 4 | 49 | extra | - | 0 |
| M2 | 4 | 3 | 0 | 0 | 4 | 1 | 50 | extra | - | 12 |
| M3 | 2 | 1 | 0 | 0 | 1 | 2 | 23 | hard* | quiz.course_id = course.course_id | 34 |
| M4 | 3 | 0 | 2 | 1 | 3 | 2 | 71 | hard* | - | 11 |
| H1 | 3 | 2 | 0 | 0 | 5 | 1 | 45 | hard | temporal BETWEEN join | 3 |
| H2 | 2 | 1 | 0 | 0 | 2 | 1 | 26 | hard | - | 12 |
| H3 | 2 | 1 | 0 | 0 | 3 | 1 | 26 | medium | - | 18 |
| H4 | 2 | 2 | 2 | 1 | 2 | 3 | 54 | hard* | - | 11 |

Spider 1.0 hardness: manual count of evaluation.py components; * conditional (derived tables, division) or outside the Spider grammar (M4). All queries are 'easy' under Spider 2.0 (< 80 tokens).

## Spearman correlation with first-attempt success (n = 12)

| Metric | rho |
|---|---|
| tables | -0.51 |
| joins | -0.44 |
| subqueries | -0.07 |
| nesting | -0.07 |
| predicates | -0.21 |
| aggregates | -0.16 |
| tokens | -0.42 |
| Spider 1.0 hardness | -0.40 |
| undeclared joins | 0.10 |
