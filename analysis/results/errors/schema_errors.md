# Schema errors

- **Question:** Which invalid tables and columns do the models use, and do they repeat them?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** section "Valid SQL Rate and Syntactic Adherence", and the results on schema errors by prompt variant in section "Quantitative Error Analysis".
- **Script:** `analysis/scripts/errors/schema_errors.py`
- **As CSV:** [`schema_errors.csv`](schema_errors.csv)

## Invalid references by kind

Turns that failed with MySQL error 1054 (unknown column) or 1146 (unknown table). *Existing column*: a column of this name exists in the DDL, but not in the table the query takes it from.

| Model | existing column, wrong table or alias | non-existent column | non-existent table | all |
|---|---|---|---|---|
| Claude Opus 5.5 | 0 | 0 | 0 | 0 |
| Gemini 3.8 Flash | 0 | 0 | 0 | 0 |
| Devstral | 3 | 4 | 0 | 7 |
| Mistral Large | 2 | 1 | 0 | 3 |
| PLLuM | 28 | 30 | 8 | 66 |
| Bielik | 24 | 40 | 4 | 68 |
| EuroLLM | 112 | 42 | 28 | 182 |
| ALIA | 170 | 63 | 16 | 249 |
| All models | 339 | 180 | 56 | 575 |

Unknown tables used most often: `projects_partners` (12), `projects_points` (12), `projects_members_join_request` (9), `project_members` (7), `projects_members_invitations` (4), `users_sso` (4), `project_stage` (3), `project_type` (2).

## The next response after an invalid reference

| Models | same invalid reference | another invalid reference | no invalid reference |
|---|---|---|---|
| large API | 0/10 (0%) | 1/10 (10%) | 9/10 (90%) |
| self-deployed | 164/442 (37%) | 170/442 (38%) | 108/442 (24%) |

## First responses by prompt variant

First responses (of 144 per group and variant) with a schema error. A response rejected by the validator is not executed, so the rejection can hide a schema error.

| Models | Schema errors, low | high | Rejected by the validator, low | high |
|---|---|---|---|---|
| large API | 0/144 | 3/144 | 3/144 | 4/144 |
| self-deployed | 47/144 | 76/144 | 30/144 | 17/144 |
| self-deployed without Bielik | 45/108 | 66/108 | 9/108 | 3/108 |

- self-deployed, high vs. low: higher in 9 tasks, lower in 1, tied in 2; sign test p = 0.021; mean +20.1 pp, 95% bootstrap interval 9.0 to 31.9 pp.
- self-deployed without Bielik, high vs. low: higher in 7 tasks, lower in 1, tied in 4; sign test p = 0.070; mean +19.4 pp, 95% bootstrap interval 3.7 to 35.2 pp.

Self-deployed models, first responses that were not rejected, by the number of tables in the query:

| Tables in the query | Schema errors, low | high |
|---|---|---|
| 1 | 4/29 | 1/4 |
| 2 | 30/55 | 26/56 |
| 3 | 11/24 | 30/40 |
| 4 or more | 2/6 | 19/27 |
