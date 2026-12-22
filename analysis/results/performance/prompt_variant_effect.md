# Effect of the prompt variant

- **Question:** How much does a high-context prompt help, and does it help both model groups?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** section "Prompt Specificity and Success Rates".
- **Script:** `analysis/scripts/performance/prompt_variant_effect.py`
- **As CSV:** [`prompt_variant_effect.csv`](prompt_variant_effect.csv)

## Solved trials and turns by prompt variant

Of 36 trials per model and variant, 144 per group and variant.

| Models | Solved by the first response, low | high | Solved in the end, low | high | Avg. turns, low | high |
|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 8 | 31 | 36 | 36 | 1.92 | 1.14 |
| Gemini 3.8 Flash | 7 | 29 | 36 | 36 | 1.97 | 1.19 |
| Devstral | 6 | 19 | 34 | 36 | 2.58 | 1.61 |
| Mistral Large | 7 | 24 | 33 | 33 | 2.36 | 1.56 |
| PLLuM | 3 | 8 | 18 | 15 | 3.78 | 3.89 |
| Bielik | 3 | 4 | 16 | 15 | 4.31 | 3.94 |
| EuroLLM | 3 | 3 | 4 | 4 | 4.39 | 4.28 |
| ALIA | 0 | 0 | 0 | 0 | 4.50 | 4.03 |
| large API | 28 | 103 | 139 | 141 | 2.21 | 1.38 |
| self-deployed | 9 | 15 | 38 | 34 | 4.24 | 4.03 |
| all models | 37 | 118 | 177 | 175 | 3.23 | 2.70 |

## Sign test: first responses, high vs. low context (used in the paper)

Units: tasks (12), or pairs of model and task.

| Models | Unit | High-context better | Low-context better | p |
|---|---|---|---|---|
| large API | task | 10 | 1 | 0.0117 |
| large API | model and task | 30 | 1 | 2.98e-08 |
| self-deployed | task | 3 | 1 | 0.625 |
| self-deployed | model and task | 3 | 1 | 0.625 |
| all models | task | 10 | 1 | 0.0117 |
| all models | model and task | 33 | 2 | 3.67e-08 |

## Do the large API models gain more than the self-deployed models?

Correct first responses per task (of 12). Gain: high minus low. Exploratory, not corrected for multiple tests.

| Models | Prompt | E1 | E2 | E3 | E4 | M1 | M2 | M3 | M4 | H1 | H2 | H3 | H4 | All |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| large API | low | 10 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 6 | 0 | 28/144 |
| large API | high | 12 | 11 | 3 | 9 | 0 | 12 | 11 | 11 | 3 | 12 | 10 | 9 | 103/144 |
| self-deployed | low | 3 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 9/144 |
| self-deployed | high | 6 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 2 | 2 | 15/144 |
| difference in gains |  | -1 | +11 | +3 | +9 | +0 | +12 | +0 | +11 | +3 | +12 | +2 | +7 |  |

Difference in gains: higher in 9 tasks, lower in 1, tied in 2; sign test p = 0.021; mean +47.9 pp, 95% bootstrap interval 24.3 to 70.8 pp. Leaving out one task: 43.2 to 53.0 pp.

## Supplementary: McNemar tests over single trials (not used in the paper)

Pairs of trials with the same model, task and repetition. The repetitions are not independent, so these p-values are too small; the paper relies on the tests over tasks above.

| Outcome | Models | Only high-context correct | Only low-context correct | p |
|---|---|---|---|---|
| first response | large API | 76 | 1 | 1.03e-21 |
| first response | self-deployed | 7 | 1 | 0.0703 |
| first response | all models | 83 | 2 | 1.89e-22 |
| final | large API | 2 | 0 | 0.5 |
| final | self-deployed | 9 | 13 | 0.523 |
| final | all models | 11 | 13 | 0.839 |
