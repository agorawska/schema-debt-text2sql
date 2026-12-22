# Consistency of context selection

- **Question:** Did the evaluator, who saw which model was judged, treat the models alike?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the discussion of the evaluator's choices under "Feedback" in section "Threats to Validity".
- **Script:** `analysis/scripts/feedback/context_selection_consistency.py`
- **As CSV:** [`context_selection_consistency__different_choices.csv`](context_selection_consistency__different_choices.csv)

Based on 531 corrections (executed, incorrect responses answered with contexts).

## Same query after the same earlier contexts

| Pair of trials | Pairs | Same contexts selected |
|---|---|---|
| same model | 159 | 142/159 (89%) |
| same group | 10 | 10/10 (100%) |
| other group | 6 | 6/6 (100%) |

Situations shared by at least two trials: 76 (large API models only 31, self-deployed only 44, both groups 1). The 17 pairs with different contexts are listed in `context_selection_consistency__different_choices.csv`.

## Overlap of the contexts selected for a configuration

For every pair of trials with the same task and prompt variant: Jaccard similarity of the sets of contexts (or of their error families) selected in the two trials. CTX-014 and trials without a correction are left out.

| Pair of trials | Pairs | Mean similarity of the contexts | Mean similarity of the families |
|---|---|---|---|
| same model | 281 | 0.84 | 0.88 |
| same group | 1007 | 0.67 | 0.73 |
| other group | 1175 | 0.55 | 0.64 |

Exact permutation test:

- contexts: similarity within minus across the two groups = 0.119; 1 of the 35 splits of the eight models into two groups of four give at least this value (p = 0.03)
- families: similarity within minus across the two groups = 0.083; 1 of the 35 splits of the eight models into two groups of four give at least this value (p = 0.03)
- Trials with at least one correction: 307 of 576 (large API 151, self-deployed 156).

By task (pairs of different models):

| Task | Same group | Other group | Contexts used in both groups | Contexts used in either |
|---|---|---|---|---|
| E1 | 0.33 | 0.50 | 2 | 4 |
| E2 | 0.69 | 0.56 | 5 | 9 |
| E3 | 0.66 | 0.58 | 3 | 5 |
| E4 | 0.69 | 0.70 | 2 | 4 |
| M1 | 0.91 | 0.73 | 4 | 7 |
| M2 | 0.65 | 0.71 | 3 | 8 |
| M3 | 0.51 | 0.00 | 0 | 7 |
| M4 | 0.84 | 0.31 | 4 | 9 |
| H1 | 0.67 | 0.50 | 6 | 16 |
| H2 | 0.52 | 0.37 | 3 | 8 |
| H3 | 0.52 | 0.58 | 3 | 5 |
| H4 | 0.55 | 0.47 | 5 | 14 |

## Unchanged queries

Corrections of a query identical to the previous executed one. CTX-014 tells the model that the query is unchanged.

| Models | Corrections | CTX-014 alone | CTX-014 and others | Substantive contexts only |
|---|---|---|---|---|
| large API | 11 | 2 | 0 | 9 |
| self-deployed | 52 | 41 | 0 | 11 |

Corrections without CTX-014:

- E2_high Bielik r1 turn 4: CTX-013, CTX-041
- E2_high Bielik r1 turn 6: CTX-013, CTX-041
- E2_high Bielik r3 turn 2: CTX-013, CTX-041
- E2_low Devstral r2 turn 3: CTX-009 (solved in the next turn)
- E2_low EuroLLM r1 turn 5: CTX-013
- E3_high PLLuM r1 turn 3: CTX-010
- E3_low PLLuM r1 turn 6: CTX-010
- E3_low PLLuM r3 turn 6: CTX-010
- H3_high EuroLLM r1 turn 4: CTX-012
- H4_low Bielik r2 turn 3: CTX-025
- M1_high Devstral r2 turn 4: CTX-026 (solved in the next turn)
- M1_high Mistral Large r1 turn 2: CTX-026
- M1_high Mistral Large r2 turn 2: CTX-026
- M1_high Mistral Large r2 turn 3: CTX-026
- M1_high Mistral Large r3 turn 2: CTX-026
- M1_high Mistral Large r3 turn 3: CTX-026
- M1_low Devstral r2 turn 4: CTX-026
- M1_low Mistral Large r1 turn 3: CTX-026
- M2_high EuroLLM r1 turn 5: CTX-009, CTX-029
- M3_high ALIA r3 turn 3: CTX-050

CTX-014 selected although the canonical query differed from the previous executed one: 0.

## CTX-028 in task M4

The context on the acceptance of supervisors should be given only once the query uses the table `projects_keepers`. Uses of CTX-028:

- M4_high PLLuM r1 turn 3: query uses `projects_keepers`
- M4_high PLLuM r2 turn 3: query uses `projects_keepers`
- M4_low Claude Opus 5.5 r1 turn 1: query uses `projects_keepers`, solved in the next turn
- M4_low Claude Opus 5.5 r2 turn 1: query uses `projects_keepers`, solved in the next turn
- M4_low Claude Opus 5.5 r3 turn 1: query uses `projects_keepers`, solved in the next turn
- M4_low Devstral r1 turn 3: query uses `projects_keepers`, solved in the next turn
- M4_low Devstral r2 turn 2: query uses `projects_keepers`, solved in the next turn
- M4_low Devstral r3 turn 2: query does not use `projects_keepers` (mentor column), so the context came too early, solved in the next turn
- M4_low Gemini 3.8 Flash r1 turn 1: query uses `projects_keepers`, solved in the next turn
- M4_low Gemini 3.8 Flash r2 turn 1: query uses `projects_keepers`, solved in the next turn
- M4_low Gemini 3.8 Flash r3 turn 1: query uses `projects_keepers`, solved in the next turn
- M4_low Mistral Large r1 turn 1: query uses `projects_keepers`, solved in the next turn
- M4_low Mistral Large r2 turn 2: query uses `projects_keepers`, solved in the next turn
- M4_low Mistral Large r3 turn 2: query uses `projects_keepers`, solved in the next turn

Corrections after CTX-032 whose query still used the mentor column:

- M4_low Bielik r1 turn 5: CTX-032, CTX-039
- M4_low Bielik r1 turn 6: CTX-014
- M4_low Bielik r2 turn 3: CTX-009, CTX-031, CTX-032
- M4_low Bielik r2 turn 4: CTX-032, CTX-039
- M4_low Devstral r3 turn 2: CTX-028
- M4_low PLLuM r1 turn 2: CTX-031, CTX-032, CTX-039
- M4_low PLLuM r1 turn 3: CTX-031, CTX-032, CTX-039
- M4_low PLLuM r2 turn 2: CTX-031, CTX-032, CTX-039
- M4_low PLLuM r2 turn 3: CTX-032, CTX-039
- M4_low PLLuM r3 turn 2: CTX-031, CTX-032, CTX-039
- M4_low PLLuM r3 turn 3: CTX-031, CTX-032, CTX-039

## Amount of help per correction

New contexts: not selected earlier in the trial.

| Models | Corrections | Number | Contexts per correction | New contexts per correction | CTX-014 alone | Turn of the first correction |
|---|---|---|---|---|---|---|
| large API | all corrections | 206 | 1.95 | 1.82 | 2/206 (1%) | 1.05 |
| large API | without CTX-014 alone | 204 | 1.96 | 1.83 | 0/204 (0%) |  |
| self-deployed | all corrections | 325 | 2.03 | 1.51 | 41/325 (13%) | 1.65 |
| self-deployed | without CTX-014 alone | 284 | 2.18 | 1.61 | 0/284 (0%) |  |

Mean over the 17 configurations in which both groups received corrections:

| Models | Contexts per correction | New contexts per correction | CTX-014 alone |
|---|---|---|---|
| large API | 1.78 | 1.69 | 1% |
| self-deployed | 2.09 | 1.60 | 10% |
