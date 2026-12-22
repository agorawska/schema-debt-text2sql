# Performance per model

- **Question:** How often does each model solve a task, at once and with feedback, and how many turns and errors does it take?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the main performance table ("Conversational Text-to-SQL performance per model"), the outcome bars of the figure "Outcomes and errors per model", and the section on the Multi-turn Resolution Rate.
- **Script:** `analysis/scripts/performance/model_performance.py`
- **As CSV:** [`model_performance.csv`](model_performance.csv)

## Main table

72 trials per model. *Initial*: first response of a trial; *final*: last response within the error budget. EX: execution accuracy. Low / high: solved trials per prompt variant (of 36). A configuration is a task with a prompt variant (24 per model, three repetitions each).

| Model | Initial valid SQL | Initial EX | Initial EX low / high | Final EX | Final EX low / high | Avg. turns | Avg. turns (solved) | Syntactic errors per trial | Semantic errors per trial | Configurations solved 3/3 | Configurations solved at least 1/3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 72 (100.0%) | 39 (54.2%) | 8 / 31 | 72 (100.0%) | 36 / 36 | 1.53 | 1.53 | 0.00 | 0.53 | 24 | 24 |
| Gemini 3.8 Flash | 72 (100.0%) | 36 (50.0%) | 7 / 29 | 72 (100.0%) | 36 / 36 | 1.58 | 1.58 | 0.00 | 0.58 | 24 | 24 |
| Devstral | 62 (86.1%) | 25 (34.7%) | 6 / 19 | 70 (97.2%) | 34 / 36 | 2.10 | 2.00 | 0.22 | 0.90 | 22 | 24 |
| Mistral Large | 68 (94.4%) | 31 (43.1%) | 7 / 24 | 66 (91.7%) | 33 / 33 | 1.96 | 1.77 | 0.08 | 0.96 | 22 | 22 |
| PLLuM | 50 (69.4%) | 11 (15.3%) | 3 / 8 | 33 (45.8%) | 18 / 15 | 3.83 | 2.15 | 1.29 | 2.08 | 8 | 14 |
| Bielik | 22 (30.6%) | 7 (9.7%) | 3 / 4 | 31 (43.1%) | 16 / 15 | 4.13 | 2.90 | 1.92 | 1.78 | 6 | 15 |
| EuroLLM | 21 (29.2%) | 6 (8.3%) | 3 / 3 | 8 (11.1%) | 4 / 4 | 4.33 | 1.50 | 3.18 | 1.04 | 2 | 4 |
| ALIA | 13 (18.1%) | 0 (0.0%) | 0 / 0 | 0 (0.0%) | 0 / 0 | 4.26 | n/a | 3.79 | 0.47 | 0 | 0 |

## Outcome of the trials and recovery

Multi-turn Resolution Rate: share of failed first attempts that were solved with feedback.

| Model | Solved by the first response | Solved after feedback | Unsolved | Multi-turn Resolution Rate | Unsolved, ended on the syntactic budget |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 39 | 33 | 0 | 33/33 (100.0%) | 0/0 |
| Gemini 3.8 Flash | 36 | 36 | 0 | 36/36 (100.0%) | 0/0 |
| Devstral | 25 | 45 | 2 | 45/47 (95.7%) | 0/2 |
| Mistral Large | 31 | 35 | 6 | 35/41 (85.4%) | 0/6 |
| PLLuM | 11 | 22 | 39 | 22/61 (36.1%) | 15/39 |
| Bielik | 7 | 24 | 41 | 24/65 (36.9%) | 19/41 |
| EuroLLM | 6 | 2 | 64 | 2/66 (3.0%) | 53/64 |
| ALIA | 0 | 0 | 72 | 0/72 (0.0%) | 67/72 |

## Recovery by the kind of the first error

A trial whose first query executed but was incorrect started with expert feedback; a trial whose first response did not execute started with an automatic error message.

| Models | First query incorrect: solved in the end | First response not executable: solved in the end |
|---|---|---|
| large API | 136/143 (95%) | 13/14 (93%) |
| self-deployed | 29/82 (35%) | 19/182 (10%) |

## Turns with reasoning

Responses for which the provider reported reasoning tokens. For the other models none were reported; Bielik leaked reasoning tags in some responses (`../errors/response_patterns.md`).

- Claude Opus 5.5: 43 of 110
- Gemini 3.8 Flash: 111 of 114

## Totals

- large API: 131 of 288 trials solved at once, 280 in the end
- self-deployed: 24 of 288 trials solved at once, 72 in the end
