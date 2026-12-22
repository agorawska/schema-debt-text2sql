# Error families

- **Question:** What kinds of errors do the models make?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the table "Error families and their source signals", part (b) of the figure "Outcomes and errors per model", and section "Quantitative Error Analysis".
- **Script:** `analysis/scripts/errors/error_families.py`
- **As CSV:** [`error_families.csv`](error_families.csv), [`error_families__per_trial.csv`](error_families__per_trial.csv), [`error_families__first_responses.csv`](error_families__first_responses.csv)

## How the families are assigned

No turn was annotated by hand or by a model. The numbers are **turns**: a turn whose correction combined contexts of
several families counts once in each of them. Correct results are not counted.

- Response not executed: the family follows from the validator's reason or the MySQL error code
  (`analysis/data/engine_families.csv`): *schema grounding*, *syntax*, *generation*, *aggregation (engine error)*.
- Query executed, but the result was wrong: the family follows from the feedback contexts the evaluator selected
  (`analysis/data/context_families.csv`): *aggregation (wrong result)*, *relational path*, *misleading element*,
  *business filter*, *business term*, *repeated query*. These errors are visible only if the SQL runs.
- *Unlabeled*: the last response of a trial that used up its semantic budget; no correction followed it.

The paper merges the two aggregation columns into one family.

## Turns

- Diagnostic tasks: 1708 turns; 101 rejected by the validator, 654 failed in the database engine, 953 executed.
- Failed turns: 1356 (large API 236, self-deployed 1120), of which 1286 have a family and 70 are unlabeled.
- Failed turns that did not execute: large API 22, self-deployed 733.
- With the control queries: 1950 turns.

## All turns, by model

| Trials | schema grounding | syntax | generation | aggregation (engine error) | aggregation (wrong result) | relational path | misleading element | business filter | business term | repeated query | all families | unlabeled turns |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 0 | 0 | 0 | 0 | 6 | 0 | 12 | 28 | 11 | 0 | 57 | 0 |
| Gemini 3.8 Flash | 0 | 0 | 0 | 0 | 4 | 0 | 17 | 29 | 9 | 0 | 59 | 0 |
| Devstral | 7 | 0 | 7 | 2 | 0 | 9 | 30 | 33 | 23 | 0 | 111 | 2 |
| Mistral Large | 3 | 0 | 0 | 3 | 2 | 4 | 31 | 29 | 12 | 2 | 86 | 6 |
| PLLuM | 66 | 9 | 16 | 2 | 26 | 22 | 41 | 51 | 48 | 16 | 297 | 24 |
| Bielik | 68 | 19 | 49 | 2 | 5 | 14 | 19 | 48 | 35 | 24 | 283 | 22 |
| EuroLLM | 182 | 29 | 2 | 16 | 7 | 19 | 24 | 30 | 32 | 0 | 341 | 11 |
| ALIA | 249 | 24 | 0 | 0 | 7 | 8 | 12 | 23 | 13 | 1 | 337 | 5 |

## Errors per trial, by model

The table above divided by the 72 trials, with the aggregation columns merged as in the figure of the paper.

| Model | schema grounding | syntax | generation | aggregation | relational path | misleading element | business filter | business term | repeated query | all |
|---|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 0.00 | 0.00 | 0.00 | 0.08 | 0.00 | 0.17 | 0.39 | 0.15 | 0.00 | 0.79 |
| Gemini 3.8 Flash | 0.00 | 0.00 | 0.00 | 0.06 | 0.00 | 0.24 | 0.40 | 0.13 | 0.00 | 0.82 |
| Devstral | 0.10 | 0.00 | 0.10 | 0.03 | 0.13 | 0.42 | 0.46 | 0.32 | 0.00 | 1.54 |
| Mistral Large | 0.04 | 0.00 | 0.00 | 0.07 | 0.06 | 0.43 | 0.40 | 0.17 | 0.03 | 1.19 |
| PLLuM | 0.92 | 0.13 | 0.22 | 0.39 | 0.31 | 0.57 | 0.71 | 0.67 | 0.22 | 4.13 |
| Bielik | 0.94 | 0.26 | 0.68 | 0.10 | 0.19 | 0.26 | 0.67 | 0.49 | 0.33 | 3.93 |
| EuroLLM | 2.53 | 0.40 | 0.03 | 0.32 | 0.26 | 0.33 | 0.42 | 0.44 | 0.00 | 4.74 |
| ALIA | 3.46 | 0.33 | 0.00 | 0.10 | 0.11 | 0.17 | 0.32 | 0.18 | 0.01 | 4.68 |

## First responses, by model

| Trials | schema grounding | syntax | generation | aggregation (engine error) | aggregation (wrong result) | relational path | misleading element | business filter | business term | repeated query | all families | unlabeled turns |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 0 | 0 | 0 | 0 | 5 | 0 | 9 | 24 | 11 | 0 | 49 | 0 |
| Gemini 3.8 Flash | 0 | 0 | 0 | 0 | 3 | 0 | 13 | 25 | 7 | 0 | 48 | 0 |
| Devstral | 2 | 0 | 7 | 1 | 0 | 3 | 18 | 26 | 15 | 0 | 72 | 0 |
| Mistral Large | 1 | 0 | 0 | 3 | 1 | 0 | 14 | 25 | 12 | 0 | 56 | 0 |
| PLLuM | 22 | 0 | 0 | 0 | 6 | 9 | 9 | 33 | 18 | 0 | 97 | 0 |
| Bielik | 12 | 3 | 35 | 0 | 1 | 1 | 3 | 14 | 5 | 0 | 74 | 0 |
| EuroLLM | 37 | 12 | 0 | 2 | 2 | 1 | 7 | 7 | 11 | 0 | 79 | 0 |
| ALIA | 52 | 7 | 0 | 0 | 1 | 3 | 6 | 13 | 7 | 0 | 89 | 0 |

- First responses of the large API models (of 288) with a business error (filter, term or misleading element): 140; with a schema error: 3
- First responses of the self-deployed models (of 288) with a business error (filter, term or misleading element): 80; with a schema error: 123

## By prompt variant

| Trials | schema grounding | syntax | generation | aggregation (engine error) | aggregation (wrong result) | relational path | misleading element | business filter | business term | repeated query | all families | unlabeled turns |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| large API, low | 6 | 0 | 3 | 2 | 12 | 10 | 60 | 119 | 45 | 2 | 259 | 5 |
| large API, high | 4 | 0 | 4 | 3 | 0 | 3 | 30 | 0 | 10 | 0 | 54 | 3 |
| self-deployed, low | 266 | 35 | 30 | 8 | 29 | 24 | 64 | 116 | 107 | 15 | 694 | 36 |
| self-deployed, high | 299 | 46 | 37 | 12 | 16 | 39 | 32 | 36 | 21 | 26 | 564 | 26 |
| all models, low | 272 | 35 | 33 | 10 | 41 | 34 | 124 | 235 | 152 | 17 | 953 | 41 |
| all models, high | 303 | 46 | 41 | 15 | 16 | 42 | 62 | 36 | 31 | 26 | 618 | 29 |

## By task group

| Trials | schema grounding | syntax | generation | aggregation (engine error) | aggregation (wrong result) | relational path | misleading element | business filter | business term | repeated query | all families | unlabeled turns |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| large API, E1-E4 (easy) | 2 | 0 | 0 | 0 | 2 | 11 | 5 | 38 | 16 | 1 | 75 | 0 |
| large API, M1-M4 (medium) | 2 | 0 | 2 | 3 | 10 | 0 | 41 | 39 | 5 | 1 | 103 | 7 |
| large API, H1-H4 (hard) | 6 | 0 | 5 | 2 | 0 | 2 | 44 | 42 | 34 | 0 | 135 | 1 |
| self-deployed, E1-E4 (easy) | 192 | 10 | 15 | 2 | 9 | 4 | 21 | 68 | 33 | 4 | 358 | 10 |
| self-deployed, M1-M4 (medium) | 180 | 47 | 23 | 8 | 26 | 33 | 19 | 44 | 21 | 14 | 415 | 23 |
| self-deployed, H1-H4 (hard) | 193 | 24 | 29 | 10 | 10 | 26 | 56 | 40 | 74 | 23 | 485 | 29 |
| all models, E1-E4 | 194 | 10 | 15 | 2 | 11 | 15 | 26 | 106 | 49 | 5 | 433 | 10 |
| all models, M1-M4 | 182 | 47 | 25 | 11 | 36 | 33 | 60 | 83 | 26 | 15 | 518 | 30 |
| all models, H1-H4 | 199 | 24 | 34 | 12 | 10 | 28 | 100 | 82 | 108 | 23 | 620 | 30 |
