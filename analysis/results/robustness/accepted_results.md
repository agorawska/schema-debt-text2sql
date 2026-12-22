# Results accepted by the evaluator

- **Question:** Which answers count as correct although they matched no reference automatically, and why?
- **Data:** the 89 solved diagnostic trials whose final result was accepted by the evaluator.
- **In the paper:** the 89 accepted results in section "Conversational Evaluation Framework" and the count of automatic matches in "Robustness of the results".
- **Script:** `analysis/scripts/robustness/accepted_results.py`
- **As CSV:** [`accepted_results.csv`](accepted_results.csv)

## By reason and model

Each result is compared with the result of the reference query, not with the accepted alternatives.

| Reason | Claude Opus 5.5 | Gemini 3.8 Flash | Devstral | Mistral Large | PLLuM | Bielik | EuroLLM | ALIA | All |
|---|---|---|---|---|---|---|---|---|---|
| groups encoded differently (e.g. names instead of codes) | 6 | 11 | 9 | 7 | 11 | 7 | 0 | 0 | 51 |
| additional groups with zero or NULL measures | 6 | 9 | 5 | 4 | 0 | 0 | 0 | 0 | 24 |
| additional group with a NULL key | 2 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 4 |
| same values in one row instead of several | 3 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 7 |
| H4 without the project with identical timestamps (a data error the reference keeps) | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | 3 |
| all | 17 | 21 | 19 | 14 | 11 | 7 | 0 | 0 | 89 |

## Solved trials without these judgments

Trials of 72 whose final result matched a reference automatically.

| Claude Opus 5.5 | Gemini 3.8 Flash | Devstral | Mistral Large | PLLuM | Bielik | EuroLLM | ALIA |
|---|---|---|---|---|---|---|---|
| 55 | 51 | 51 | 52 | 22 | 24 | 8 | 0 |

## By reason and task

| Reason | E1 | E2 | E3 | E4 | M1 | M2 | M3 | M4 | H1 | H2 | H3 | H4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| groups encoded differently (e.g. names instead of codes) | 0 | 1 | 13 | 6 | 0 | 2 | 9 | 20 | 0 | 0 | 0 | 0 |
| additional groups with zero or NULL measures | 6 | 9 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| additional group with a NULL key | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| same values in one row instead of several | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| H4 without the project with identical timestamps (a data error the reference keeps) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |

## Checks of these judgments

- The first author, blinded to the model, agreed with all of them: `blind_check.md`.
- Explicit rules reproduce all but one: `equivalence_rules.md`.
- Every accepted result is listed in `accepted_results.csv`, with its number of rows and that of the reference query on the
  synthetic database.
