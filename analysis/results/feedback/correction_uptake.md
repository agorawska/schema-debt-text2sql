# Correction uptake

- **Question:** Do the models follow the corrections of the expert?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the paragraph on correction uptake in section "Quantitative Error Analysis".
- **Script:** `analysis/scripts/feedback/correction_uptake.py`
- **As CSV:** [`correction_uptake.csv`](correction_uptake.csv), [`correction_uptake__bounds.csv`](correction_uptake__bounds.csv), [`correction_uptake__simple_filters.csv`](correction_uptake__simple_filters.csv)

## Definition

Each use of a feedback context is judged by the next response:

- **taken up**: the trial was solved, or a changed query executed and the same context was not needed again;
- **same context needed again**: the query executed, but the evaluator had to select the same context again;
- **query resent unchanged**: the incorrect query was resent, and the evaluator selected other contexts (usually CTX-014,
  "the query is unchanged");
- **next query not executable**: rejected by the validator or failed in the engine. This counts as not taken up, even if
  the query contains the requested condition (see the bounds below).

Uses followed by the last, uncorrected response of a trial cannot be judged and are left out.

## Uptake by model group and error family

| Models | Family | Uses | taken up | same context needed again | query resent unchanged | next query not executable |
|---|---|---|---|---|---|---|
| large API | business filter | 226 | 220 (97%) | 0 (0%) | 0 (0%) | 6 (3%) |
| large API | business term | 55 | 48 (87%) | 4 (7%) | 0 (0%) | 3 (5%) |
| large API | misleading element | 86 | 62 (72%) | 16 (19%) | 1 (1%) | 7 (8%) |
| large API | relational path | 13 | 10 (77%) | 2 (15%) | 1 (8%) | 0 (0%) |
| large API | aggregation (wrong result) | 12 | 11 (92%) | 1 (8%) | 0 (0%) | 0 (0%) |
| large API | repeated query | 1 | 1 (100%) | 0 (0%) | 0 (0%) | 0 (0%) |
| large API | all | 393 | 352 (90%) | 23 (6%) | 2 (1%) | 16 (4%) |
| self-deployed | business filter | 244 | 124 (51%) | 14 (6%) | 4 (2%) | 102 (42%) |
| self-deployed | business term | 129 | 27 (21%) | 45 (35%) | 8 (6%) | 49 (38%) |
| self-deployed | misleading element | 95 | 15 (16%) | 20 (21%) | 11 (12%) | 49 (52%) |
| self-deployed | relational path | 57 | 4 (7%) | 20 (35%) | 10 (18%) | 23 (40%) |
| self-deployed | aggregation (wrong result) | 41 | 15 (37%) | 12 (29%) | 1 (2%) | 13 (32%) |
| self-deployed | repeated query | 18 | 2 (11%) | 7 (39%) | 0 (0%) | 9 (50%) |
| self-deployed | all | 584 | 187 (32%) | 118 (20%) | 34 (6%) | 245 (42%) |

## Bounds by model

Lower bound: uptake as defined above. Upper bound: as if every non-executable next query had followed the correction. Last column: only uses after which the next query executed.

| Models | Uses | Taken up | Next query not executable | Lower bound | Upper bound | Taken up, if the next query executed |
|---|---|---|---|---|---|---|
| large API | 393 | 352 | 16 | 90% | 94% | 352/377 (93%) |
| self-deployed | 584 | 187 | 245 | 32% | 74% | 187/339 (55%) |
| Claude Opus 5.5 | 84 | 83 | 0 | 99% | 99% | 83/84 (99%) |
| Gemini 3.8 Flash | 87 | 86 | 0 | 99% | 99% | 86/87 (99%) |
| Devstral | 119 | 97 | 12 | 82% | 92% | 97/107 (91%) |
| Mistral Large | 103 | 86 | 4 | 83% | 87% | 86/99 (87%) |
| PLLuM | 238 | 99 | 79 | 42% | 75% | 99/159 (62%) |
| Bielik | 159 | 52 | 51 | 33% | 65% | 52/108 (48%) |
| EuroLLM | 116 | 29 | 62 | 25% | 78% | 29/54 (54%) |
| ALIA | 71 | 7 | 53 | 10% | 85% | 7/18 (39%) |

Confidence intervals: `../robustness/results_without_repairs.md`.

## Checks

- large API: 16 uses were followed by a non-executable response (6 distinct responses), 16 of them with an invalid schema reference.
- self-deployed: 245 uses were followed by a non-executable response (107 distinct responses), 216 of them with an invalid schema reference.
- large API: 8 uses cannot be judged; in 1 of them the last query was the previous one unchanged. Counting these as not taken up: 352/394 (89%).
- self-deployed: 77 uses cannot be judged; in 39 of them the last query was the previous one unchanged. Counting these as not taken up: 187/623 (30%).
- Without CTX-029 and CTX-061, whose wording can be misread: large API 340/381 (89%); self-deployed 184/563 (33%).

## Simple filters: did non-executable queries at least try to follow the correction?

Uses of four contexts followed by a non-executable response.

- The four contexts were chosen after the runs, because each asks for one condition that can be recognized in the SQL.
- Detection by regular expressions (`FILTERS` in the script). *Tried* means that the new query contains more matching
  conditions than the corrected one.
- It is an attempt, not a correct condition: it also counts if the condition refers to the wrong table, e.g.
  `t.user_active = 1` with `t` = `teachers` (E4_low EuroLLM r3, turn 2), although the column belongs to `users`.

| Context | Requested condition | large API: tried | self-deployed: tried |
|---|---|---|---|
| CTX-004 | active project | 2/2 | 14/15 |
| CTX-005 | completed project | 0/0 | 4/8 |
| CTX-007 | project of type 'project' | 2/2 | 19/19 |
| CTX-011 | active user | 2/2 | 18/23 |
| all |  | 6/6 | 55/65 |

Attempts that failed on an invalid schema reference: large API 6 of 6; self-deployed 52 of 55. Every case is listed in `correction_uptake__simple_filters.csv`.
