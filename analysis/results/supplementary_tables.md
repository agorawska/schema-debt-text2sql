# Supplementary tables

Tables that complement the paper. Unless noted, they cover the 576 diagnostic trials.

## Cumulative number of successful trials (out of 72) by turn k

Turn 1 is the initial response.

| Model | k=1 | k=2 | k=3 | k=4 | k>=5 |
|---|---|---|---|---|---|
| ALIA | 0 | 0 | 0 | 0 | 0 |
| Bielik | 7 | 11 | 17 | 30 | 31 |
| Devstral | 25 | 52 | 64 | 69 | 70 |
| EuroLLM | 6 | 6 | 8 | 8 | 8 |
| Mistral Large | 31 | 53 | 63 | 66 | 66 |
| PLLuM | 11 | 24 | 29 | 31 | 33 |
| Claude Opus 5.5 | 39 | 67 | 72 | 72 | 72 |
| Gemini 3.8 Flash | 36 | 66 | 72 | 72 | 72 |

## Final success by prompt variant (out of 36 trials per variant)

| Model | Low-context | High-context |
|---|---|---|
| ALIA | 0 (0.0%) | 0 (0.0%) |
| Bielik | 16 (44.4%) | 15 (41.7%) |
| Devstral | 34 (94.4%) | 36 (100.0%) |
| EuroLLM | 4 (11.1%) | 4 (11.1%) |
| Mistral Large | 33 (91.7%) | 33 (91.7%) |
| PLLuM | 18 (50.0%) | 15 (41.7%) |
| Claude Opus 5.5 | 36 (100.0%) | 36 (100.0%) |
| Gemini 3.8 Flash | 36 (100.0%) | 36 (100.0%) |

## Cumulative challenges of the three task groups (derived from the ground-truth queries)

| Challenge | Domain interpretation (E1-E4) | Data joining (M1-M4) | Misleading columns (H1-H4) |
|---|---|---|---|
| Undocumented business term | yes | yes | yes |
| Multi-hop path, bridge tables, attribute choice | - | yes | yes |
| Misleading schema element | - | (M1) | yes |
| Tables joined | 2-3 | 2-4 | 2-3 (+ subqueries) |
| Join type | equi | equi, EXISTS | equi, temporal, subquery |
| Aggregation | COUNT | SUM, AVG, ratio | COUNT(DISTINCT), AVG |

## Accepted mismatches (89 trials)

See `analysis/results/accepted_mismatches.csv` (per-trial categories) and `analysis/results/equivalence_rules.md`
(rules R1-R5 applied to all 690 adjudicated turns). Ground-truth queries: `harness/ground_truth/`.

## Bielik: validator correction

The 35 Bielik trials whose first response was rejected as an unclosed fence (fence after a leaked `</think>` on the
same line) were continued from turn 1 after the validator fix. Reported Bielik results come from these
continuations. Outcome: 27 -> 31 successes (5 failures became successes, 1 success became a failure). All repaired
trials, with the turn they were continued from and their outcome before and after, are listed in
`analysis/results/repairs.csv`.

## Control queries (C1-C4)

Four debt-free queries run under the same protocol (same full DDL, system prompt, endpoints, validator, error
budget; low and high variants, three repetitions). Successful trials per query (of 6), total and first-attempt
successes (of 24). Ground truth: `harness/ground_truth/C1.sql`-`C4.sql`; prompts in `harness/tasks.json`.

| Model | C1 | C2 | C3 | C4 | Total | First attempt |
|---|---|---|---|---|---|---|
| ALIA | 6 | 6 | 6 | 5 | 23 | 21 |
| Bielik | 6 | 6 | 6 | 6 | 24 | 10 |
| Devstral | 6 | 6 | 6 | 6 | 24 | 24 |
| EuroLLM | 6 | 6 | 0 | 6 | 18 | 15 |
| Mistral Large | 6 | 6 | 6 | 6 | 24 | 24 |
| PLLuM | 6 | 6 | 6 | 6 | 24 | 21 |
| Claude Opus 5.5 | 6 | 6 | 6 | 6 | 24 | 23 |
| Gemini 3.8 Flash | 6 | 6 | 6 | 6 | 24 | 24 |
| **All** | | | | | **185/192** | **162/192** |

- 242 turns: 17 validator rejections (Bielik 14, EuroLLM 2, Claude 1), 20 engine errors, 205 executed queries.
- Accepted despite a mismatch: 6 (ALIA and PLLuM, C4_low: category identifier instead of its name).
- Contexts used: CTX-009 (6) and CTX-014 (12), all for EuroLLM in C3.
- ALIA C4_high r3 failed on the syntactic budget after referring to a non-existent alias and column.
- A first version of the high-context prompts named tables and columns; its 96 trials were excluded (not published)
  and the high variant was rerun with prompts that, as in E-H, contain no schema identifiers.
- Corpus with the control queries: 768 trials, 1,950 model turns. All analyses in the paper other than this table
  use the 576 diagnostic trials (scripts in `analysis/scripts/` read only `logs/badanie_[EMH]*`).
