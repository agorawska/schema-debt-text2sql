# Configuration- and task-level tests

## European model vs. reference, final EX, sign test over units

Both references solved every trial, so the comparison with either reference is identical. A unit counts against the European model if its success share is lower than the reference's. Holm correction over the six European models.

### Unit: config (n = 24)

| Model | units worse | units better | sign-test p | Holm p |
|---|---|---|---|---|
| Mistral Large | 2 | 0 | 0.5 | 1 |
| Devstral | 2 | 0 | 0.5 | 1 |
| PLLuM | 16 | 0 | 3.05e-05 | 9.16e-05 |
| Bielik | 18 | 0 | 7.63e-06 | 3.05e-05 |
| EuroLLM | 22 | 0 | 4.77e-07 | 2.38e-06 |
| ALIA | 24 | 0 | 1.19e-07 | 7.15e-07 |

### Unit: task (n = 12)

| Model | units worse | units better | sign-test p | Holm p |
|---|---|---|---|---|
| Mistral Large | 1 | 0 | 1 | 1 |
| Devstral | 2 | 0 | 0.5 | 1 |
| PLLuM | 9 | 0 | 0.00391 | 0.0117 |
| Bielik | 10 | 0 | 0.00195 | 0.00781 |
| EuroLLM | 11 | 0 | 0.000977 | 0.00488 |
| ALIA | 12 | 0 | 0.000488 | 0.00293 |

## High- vs. low-context prompt, initial EX, sign test

Paired units: (model, task); value = share of the three repetitions solved at turn 1. Also pooled to tasks within a group (12 units).

| Group | Unit | high better | low better | p |
|---|---|---|---|---|
| large API | model x task | 30 | 1 | 2.98e-08 |
| large API | task | 10 | 1 | 0.0117 |
| self-hosted | model x task | 3 | 1 | 0.625 |
| self-hosted | task | 3 | 1 | 0.625 |
| all | model x task | 33 | 2 | 3.67e-08 |
| all | task | 10 | 1 | 0.0117 |

## Debt-exposure score vs. first-attempt success

| Task | E1 | E2 | E3 | E4 | M1 | M2 | M3 | M4 | H1 | H2 | H3 | H4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Debt score | 1 | 1 | 1 | 1 | 3 | 1 | 1 | 1 | 3 | 3 | 3 | 2 |
| First attempt (of 48) | 31 | 11 | 3 | 9 | 0 | 12 | 34 | 11 | 3 | 12 | 18 | 11 |

Spearman rho = -0.23, permutation p = 0.472 (100,000 permutations).

Group label (E=0, M=1, H=2) vs. first attempt: rho = 0.10, p = 0.757.

## References to distractor tables in model queries

| Model | queries | with legacy table | with empty table | with superseded table |
|---|---|---|---|---|
| Mistral Large | 141 | 0 (0 trials) | 0 (0 trials) | 0 (0 trials) |
| Devstral | 144 | 1 (1 trials) | 0 (0 trials) | 0 (0 trials) |
| PLLuM | 276 | 2 (1 trials) | 0 (0 trials) | 0 (0 trials) |
| Bielik | 255 | 0 (0 trials) | 0 (0 trials) | 0 (0 trials) |
| EuroLLM | 310 | 38 (11 trials) | 0 (0 trials) | 0 (0 trials) |
| ALIA | 307 | 4 (1 trials) | 0 (0 trials) | 0 (0 trials) |
| Claude Opus 5.5 | 110 | 0 (0 trials) | 0 (0 trials) | 0 (0 trials) |
| Gemini 3.8 Flash | 114 | 0 (0 trials) | 1 (1 trials) | 0 (0 trials) |

Tables referenced: legacy:projects_history (43), legacy:projects_history_members (3), legacy:projects_members_points (1), empty:project_leader (1)

## Bielik: validator rejections

| Rejection | responses | first responses | fence directly after </think> |
|---|---|---|---|
| several SQL blocks | 41 | 31 | 23 |
| no SQL (text only) | 7 | 3 | 0 |
| one block with alternative queries | 1 | 1 | 1 |
| total | 49 | 35 | 24 |

The validator accepts an opening fence placed directly after the stray </think> tag; responses that are still rejected contain further SQL blocks (in 33 of 41 cases alongside a leaked reasoning trace), alternative queries or no SQL. No response in the logs is rejected for an unclosed fence.

## Business-filter turns by prompt variant

- large API: low 119, high 0
- self-hosted: low 116, high 36
