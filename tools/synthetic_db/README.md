# Synthetic replication database

A fully synthetic, anonymized stand-in for the production database used in the study. No production record is
copied: every row is generated from a fixed seed. The schema is the production DDL 1:1
(`tools/ddl/full_schema.sql`, 133 tables). Only these are reproduced from production:

- public reference lists: voivodeships, Polish city names, contest editions;
- categorical value domains: project types, moderation statuses, SSO providers, roles, course-stage names;
- structural properties of the data that decide whether a query is correct.

Names of people, schools, partners, courses and projects are invented, and e-mail addresses use `example.org`.

## Purpose: preserving the traps

The database keeps the outcome of every query executed in the study. A query that returned the correct result on
production returns the correct result here, and an incorrect query still returns a result that differs from the
correct one. This covers all 770 distinct executed (task, SQL) pairs in `logs/`, checked by `validate.py` (report:
`validation.md`).

These are the traps behind the feedback contexts:

| Trap | Built in |
|---|---|
| Ongoing vs. completed projects | `project_completed_at`, a redundant `project_completed` flag that is inconsistent only in inactive projects, inactive projects, project types other than `project` |
| Contest edition | edition derived from the completion date (`editions` ranges); the legacy `project_edition` column agrees with it only for a minority of projects |
| School / location | `projects.school_id` is empty before 2020, while `project_data.school_id` is always set; `users.user_city` is mostly empty and often differs from the school's city |
| Facebook login | `user_sso` (several providers per user) vs. the legacy `users.user_id_fb` |
| Teachers | `g_is_teacher` vs. JSON `user_roles`; the `teachers` table |
| Stages | several entries per stage, re-entries into earlier stages, entries recorded twice with the same timestamp, one project entering planning and execution at the same instant (a data error), a `stage_current` flag that is sometimes stale |
| Membership, supervision, partners | inactive members, waiting/rejected supervisors, inactive or rejected partner links, duplicated partner links, partner names that repeat across editions, programmes without any accepted active project |
| Notifications | seen (`notification_saw`) vs. read (`notification_viewed_at`) |
| Quizzes | untaken quizzes with NULL `quiz_passed`, courses without quizzes, inactive courses |
| Points | most point types inactive (`type_active`), categories vs. types |
| Topics | inactive topics without ongoing projects, ongoing projects without a topic |

The remaining tables used by the queries, and the debt tables (`old_*`, `projects_history*`, invitations, join
requests, resignations), are filled at a small scale. All other tables are empty. Absolute numbers differ from
production (106,165 rows in 50 tables), so the expected results in `harness/tasks_results/` were recomputed on this
database.

## Files

| File | Role |
|---|---|
| `generate.py` | builds the database (seed 2026 by default) |
| `reference.py` | reference lists and value domains |
| `schema_info.py` | parses `tools/ddl/full_schema.sql` (columns, keys, generated columns) |
| `validate.py` | recomputes the ground truth and the accepted alternative forms, runs every executed query and compares verdicts with the logs |
| `predicate_check.py` | counts, for every ground-truth predicate, the rows that violate it and checks that removing it changes the result (report: `predicate_check.md`) |
| `build.sh` | starts a disposable Percona 5.7.44 container, then generates, validates and dumps (without compose) |
| `zwzt_synth.sql.gz` | dump of the default build |
| `docker-compose.yml` | Percona 5.7.44 with the production server settings; imports the dump on the first start |

## Usage

```bash
# ready-made database from the dump (127.0.0.1:8212, root / synth, database zwzt_synth)
docker compose -f tools/synthetic_db/docker-compose.yml up -d --wait
SYNTH_DB_PASSWORD=synth uv run python tools/synthetic_db/validate.py

# rebuild from scratch (container synth-percona on 127.0.0.1:8212)
tools/synthetic_db/build.sh

# or step by step, against any MySQL 5.7 server
export SYNTH_DB_PASSWORD=...
uv run python tools/synthetic_db/generate.py --host 127.0.0.1 --port 8212 --database zwzt_synth
uv run python tools/synthetic_db/validate.py --host 127.0.0.1 --port 8212 --database zwzt_synth

# or restore the dump
gunzip -c tools/synthetic_db/zwzt_synth.sql.gz | mysql zwzt_synth
```

Use the production server settings: `sql_mode`
`ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION`,
latin1 server character set, `lower_case_table_names=0`. To run the study harness on this database, point
`MYSQL_HOST`, `MYSQL_PORT` and `MYSQL_DATABASE` at it; `harness/tasks_results/` already holds the expected results
for this database.

## Validation

To judge a query, `validate.py` applies the study's comparison (`harness/sqlstudy/compare.py`) against these
references:

- the ground truth;
- the accepted alternative forms (`harness/tasks_results/*_alt_*.csv`, written as queries in `validate.py`);
- two forms that the evaluator accepted without a result file: an identifier instead of a name in C4, and partner
  names, one row per partner, in E2.

It then applies the equivalence rules that reproduce the evaluator's other acceptances
(`analysis/scripts/robustness/equivalence_rules.py`).

Result for the default build:

- 770 of 770 outcomes preserved (361 correct, 409 incorrect);
- no engine errors.

Of the 361 queries that ended a successful trial, 273 reproduce the ground-truth result exactly, 43 match an
admissible alternative, 42 match under an equivalence rule and 3 match an operator-accepted form.

In 33 of the 39 ground-truth predicates, some rows violate the predicate while satisfying all the others, and
removing the predicate changes the result (`predicate_check.py`). The other six are not violated in the production
data either, and queries that omit them were scored correct in the study:

- the project type in E1 and E2 (no active ongoing project and no accepted partner link of another type);
- `course_active` in M3 (inactive courses have no quizzes);
- `project_active` in H1 (inactive projects completed in 2023/2024 have no active members);
- `user_active` in H3 (no inactive teacher logs in with Facebook);
- `project_completed_at IS NOT NULL` in H1, which the edition join already implies.

Why each of them is redundant, and how many correct queries omit it, is in
`analysis/results/robustness/redundant_predicates.md`.

The generator is deterministic: two builds produce byte-identical dumps.

With other seeds, a few M3 queries can change outcome. These queries compute a fraction with `* 1.0 /` or `AVG(1.0
…)`, which returns more decimal places than the ground truth's `SUM / COUNT` (four). The fraction can then fall
exactly on a rounding boundary. This is a numeric coincidence, not a missing trap. Rerun `validate.py` after
changing the seed.

## Published logs

The study logs in `logs/` were run on the production snapshot. Before publication, `tools/logs/logs_synthesize.py`
replaced every result derived from production data with the result of the same query on this database:

- the `result-NN.jsonl` files;
- `execution.preview` and `execution.row_count`;
- the comparisons with the expected results and the matching events.

It also regenerated `harness/tasks_results/` on this database and made all paths relative. Model responses, SQL,
engine errors, feedback, verdicts and trial status are kept as recorded, and each trial carries `"results_source":
"synthetic"`.

On the regenerated data, the automatic comparison agrees with the one recorded in the study in all 1,153 compared
turns. `tools/logs/logs_verify.py` reports the same findings as on the original logs. Every analysis script except
one reproduces its output on the original logs byte for byte. The exception is
`analysis/scripts/robustness/accepted_results.py`, whose row counts come from the synthetic results.

In `11_alt_1.csv` the NULL ratios are written as ` null`, as in the study's file. The comparison reads that value
as text, so this alternative never matched a NULL, either in the study or here.

