# Tests of the differences between models

- **Question:** Which models differ from the two reference models, given only 12 tasks?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the sign tests and confidence intervals in section "Multi-turn Resolution Rate and Execution Accuracy".
- **Script:** `analysis/scripts/performance/model_comparison_tests.py`
- **As CSV:** [`model_comparison_tests__intervals.csv`](model_comparison_tests__intervals.csv), [`model_comparison_tests.csv`](model_comparison_tests.csv)

## Confidence intervals

Cluster bootstrap: the 12 tasks are resampled with their 6 trials each (10,000 resamples, seed 1).

| Model | Initial EX | 95% interval | Final EX | 95% interval | Tasks solved in all 6 trials |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 54.2% | 38.9-70.8% | 100.0% | 100.0-100.0% | 12/12 |
| Gemini 3.8 Flash | 50.0% | 33.3-66.7% | 100.0% | 100.0-100.0% | 12/12 |
| Devstral | 34.7% | 16.7-55.6% | 97.2% | 93.1-100.0% | 10/12 |
| Mistral Large | 43.1% | 25.0-61.1% | 91.7% | 75.0-100.0% | 11/12 |
| PLLuM | 15.3% | 0.0-34.7% | 45.8% | 23.6-68.1% | 3/12 |
| Bielik | 9.7% | 0.0-26.4% | 43.1% | 23.6-63.9% | 2/12 |
| EuroLLM | 8.3% | 0.0-25.0% | 11.1% | 0.0-27.8% | 1/12 |
| ALIA | 0.0% | 0.0-0.0% | 0.0% | 0.0-0.0% | 0/12 |

## Sign tests against the reference models (used in the paper)

Both references solved every trial, so the comparison with either is the same. A task or configuration counts against a model if the model solved a smaller share of its trials. Holm correction over the six European models.

| Unit | Model | Units worse than the reference | Units better | p | Adjusted p |
|---|---|---|---|---|---|
| task (n = 12) | Mistral Large | 1 | 0 | 1 | 1 |
| task (n = 12) | Devstral | 2 | 0 | 0.5 | 1 |
| task (n = 12) | PLLuM | 9 | 0 | 0.00391 | 0.0117 |
| task (n = 12) | Bielik | 10 | 0 | 0.00195 | 0.00781 |
| task (n = 12) | EuroLLM | 11 | 0 | 0.000977 | 0.00488 |
| task (n = 12) | ALIA | 12 | 0 | 0.000488 | 0.00293 |
| configuration (n = 24) | Mistral Large | 2 | 0 | 0.5 | 1 |
| configuration (n = 24) | Devstral | 2 | 0 | 0.5 | 1 |
| configuration (n = 24) | PLLuM | 16 | 0 | 3.05e-05 | 9.16e-05 |
| configuration (n = 24) | Bielik | 18 | 0 | 7.63e-06 | 3.05e-05 |
| configuration (n = 24) | EuroLLM | 22 | 0 | 4.77e-07 | 2.38e-06 |
| configuration (n = 24) | ALIA | 24 | 0 | 1.19e-07 | 7.15e-07 |

**A p-value that is not significant does not show that two models are equal.** The sign test uses only the units with different shares. Even without correction, p < 0.05 needs at least 6 of them, all in the same direction (p = 0.0312). With one differing task, as for Mistral Large, p is always 1.

## Supplementary: McNemar tests over single trials (not used in the paper)

**Do not read these p-values as evidence of a difference.** The test treats all 72 trials of a model as independent, but trials of the same task are not, so the p-values are too small. For example, all six failures of Mistral Large come from one task (M1): one difficulty counted six times. This gives p = 0.031, or 0.0625 after the Holm correction, but p = 1 in the test over tasks. The paper therefore relies on the sign tests above. Holm correction over the six European models, separately for each reference.

| Model | Reference | Only the model correct | Only the reference correct | p | Adjusted p |
|---|---|---|---|---|---|
| Mistral Large | Claude Opus 5.5 | 0 | 6 | 0.0312 | 0.0625 |
| Mistral Large | Gemini 3.8 Flash | 0 | 6 | 0.0312 | 0.0625 |
| Devstral | Claude Opus 5.5 | 0 | 2 | 0.5 | 0.5 |
| Devstral | Gemini 3.8 Flash | 0 | 2 | 0.5 | 0.5 |
| PLLuM | Claude Opus 5.5 | 0 | 39 | 3.64e-12 | 1.09e-11 |
| PLLuM | Gemini 3.8 Flash | 0 | 39 | 3.64e-12 | 1.09e-11 |
| Bielik | Claude Opus 5.5 | 0 | 41 | 9.09e-13 | 3.64e-12 |
| Bielik | Gemini 3.8 Flash | 0 | 41 | 9.09e-13 | 3.64e-12 |
| EuroLLM | Claude Opus 5.5 | 0 | 64 | 1.08e-19 | 5.42e-19 |
| EuroLLM | Gemini 3.8 Flash | 0 | 64 | 1.08e-19 | 5.42e-19 |
| ALIA | Claude Opus 5.5 | 0 | 72 | 4.24e-22 | 2.54e-21 |
| ALIA | Gemini 3.8 Flash | 0 | 72 | 4.24e-22 | 2.54e-21 |
