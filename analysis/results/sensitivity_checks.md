# Sensitivity checks and breakdowns

## Initial and final EX by prompt variant (of 36)

| Model | Initial low | Initial high | Final low | Final high |
|---|---|---|---|---|
| alia | 0 | 0 | 0 | 0 |
| bielik | 3 | 4 | 16 | 15 |
| devstral | 6 | 19 | 34 | 36 |
| eurollm | 3 | 3 | 4 | 4 |
| mistral-large | 7 | 24 | 33 | 33 |
| pllum | 3 | 8 | 18 | 15 |
| claude | 8 | 31 | 36 | 36 |
| gemini-flash | 7 | 29 | 36 | 36 |

## First-attempt successes by task (of 12 per cell)

| Task | Large API low | Large API high | Self-deployed low | Self-deployed high |
|---|---|---|---|---|
| E1 | 10 | 12 | 3 | 6 |
| E2 | 0 | 11 | 0 | 0 |
| E3 | 0 | 3 | 0 | 0 |
| E4 | 0 | 9 | 0 | 0 |
| M1 | 0 | 0 | 0 | 0 |
| M2 | 0 | 12 | 0 | 0 |
| M3 | 12 | 11 | 6 | 5 |
| M4 | 0 | 11 | 0 | 0 |
| H1 | 0 | 3 | 0 | 0 |
| H2 | 0 | 12 | 0 | 0 |
| H3 | 6 | 10 | 0 | 2 |
| H4 | 0 | 9 | 0 | 2 |

## Without the 81 continued or replaced trials

| Trials | Group | Final EX | Uptake | Uptake if the next query executed | Schema-error recurrence |
|---|---|---|---|---|---|
| all | large API models | 280/288 (97%) | 352/393 (90%) | 352/377 (93%) | 1/10 (10%) |
| all | self-deployed models | 72/288 (25%) | 187/584 (32%) | 187/339 (55%) | 334/442 (76%) |
| without repairs | large API models | 274/281 (98%) | 327/365 (90%) | 327/349 (94%) | 1/10 (10%) |
| without repairs | self-deployed models | 50/214 (23%) | 108/330 (33%) | 108/173 (62%) | 294/362 (81%) |
| original versions of 81 trials | large API models | 280/288 (97%) | 350/391 (90%) | 350/375 (93%) | 1/10 (10%) |
| original versions of 81 trials | self-deployed models | 67/288 (23%) | 173/536 (32%) | 173/290 (60%) | 336/445 (76%) |

## Models affected by the repairs (of 72)

| Model | Initial EX | Initial EX, original versions | Final EX | Final EX, original versions |
|---|---|---|---|---|
| bielik | 7 | 4 | 31 | 27 |
| eurollm | 6 | 6 | 8 | 7 |

## 95% cluster-bootstrap intervals (12 tasks, 10,000 resamples, seed 1)

| Group | Uptake | Uptake if the next query executed | Schema-error recurrence |
|---|---|---|---|
| large API models | 82-96% | 86-98% | - (10 cases) |
| self-deployed models | 24-42% | 46-65% | 66-82% |

## Bielik: first responses

- With a closing `</think>` tag: 70 of 72.
- Validator outcome: select 37, multiple_blocks 31, parser_error 3, ambiguous_answer 1.
- Rejected for several SQL blocks: 31; all blocks contain the same query in 19 of them.

## Repeated invalid references (self-deployed models)

- Same invalid reference in the next response: 164 of 442 schema errors.
