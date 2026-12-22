# Repeated queries and corrections

- **Question:** How often do the models resend the same query, and how often must the expert repeat a correction?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the last paragraph of section "Qualitative Analysis of Failure Modes".
- **Script:** `analysis/scripts/feedback/repeated_queries.py`
- **As CSV:** [`repeated_queries.csv`](repeated_queries.csv)

## By model

*Resent*: a response with exactly the SQL of the previous response, whether or not it executed. *Run*: a series of identical queries in consecutive responses. *Correction repeated*: the same context was selected twice in the trial. As in the paper, CTX-014 is left out, because it only says that the query is unchanged; the last column includes it.

| Model | Resent queries | of these, after an engine error | Runs | Runs until the end of the trial | Trials in which a correction was repeated | with CTX-014 counted |
|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 0 | 0 | 0 | 0 | 1 | 1 |
| Gemini 3.8 Flash | 0 | 0 | 0 | 0 | 1 | 1 |
| Devstral | 0 | 0 | 0 | 0 | 11 | 11 |
| Mistral Large | 9 | 0 | 6 | 1 | 6 | 6 |
| PLLuM | 42 | 16 | 25 | 19 | 31 | 33 |
| Bielik | 64 | 24 | 36 | 28 | 22 | 29 |
| EuroLLM | 58 | 54 | 31 | 28 | 16 | 16 |
| ALIA | 87 | 76 | 49 | 42 | 6 | 6 |
| all large API | 9 | 0 | 6 | 1 | 19 | 19 |
| all self-deployed | 251 | 170 | 141 | 117 | 75 | 84 |

- Trials in which a correction was repeated after an intervening correction without it: 7.
- The error family *repeated query* (`../errors/error_families.md`) counts a resent query only if it executed and the evaluator answered with CTX-014.
