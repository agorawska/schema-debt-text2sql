# Results without the repaired trials

- **Question:** Would the conclusions change without the trials that were continued or replaced after the initial runs?
- **Data:** 576 diagnostic trials, 81 of which were repaired, and their original versions in `logs/excluded/`.
- **In the paper:** the table of continued or replaced trials and "Robustness of the results".
- **Script:** `analysis/scripts/robustness/results_without_repairs.py`
- **As CSV:** [`results_without_repairs.csv`](results_without_repairs.csv)

## Repairs

`analysis/data/repairs.csv` lists the 81 trials (86 repairs) with the reason, the turn they were continued from, and their outcome before and after.

| Repair | Reason | Repairs |
|---|---|---|
| continued | feedback deviated from the disclosure policy (contexts corrected) | 37 |
| continued | code fence after a leaked </think> tag not recognized by the validator | 35 |
| continued | result misjudged by the evaluator (re-evaluated) | 2 |
| continued | feedback context CTX-051 contradicted CTX-027 and CTX-048 (wording revised) | 2 |
| continued | operator prompt text pasted into the feedback | 1 |
| continued | final response cut off at the endpoint's context limit (16384 tokens) | 1 |
| new run | SQL function wrongly rejected by the validator | 8 |

## Main results on three sets of trials

| Trials | Models | Final EX | Correction uptake | Uptake if the next query executed | Schema error followed by another one |
|---|---|---|---|---|---|
| all trials, as reported | large API | 280/288 (97%) | 352/393 (90%) | 352/377 (93%) | 1/10 (10%) |
| all trials, as reported | self-deployed | 72/288 (25%) | 187/584 (32%) | 187/339 (55%) | 334/442 (76%) |
| without the repaired trials | large API | 274/281 (98%) | 327/365 (90%) | 327/349 (94%) | 1/10 (10%) |
| without the repaired trials | self-deployed | 50/214 (23%) | 108/330 (33%) | 108/173 (62%) | 294/362 (81%) |
| with the original versions of 81 trials | large API | 280/288 (97%) | 350/391 (90%) | 350/375 (93%) | 1/10 (10%) |
| with the original versions of 81 trials | self-deployed | 67/288 (23%) | 173/536 (32%) | 173/290 (60%) | 336/445 (76%) |

## Models whose results changed through the repairs

Solved trials of 72.

| Model | Initial EX, original versions | Initial EX, reported | Final EX, original versions | Final EX, reported |
|---|---|---|---|---|
| Bielik | 4 | 7 | 27 | 31 |
| EuroLLM | 6 | 6 | 7 | 8 |

## Confidence intervals of the reported shares

95% cluster bootstrap over the 12 tasks, 10,000 resamples, seed 1.

| Models | Correction uptake | Uptake if the next query executed | Schema error followed by another one |
|---|---|---|---|
| large API | 82-96% | 86-98% | - (10 cases) |
| self-deployed | 24-42% | 46-65% | 66-82% |
