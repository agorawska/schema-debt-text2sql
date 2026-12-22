# Success by task

- **Question:** Which tasks are difficult, at once and with feedback?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the figure "Successful trials per task" and section "Success by Task Complexity".
- **Script:** `analysis/scripts/performance/success_by_task.py`
- **As CSV:** [`success_by_task.csv`](success_by_task.csv)

## Solved trials per model and task

Of 6 trials: two prompt variants, three repetitions.

| Model | E1 | E2 | E3 | E4 | M1 | M2 | M3 | M4 | H1 | H2 | H3 | H4 | All (72) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 72 |
| Gemini 3.8 Flash | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 72 |
| Devstral | 6 | 6 | 6 | 6 | 5 | 6 | 6 | 6 | 6 | 6 | 6 | 5 | 70 |
| Mistral Large | 6 | 6 | 6 | 6 | 0 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 66 |
| PLLuM | 6 | 6 | 3 | 3 | 0 | 2 | 6 | 0 | 2 | 0 | 5 | 0 | 33 |
| Bielik | 6 | 3 | 3 | 6 | 0 | 4 | 5 | 0 | 0 | 1 | 1 | 2 | 31 |
| EuroLLM | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 8 |
| ALIA | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## All models together

| Trials | E1 | E2 | E3 | E4 | M1 | M2 | M3 | M4 | H1 | H2 | H3 | H4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Solved by the first response (of 48) | 31 | 11 | 3 | 9 | 0 | 12 | 34 | 11 | 3 | 12 | 18 | 11 |
| Solved in the end (of 48) | 42 | 33 | 30 | 33 | 17 | 30 | 35 | 24 | 26 | 25 | 32 | 25 |
| Solved in the end, large API (of 24) | 24 | 24 | 24 | 24 | 17 | 24 | 24 | 24 | 24 | 24 | 24 | 23 |
| Solved in the end, self-deployed (of 24) | 18 | 9 | 6 | 9 | 0 | 6 | 11 | 0 | 2 | 1 | 8 | 2 |

## First responses that solved the task, by prompt variant

Of 12 trials per cell.

| Models | Prompt | E1 | E2 | E3 | E4 | M1 | M2 | M3 | M4 | H1 | H2 | H3 | H4 | All (144) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| large API | low | 10 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 6 | 0 | 28 |
| large API | high | 12 | 11 | 3 | 9 | 0 | 12 | 11 | 11 | 3 | 12 | 10 | 9 | 103 |
| self-deployed | low | 3 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 9 |
| self-deployed | high | 6 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 2 | 2 | 15 |

## By difficulty group

| Tasks | Solved by the first response (of 192) | Solved, large API (of 96) | Solved, self-deployed (of 96) |
|---|---|---|---|
| E1-E4 (easy) | 54 | 96 | 42 |
| M1-M4 (medium) | 57 | 89 | 17 |
| H1-H4 (hard) | 44 | 95 | 13 |

## Tasks that no model solved at once with the low-context prompt

- 9 of 12: E2, E3, E4, M1, M2, M4, H1, H2, H4. The large API models solved 103 of these 108 trials after feedback.
