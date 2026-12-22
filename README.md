# Text-to-SQL over Legacy Schemas with Technical Debt

Online appendix to the paper *Text-to-SQL over Legacy Schemas with Technical Debt: An Experimental Study of
General-Purpose LLMs under Human-in-the-Loop Correction* (PVLDB, Experiment, Analysis & Benchmark track).

Anna Gorawska, Mateusz Bugajak  
Silesian University of Technology, Gliwice, Poland

If you use this repository, please cite the paper (`CITATION.cff`).

The repository contains the evaluation harness, the 16 tasks with their prompts and ground-truth queries, the
feedback repository, the conversation logs of all 768 reported trials (8 models, 16 tasks, 2 prompt variants,
3 repetitions), the scripts behind every number in the paper, and a synthetic database for re-running queries.

**Query results in this repository come from the synthetic database, not from production.** The study ran on a
snapshot of a production database that contains personal data. Every result file in `logs/` and every
expected-result file in `harness/tasks_results/` was regenerated on the synthetic database
(`tools/synthetic_db/`). Re-scored as in the study, all 770 distinct executed queries keep their classification
(361 correct, 409 incorrect; `tools/synthetic_db/validation.md`). Model responses, SQL, feedback, engine messages,
execution times and verdicts are unchanged. Endpoint addresses of the self-hosted models are replaced with `REPLACE_ME`.

## Layout

```
harness/                 evaluation harness (the code that ran the trials)
  main.py, sqlstudy/     runner, validator, result comparison, providers, trial store
  tasks.json             32 prompts: E1-E4, M1-M4, H1-H4 (diagnostic) and C1-C4 (control), _low and _high
  prompts/mysql57.txt    system prompt
  simplified_ddl.sql     preprocessed DDL sent to the models
  ground_truth/          ground-truth queries
  tasks_results/         expected results (N_alt_K.csv: accepted alternative forms)
  feedback_repository.json   64 feedback contexts, three paraphrases each (CTX-063 withdrawn)
  models.json            model identifiers and generation settings
  database.mysql.json    execution limits
tests/                   test suite (pytest)
tools/
  ddl/                   full production DDL (schema only) and the script that preprocesses it
  synthetic_db/          deterministic generator of the synthetic database, dump, docker-compose, validation
  logs/                  log verification, summaries, export, regeneration of results on the synthetic database
  logs/maintenance/      one-off log repairs used during the study (continuation, translation, renaming)
logs/                    768 trials, one directory each
  excluded/              88 versions of repaired trials from before the repair (index.csv)
analysis/
  scripts/               analyses behind the paper's tables and figures
  results/               their outputs, the supplementary tables and the list of repaired trials
  data/                  inputs: error-family mappings, schema-debt inventory queries and aggregates
```

`analysis/README.md` maps each script to its output and to the part of the paper it supports.

## Setup

Python 3.14 with [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run pytest
uv run python harness/main.py --list     # tasks and models, no connections
uv run python harness/main.py --demo     # offline demo on SQLite with recorded responses
```

## Reproducing the analyses

The analyses read only the logs and need neither a database nor API keys:

```bash
uv run python analysis/scripts/error_families.py      # writes analysis/results/error_families.md
uv run python analysis/scripts/results_stats.py       # prints success rates, turns, per-task results
uv run python tools/logs/logs_verify.py               # consistency check of all logs
uv run python tools/logs/logs_summary.py -o results.csv
```

The analyses use the 576 diagnostic trials (`logs/badanie_[EMH]*`); the control queries C1-C4 have their own table
in `analysis/results/supplementary_tables.md`. `logs_verify.py` reports 5 errors in three early Mistral Large
trials of E1 (evaluated manually before automatic comparison was added) and informational notes such as `moved`
(paths recorded on another machine) and `legacy` (older log format).

## Synthetic database

```bash
docker compose -f tools/synthetic_db/docker-compose.yml up -d --wait   # MySQL 5.7 on 127.0.0.1:8212
SYNTH_DB_PASSWORD=synth uv run python tools/synthetic_db/validate.py --port 8212
```

The generator (`tools/synthetic_db/generate.py`, seed 2026) builds 106,165 rows in 50 tables (those the tasks
query and the debt tables), using the production DDL and reproducing the data-quality traps the tasks depend on. Details, the list of
traps and the check that every ground-truth predicate is exercised are in `tools/synthetic_db/README.md`.

## Running trials

```bash
cp .env.example .env          # API keys and MYSQL_* (e.g. the synthetic database)
uv run python harness/main.py --task E1_low --models claude --repetitions 3
uv run python harness/main.py --resume logs/<trial directory>
```

Protocol, as implemented:

- The model receives the system prompt with the DDL and the task prompt, and must answer with one SQL block
  containing one `SELECT`. The validator rejects other responses with a `[SQL validation]` message.
- Accepted SQL runs unchanged in a read-only transaction with a server-side time limit (see below). Engine errors
  are returned verbatim.
- The full result is compared with every expected-result file of the task (column order and names, row order are
  ignored; numbers are compared at the precision of the expected file). A match ends the trial as a success.
- Otherwise the operator decides; for a wrong result the feedback consists of contexts from
  `feedback_repository.json` (`--resume --feedback-ctx CTX-001,CTX-056` composes it from the repository).
  The wording of CTX-051 was revised after the runs, because "completed quizzes" contradicted CTX-027 and CTX-048;
  its two affected trials were continued with the new wording, and the old one is kept under
  `previous_annotations`. CTX-063 was withdrawn as invalid (it asks for active project supervisors, who have no
  status column) and has no active annotations; it was never used.
- Separate budgets of three syntactic and three semantic corrections; the fourth error of a kind ends the trial.
- Sampling: temperature 0.05, top-p 0.9 where the API accepts them; the seed is drawn per trial and logged.

The self-hosted models ran on Hugging Face Inference Endpoints; put your own endpoint address in `models.json`.

## Logs

Each trial directory (`<study>_<task>_<model>_r<repetition>_<timestamp>_<id>`) holds:

- `state.json`: full conversation, prompts, model configuration, every response, SQL, validation, execution,
  comparison, feedback and evaluation source;
- `events.jsonl`: timestamped events;
- `summary.json`: per-trial metrics (initial valid SQL, initial and final execution accuracy, turns, budgets);
- `result-NN.jsonl`: full result of turn NN (first line: columns), here from the synthetic database.

`execution.duration_seconds` is the execution time measured in the study on the production snapshot, not on the
synthetic database. The time limit per query (`statement_timeout_ms` in `harness/database.mysql.json`, recorded for
each trial in `state.json` under `database_config`) was:

| Limit | Trials |
|---|---|
| 30 s | 348 diagnostic trials |
| 100 s | 226 diagnostic trials and all 192 control trials |
| 500 s (raised manually) | M3_high ALIA r1 |
| 1,000 s (raised manually) | M3_low EuroLLM r2 |

Two queries interrupted at a lower limit were executed again, unchanged, with more time: M3_high ALIA r1 turn 3
(after about 30, 35 and 101 s) and M3_high ALIA r2 turn 1 (five times after 30-34 s). The interrupted attempts remain
in `events.jsonl`; only the last execution counts. No query exceeded the final limit (MySQL error 3024). The limit of
M3_low EuroLLM r2 was raised for queries of its original run; the trial was later continued from turn 2 (see
`analysis/results/repairs.csv`), and those turns are no longer part of it. The longest successful query took 102.1 s
(M3_high ALIA r1, under the 500 s limit); under the 100 s limit the longest took 92.2 s, under the 30 s limit 23.3 s,
and under the 1,000 s limit 13.3 s.

`results_source: "synthetic"` in `state.json` marks the regenerated results. 81 diagnostic trials were continued
or replaced after the initial runs (table of repairs in the paper); `analysis/results/repairs.csv` lists them
with the turn they were continued from and their outcome before and after. `logs/excluded/` keeps the version of
each trial from before each repair, processed like the main logs (results regenerated on the synthetic database,
endpoint addresses replaced): 78 copies of continued trials (`<trial>__before_repair`, or `__before_repair1` and
`__before_repair2` for the four trials continued twice) and the 10 replaced runs (`<run>__replaced`; in E3_high
EuroLLM r1 and r2 two runs each, as the second run still met a function the validator wrongly rejected).
`logs/excluded/index.csv` links each copy to its trial in `logs/` and its row in `repairs.csv`. These versions are
used only for the comparison in `analysis/results/sensitivity_checks.md`; `logs_verify.py` skips the folder unless it is given as the logs directory
(`logs_verify.py logs/excluded` reports only the shared trial identifiers and repetitions of these copies).

## Licence

Code: MIT. Schema and synthetic database (`tools/ddl/full_schema.sql`, `harness/simplified_ddl.sql`, the DDL in the
recorded prompts, `tools/synthetic_db/zwzt_synth.sql.gz`): all rights reserved, for reviewing and reproducing the
results of the paper only. Other data, logs and documentation: CC BY 4.0. See `LICENSE`.
