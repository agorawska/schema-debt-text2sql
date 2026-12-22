# Format rejections of Bielik

- **Question:** Why did the validator reject responses of Bielik, and how much could that matter?
- **Data:** 72 diagnostic trials of Bielik.
- **In the paper:** the paragraph on the answer format in section "Valid SQL Rate and Syntactic Adherence", and the row "Code fence not recognized" of the table of continued trials.
- **Script:** `analysis/scripts/errors/bielik_format_rejections.py`
- **As CSV:** [`bielik_format_rejections.csv`](bielik_format_rejections.csv)

## Rejected responses

| Reason | Responses | of these, first responses | of these, code fence directly after `</think>` |
|---|---|---|---|
| several SQL blocks | 41 | 31 | 23 |
| no SQL (text only) | 7 | 3 | 0 |
| one block with alternative queries | 1 | 1 | 1 |
| all | 49 | 35 | 24 |

The validator accepts a code fence placed directly after the stray `</think>` tag. Responses that are still rejected contain further SQL blocks (in 33 of 41 cases next to a leaked reasoning trace), alternative queries or no SQL. No response is rejected for an unclosed fence.

## First responses

- With a closing `</think>` tag: 70 of 72 (later responses: 4 of 225).
- Rejected: 35.
- Rejected for several SQL blocks: 31; all blocks contain the same query in 19 of them.

## Correction of the validator during the study

An earlier version of the validator did not recognize a code fence on the same line as the leaked `</think>` tag and
rejected 35 first responses as an unclosed fence. These trials were continued from the first response after the fix, and
all reported results come from the continuations: 5 failures became successes and 1 success became a failure, so the
solved trials rose from 27 to 31. Every continued trial is listed in `analysis/data/repairs.csv`; the results with the
original versions are in `analysis/results/robustness/results_without_repairs.md`.

That the endpoint used the published chat template was checked by hand: `bielik_template_check.md`, which also derives the
upper bound of 49 solved trials.
