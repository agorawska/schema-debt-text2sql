# Success by turn

- **Question:** How quickly do the models reach a correct result?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** section "Success Across Correction Turns".
- **Script:** `analysis/scripts/performance/success_by_turn.py`
- **As CSV:** [`success_by_turn.csv`](success_by_turn.csv)

## Solved trials by turn, per model

Cumulative, of 72 trials. Turn 1 is the initial response; no trial has more than seven turns.

| Model | Turn 1 | Turn 2 | Turn 3 | Turn 4 | Turn 5 | Turn 6 | Turn 7 |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 39 | 67 | 72 | 72 | 72 | 72 | 72 |
| Gemini 3.8 Flash | 36 | 66 | 72 | 72 | 72 | 72 | 72 |
| Devstral | 25 | 52 | 64 | 69 | 70 | 70 | 70 |
| Mistral Large | 31 | 53 | 63 | 66 | 66 | 66 | 66 |
| PLLuM | 11 | 24 | 29 | 31 | 32 | 33 | 33 |
| Bielik | 7 | 11 | 17 | 30 | 31 | 31 | 31 |
| EuroLLM | 6 | 6 | 8 | 8 | 8 | 8 | 8 |
| ALIA | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Solved trials by turn, per model group and prompt variant

Cumulative, of 144 trials.

| Models | Prompt | Turn 1 | Turn 2 | Turn 3 | Turn 4 | Turn 5 | Turn 6 | Turn 7 |
|---|---|---|---|---|---|---|---|---|
| large API | low | 28 | 102 | 131 | 139 | 139 | 139 | 139 |
| large API | high | 103 | 136 | 140 | 140 | 141 | 141 | 141 |
| self-deployed | low | 9 | 17 | 27 | 36 | 37 | 38 | 38 |
| self-deployed | high | 15 | 24 | 27 | 33 | 34 | 34 | 34 |

## Long conversations of the self-deployed models

- Trials that reached turn 4: 234, with 393 turns from turn 4 onward.
- Solved at turn 4 or later: 18 (Bielik 14, PLLuM 4).
