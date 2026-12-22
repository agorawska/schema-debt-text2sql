# How a trial ran

1. The model receives the system prompt (`harness/prompts/mysql57.txt`) with the DDL (`harness/simplified_ddl.sql`) and the
   question. It must answer with one SQL block containing one `SELECT`.
2. The validator rejects any other response with a `[SQL validation]` message.
3. Accepted SQL runs unchanged in a read-only transaction with a time limit. Engine errors are returned verbatim.
4. The full result is compared with every expected-result file of the task. The order of columns and rows and the column
   names are ignored; numbers are compared at the precision of the expected file. A match ends the trial as solved.
5. Otherwise the evaluator decides. For a wrong result, the feedback consists of contexts from the
   [feedback repository](feedback.md).
6. There are separate budgets of three corrections for responses that do not execute and three for wrong results. The fourth
   error of a kind ends the trial.

Sampling: temperature 0.05 and top-p 0.9 where the API accepts them; the seed is drawn per trial and logged. The
self-deployed models ran on Hugging Face Inference Endpoints (`harness/SERVING.md`); their addresses are replaced with
`REPLACE_ME`.

## Changes to the feedback contexts

- CTX-051 was reworded after the runs, because "completed quizzes" contradicted CTX-027 and CTX-048. Its two affected trials
  were continued with the new wording. The old wording is kept under `previous_annotations`.
- CTX-063 was withdrawn as invalid: it asks for active project supervisors, who have no status column. It was never used.

## Continued and replaced trials

81 diagnostic trials were continued or replaced after the initial runs. `analysis/data/repairs.csv` lists them with the
reason, the turn they were continued from, and their outcome before and after. Their earlier versions are in
`logs/excluded/`. The results without them are in `analysis/results/robustness/results_without_repairs.md`.

## Time limits

`execution.duration_seconds` in the logs is the time measured on the production snapshot, not on the synthetic database. The
limit per query (`statement_timeout_ms` in `harness/database.mysql.json`, recorded for each trial in `state.json` under
`database_config`) was:

| Limit | Trials | Longest successful query |
|---|---|---|
| 30 s | 348 diagnostic trials | 23.3 s |
| 100 s | 226 diagnostic trials and all 192 control trials | 92.2 s |
| 500 s (raised manually) | M3_high ALIA r1 | 102.1 s |
| 1,000 s (raised manually) | M3_low EuroLLM r2 | 13.3 s |

Two queries interrupted at a lower limit were executed again, unchanged, with more time: M3_high ALIA r1 turn 3 (after about
30, 35 and 101 s) and M3_high ALIA r2 turn 1 (five times after 30-34 s). The interrupted attempts remain in `events.jsonl`;
only the last execution counts. No query exceeded the final limit (MySQL error 3024). The limit of M3_low EuroLLM r2 was
raised for queries of its original run; the trial was later continued from turn 2, and those turns are no longer part of it.
