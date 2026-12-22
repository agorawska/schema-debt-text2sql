# Consistency across repetitions

- **Question:** Do the three repetitions of a configuration lead to the same outcome?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** section "Behavioral Consistency and Conversational Correction".
- **Script:** `analysis/scripts/performance/consistency_across_repetitions.py`
- **As CSV:** [`consistency_across_repetitions.csv`](consistency_across_repetitions.csv)

## Configurations in which all three repetitions agree

Of 24 configurations (task and prompt variant) per model. The error families are compared only in configurations in which at least one first response failed.

| Model | Same first-attempt outcome | Same final outcome | Same number of turns | Same error families in the first response | of configurations with a failed first response |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 22 | 24 | 20 | 6 | 12 |
| Gemini 3.8 Flash | 22 | 24 | 19 | 10 | 13 |
| Devstral | 21 | 22 | 10 | 10 | 17 |
| Mistral Large | 20 | 24 | 14 | 6 | 16 |
| PLLuM | 23 | 18 | 11 | 16 | 21 |
| Bielik | 22 | 15 | 3 | 9 | 23 |
| EuroLLM | 24 | 22 | 13 | 13 | 22 |
| ALIA | 24 | 24 | 21 | 22 | 24 |
| All models (192) | 178 | 173 | 111 | 92 | 148 |
