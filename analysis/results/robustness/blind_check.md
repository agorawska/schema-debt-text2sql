# Blind check of the reference queries and the accepted results

- **Question:** Does a second person, who does not see the model, agree with the reference queries and with the results that the evaluator accepted?
- **Data:** the 12 reference queries of the diagnostic tasks and all 89 accepted results (71 large API, 18 self-deployed); materials in `blind_review/accepted_results/`.
- **In the paper:** "checked all reference queries and all 89 accepted results" in "Robustness of the results".
- **Script:** `analysis/scripts/robustness/blind_check.py`
- **As CSV:** [`blind_check.csv`](blind_check.csv)

## Agreement

| Checked by the first author | Number | Agreed | Disagreed |
|---|---|---|---|
| reference queries | 12 | 12 | 0 |
| accepted results | 89 | 89 | 0 |

## Why the accepted results differ from the reference

Reason given by the first author, by task:

| Reason | E1 | E2 | E3 | E4 | M2 | M3 | M4 | H4 | All |
|---|---|---|---|---|---|---|---|---|---|
| groups encoded differently | 0 | 1 | 13 | 6 | 2 | 9 | 20 | 0 | 51 |
| additional groups with zero or NULL measures | 6 | 9 | 0 | 0 | 0 | 9 | 0 | 0 | 24 |
| additional group with a NULL key | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| same values in one row instead of several | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 7 |
| H4 without the project with identical timestamps | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 3 |
| other | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Comments on the reference queries

Both conditions are among those that do not change the result (`redundant_predicates.md`).

- E2: Redundant filter: only projects of type project have partners
- H1: Project completion filter is already implied by the join on the edition dates.

## Limits

- The check reported in the paper left no record of the single items. These judgments were written down afterwards, for the published items.
- The first author chose the reasons from the given list, before seeing the categories of `accepted_results.md`; the two agree for all items.
- The items show the results of the synthetic database.
- Only accepted results were checked; for the rejected ones see `equivalence_rules.md`.
- The first author is an author of the paper, not an independent expert.
