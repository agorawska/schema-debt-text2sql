# What makes a task difficult

- **Question:** Is first-attempt success related to schema debt or to the structure of the query?
- **Data:** the 12 diagnostic tasks and the first responses of all models (48 per task).
- **In the paper:** the correlations in section "Success by Task Complexity".
- **Script:** `analysis/scripts/performance/task_difficulty.py`
- **As CSV:** [`task_difficulty.csv`](task_difficulty.csv), [`task_difficulty__query_structure.csv`](task_difficulty__query_structure.csv)

With 12 tasks, only large correlations are meaningful; the results are exploratory.

## Schema debt per task

| Form of schema debt | E1 | E2 | E3 | E4 | M1 | M2 | M3 | M4 | H1 | H2 | H3 | H4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| undocumented rules | x | x | x | x | x | x | x | x | x | x | x | x |
| duplicated attributes | x |  | x |  | x |  |  |  |  |  |  |  |
| legacy tables | x | x | x |  | x | x |  | x | x |  |  |  |
| empty tables |  |  | x |  |  |  |  |  |  |  |  |  |
| missing or incomplete foreign keys |  | x |  |  | x |  |  | x |  | x |  | x |
| abandoned, added or unused columns |  | x |  |  | x |  |  |  |  | x | x |  |
| stale or misleading attributes |  |  |  |  |  |  |  |  | x |  |  | x |
| relation only via temporal ranges |  |  |  |  |  |  |  |  | x |  |  |  |

## Number of debt forms and first-attempt success

Spearman's rho with a two-sided permutation p (100,000 permutations). The association is negative under every definition, but its size depends on whether tables that no reference query needs are counted. Last row: E = 0, M = 1, H = 2.

| Per task | E1 | E2 | E3 | E4 | M1 | M2 | M3 | M4 | H1 | H2 | H3 | H4 | rho | p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Solved by the first response (of 48) | 31 | 11 | 3 | 9 | 0 | 12 | 34 | 11 | 3 | 12 | 18 | 11 |  |  |
| Debt forms: all forms (used in the paper) | 3 | 4 | 4 | 1 | 5 | 2 | 1 | 3 | 4 | 3 | 2 | 3 | -0.67 | 0.020 |
| Debt forms: without legacy and empty tables | 2 | 3 | 2 | 1 | 4 | 1 | 1 | 2 | 3 | 3 | 2 | 3 | -0.48 | 0.114 |
| Debt forms: also without foreign keys missing in legacy tables | 2 | 2 | 2 | 1 | 3 | 1 | 1 | 1 | 3 | 3 | 2 | 3 | -0.37 | 0.238 |
| Difficulty group | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 0.10 | 0.757 |

## Structure of the reference queries

Spider 1.0 hardness was counted by hand from the components of its evaluation script; * marks conditional values (derived tables, division) and M4, which is outside the Spider grammar. All queries are "easy" under Spider 2.0 (fewer than 80 tokens). *Undeclared joins*: join conditions without a declared foreign key.

| Task | tables | joins | subqueries | nesting | predicates | aggregates | tokens | Spider 1.0 | Undeclared joins | Solved by the first response (of 48) |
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

Correlation with first-attempt success:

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

## Challenges by task group

Assigned by hand from the reference queries.

| Challenge | Domain interpretation (E1-E4) | Data joining (M1-M4) | Misleading columns (H1-H4) |
|---|---|---|---|
| Undocumented business term | yes | yes | yes |
| Multi-hop path, bridge tables, attribute choice | - | yes | yes |
| Misleading schema element | - | (M1) | yes |
| Tables joined | 2-3 | 2-4 | 2-3 (+ subqueries) |
| Join type | equi | equi, EXISTS | equi, temporal, subquery |
| Aggregation | COUNT | SUM, AVG, ratio | COUNT(DISTINCT), AVG |
