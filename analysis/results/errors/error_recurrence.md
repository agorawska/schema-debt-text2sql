# Recurrence of errors

- **Question:** After an error of a family, does the next response make the same kind of error?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the paragraph on persisting schema errors in section "Quantitative Error Analysis".
- **Script:** `analysis/scripts/errors/error_recurrence.py`
- **As CSV:** [`error_recurrence.csv`](error_recurrence.csv), [`error_recurrence__business_errors.csv`](error_recurrence__business_errors.csv)

## Same family in the next response

Responses with a family that were followed by another response. An error of an executed query cannot be seen if the next response does not execute; the table below corrects for that.

| Family | all models | large API | self-deployed |
|---|---|---|---|
| schema grounding | 335/452 (74%) | 1/10 (10%) | 334/442 (76%) |
| syntax | 48/63 (76%) | - | 48/63 (76%) |
| generation | 6/65 (9%) | 0/7 (0%) | 6/58 (10%) |
| aggregation (engine error) | 10/21 (48%) | 0/5 (0%) | 10/16 (63%) |
| aggregation (wrong result) | 15/57 (26%) | 1/12 (8%) | 14/45 (31%) |
| relational path | 23/76 (30%) | 2/13 (15%) | 21/63 (33%) |
| misleading element | 38/186 (20%) | 18/90 (20%) | 20/96 (21%) |
| business filter | 21/271 (8%) | 2/119 (2%) | 19/152 (13%) |
| business term | 47/183 (26%) | 6/55 (11%) | 41/128 (32%) |
| repeated query | 7/43 (16%) | 0/2 (0%) | 7/41 (17%) |

## Business errors, if the next query executed

Only next responses in which the error can be observed: the query executed and is not the last, unlabeled response of the trial. An incorrect query that was resent unchanged counts as a recurrence, even if the evaluator only noted that the query was unchanged.

| Family | Next responses | Not executable | Same family again (observable), all models | large API | self-deployed |
|---|---|---|---|---|---|
| business filter | 271 | 67 | 24/198 (12%) | 2/115 (2%) | 22/83 (27%) |
| business term | 183 | 48 | 54/119 (45%) | 6/51 (12%) | 48/68 (71%) |
| misleading element | 186 | 51 | 50/118 (42%) | 19/78 (24%) | 31/40 (78%) |

## Schema errors

| Model | Schema error followed by another one |
|---|---|
| Claude Opus 5.5 | - |
| Gemini 3.8 Flash | - |
| Devstral | 0/7 (0%) |
| Mistral Large | 1/3 (33%) |
| PLLuM | 19/59 (32%) |
| Bielik | 25/57 (44%) |
| EuroLLM | 112/139 (81%) |
| ALIA | 178/187 (95%) |

- self-deployed models: 334/442 (76%); 95% cluster-bootstrap interval over the 12 tasks (10,000 resamples, seed 1): 66-82%.
- All models: of the 452 next responses, 15 were rejected by the validator and 7 failed with another engine error, which can hide an invalid reference.
- Whether the *same* invalid name returns: `schema_errors.md`.

## Trials that started with a schema error

- large API: 3 of 3 solved in the end
- self-deployed: 8 of 123 solved in the end

## How the failed trials of the self-deployed models ended

- 216 failed trials: 154 ended on the syntactic budget, 123 of them with a schema error in the last response.
