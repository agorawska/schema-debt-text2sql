# Expert intervention

- **Question:** How many expert corrections does a solved trial cost?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the number of corrections in sections "Prompt Specificity and Success Rates", "Robustness of the results" and "Threats to Validity".
- **Script:** `analysis/scripts/feedback/expert_intervention.py`
- **As CSV:** [`expert_intervention.csv`](expert_intervention.csv)

## Corrections and contexts

An expert correction is a message with at least one feedback context; validator and engine messages are automatic and not counted. *Per solved trial*: all corrections of the row, including those in failed trials, divided by its solved trials. *Judged results*: results that matched no reference automatically and were judged by the evaluator.

| Models | Trials | Solved | Expert corrections | per solved trial | Contexts | per solved trial | Judged results |
|---|---|---|---|---|---|---|---|
| large API | 288 | 280 | 206 | 0.74 | 401 | 1.43 | 285 |
| self-deployed | 288 | 72 | 325 | 4.51 | 661 | 9.18 | 405 |
| large API, low | 144 | 139 | 163 | 1.17 | 358 | 2.58 | 204 |
| large API, high | 144 | 141 | 43 | 0.30 | 43 | 0.30 | 81 |
| self-deployed, low | 144 | 38 | 198 | 5.21 | 468 | 12.32 | 244 |
| self-deployed, high | 144 | 34 | 127 | 3.74 | 193 | 5.68 | 161 |
| Claude Opus 5.5 | 72 | 72 | 38 | 0.53 | 84 | 1.17 | 55 |
| Gemini 3.8 Flash | 72 | 72 | 42 | 0.58 | 87 | 1.21 | 63 |
| Devstral | 72 | 70 | 63 | 0.90 | 121 | 1.73 | 84 |
| Mistral Large | 72 | 66 | 63 | 0.95 | 109 | 1.65 | 83 |
| PLLuM | 72 | 33 | 126 | 3.82 | 269 | 8.15 | 161 |
| Bielik | 72 | 31 | 106 | 3.42 | 183 | 5.90 | 135 |
| EuroLLM | 72 | 8 | 64 | 8.00 | 132 | 16.50 | 75 |
| ALIA | 72 | 0 | 29 | n/a | 77 | n/a | 34 |

## Trials with and without an expert correction

A trial in which no query executed gave the expert nothing to correct.

| Models | Trials with a correction | Solved without one | Failed without one | No query executed |
|---|---|---|---|---|
| large API | 151/288 | 137 | 0 | 0 |
| self-deployed | 156/288 | 29 | 103 | 103 |
| large API, low | 116/144 | 28 | 0 | 0 |
| large API, high | 35/144 | 109 | 0 | 0 |
| self-deployed, low | 95/144 | 9 | 40 | 40 |
| self-deployed, high | 61/144 | 20 | 63 | 63 |
| Claude Opus 5.5 | 33/72 | 39 | 0 | 0 |
| Gemini 3.8 Flash | 36/72 | 36 | 0 | 0 |
| Devstral | 42/72 | 30 | 0 | 0 |
| Mistral Large | 40/72 | 32 | 0 | 0 |
| PLLuM | 57/72 | 11 | 4 | 4 |
| Bielik | 48/72 | 12 | 12 | 12 |
| EuroLLM | 34/72 | 6 | 32 | 32 |
| ALIA | 17/72 | 0 | 55 | 55 |

## Solved trials by the number of expert corrections

*Automatic messages only*: solved after at least one validator or engine message and no expert correction.

| Models | None | of these, automatic messages only | At most 1 | At most 2 | At most 3 |
|---|---|---|---|---|---|
| large API | 137 | 6 | 246 | 275 | 280 |
| self-deployed | 29 | 5 | 55 | 69 | 72 |
| large API, low | 28 | 0 | 107 | 134 | 139 |
| large API, high | 109 | 6 | 139 | 141 | 141 |
| self-deployed, low | 9 | 0 | 23 | 36 | 38 |
| self-deployed, high | 20 | 5 | 32 | 33 | 34 |
| Claude Opus 5.5 | 39 | 0 | 67 | 72 | 72 |
| Gemini 3.8 Flash | 36 | 0 | 66 | 72 | 72 |
| Devstral | 30 | 5 | 56 | 67 | 70 |
| Mistral Large | 32 | 1 | 57 | 64 | 66 |
| PLLuM | 11 | 0 | 24 | 30 | 33 |
| Bielik | 12 | 5 | 23 | 31 | 31 |
| EuroLLM | 6 | 0 | 8 | 8 | 8 |
| ALIA | 0 | 0 | 0 | 0 | 0 |

## Expert corrections among all corrective messages

- large API: 206 of 228
- self-deployed: 325 of 904

## Input tokens per solved trial

Prompt tokens reported by the provider, summed over all turns. Each model has its own tokenizer, so the numbers are only roughly comparable.

| Model | Input tokens | Solved trials | Tokens per solved trial |
|---|---|---|---|
| Claude Opus 5.5 | 3,152,079 | 72 | 43,778 |
| Gemini 3.8 Flash | 2,337,230 | 72 | 32,461 |
| Devstral | 2,661,788 | 70 | 38,025 |
| Mistral Large | 2,472,865 | 66 | 37,467 |
| PLLuM | 4,252,087 | 33 | 128,851 |
| Bielik | 7,069,064 | 31 | 228,034 |
| EuroLLM | 7,722,286 | 8 | 965,285 |
| ALIA | 6,208,288 | 0 | n/a |

## Reading the numbers

- The number of corrections is not a measure of working time, which was not recorded. Judging results, writing the contexts and writing the high-context prompts also take effort and are not included.
- Fewer trials with a correction do not always mean less reliance on the expert: trials whose queries never executed received none either (most trials of ALIA). For the self-deployed models there are more such trials with the high-context prompt.
