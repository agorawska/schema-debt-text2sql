# Uncertainty and significance tests

Cluster bootstrap over 12 tasks, 10000 resamples, seed 1.

| Model | Initial EX | 95% CI | Final EX | 95% CI | Tasks solved in all 6 trials |
|---|---|---|---|---|---|
| Mistral Large | 43.1% | [25.0, 61.1] | 91.7% | [75.0, 100.0] | 11/12 |
| Devstral | 34.7% | [16.7, 55.6] | 97.2% | [93.1, 100.0] | 10/12 |
| EuroLLM | 8.3% | [0.0, 25.0] | 11.1% | [0.0, 27.8] | 1/12 |
| ALIA | 0.0% | [0.0, 0.0] | 0.0% | [0.0, 0.0] | 0/12 |
| Bielik | 9.7% | [0.0, 26.4] | 43.1% | [23.6, 63.9] | 2/12 |
| PLLuM | 15.3% | [0.0, 34.7] | 45.8% | [23.6, 68.1] | 3/12 |
| Claude Opus 5.5 | 54.2% | [38.9, 70.8] | 100.0% | [100.0, 100.0] | 12/12 |
| Gemini 3.8 Flash | 50.0% | [33.3, 66.7] | 100.0% | [100.0, 100.0] | 12/12 |

## McNemar (exact), final EX, European model vs. reference, paired trials

| European model | Reference | only European correct | only reference correct | p |
|---|---|---|---|---|
| Mistral Large | Claude Opus 5.5 | 0 | 6 | 0.0312 |
| Mistral Large | Gemini 3.8 Flash | 0 | 6 | 0.0312 |
| Devstral | Claude Opus 5.5 | 0 | 2 | 0.5 |
| Devstral | Gemini 3.8 Flash | 0 | 2 | 0.5 |
| PLLuM | Claude Opus 5.5 | 0 | 39 | 3.64e-12 |
| PLLuM | Gemini 3.8 Flash | 0 | 39 | 3.64e-12 |
| Bielik | Claude Opus 5.5 | 0 | 41 | 9.09e-13 |
| Bielik | Gemini 3.8 Flash | 0 | 41 | 9.09e-13 |
| EuroLLM | Claude Opus 5.5 | 0 | 64 | 1.08e-19 |
| EuroLLM | Gemini 3.8 Flash | 0 | 64 | 1.08e-19 |
| ALIA | Claude Opus 5.5 | 0 | 72 | 4.24e-22 |
| ALIA | Gemini 3.8 Flash | 0 | 72 | 4.24e-22 |

## McNemar (exact), high- vs. low-context prompt, paired by model, task and repetition

| Outcome | Group | only high correct | only low correct | p |
|---|---|---|---|---|
| initial EX | all | 83 | 2 | 1.89e-22 |
| initial EX | large | 76 | 1 | 1.03e-21 |
| initial EX | small | 7 | 1 | 0.0703 |
| final EX | all | 11 | 13 | 0.839 |
| final EX | large | 2 | 0 | 0.5 |
| final EX | small | 9 | 13 | 0.523 |

## Next-turn recurrence of error families by a-priori group

| Family | Large API models | Self-hosted models (<=70B) |
|---|---|---|
| SCHEMA | 1/10 (10%) | 334/442 (76%) |
| SYNTAX | - | 48/63 (76%) |
| GEN | 0/7 (0%) | 6/58 (10%) |
| AGG_ENGINE | 0/5 (0%) | 10/16 (62%) |
| BIZ_FILTER | 2/119 (2%) | 19/152 (12%) |
| BIZ_TERM | 6/55 (11%) | 41/128 (32%) |
| MISLEAD | 18/90 (20%) | 20/96 (21%) |
| REL | 2/13 (15%) | 21/63 (33%) |
| AGG | 1/12 (8%) | 14/45 (31%) |

Failed turns: large 236, small 1120.
