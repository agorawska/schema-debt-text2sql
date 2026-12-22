# Equivalence rules

- **Question:** Can the evaluator's judgments be reproduced by explicit rules?
- **Data:** the 690 executed results of the 576 diagnostic trials that matched no reference automatically.
- **In the paper:** "Explicit equivalence rules (see repository)" in "Robustness of the results".
- **Script:** `analysis/scripts/robustness/equivalence_rules.py`
- **As CSV:** [`equivalence_rules.csv`](equivalence_rules.csv)

## Agreement with the evaluator

| Evaluator | A rule accepts the result | No rule accepts it |
|---|---|---|
| accepted | 88 | 1 |
| rejected | 0 | 601 |

263 further results matched a reference automatically and were not judged.

## Rules

The first rule that applies to a result; R2 and R3 can be combined with R1. Exact definitions are in the script.

| Rule | Accepts | Accepted by the evaluator | Rejected by the evaluator |
|---|---|---|---|
| R1 | groups labeled differently (names instead of codes, or codes instead of names) | 59 | 0 |
| R2 | groups with only zero or NULL measures added or omitted | 15 | 0 |
| R3 | additional group with a NULL key | 4 | 0 |
| R4 | same values in one row instead of several, or the reverse | 7 | 0 |
| R5 | a single number that differs by at most 0.1% | 3 | 0 |

## Disagreements

| Trial | Turn | Evaluator | Rules | Log |
|---|---|---|---|---|
| E2_low Mistral Large r1 | 3 | accepted | none | badanie_E2_low_mistral-large_r1_20261117T221107Z_660a6944 |
