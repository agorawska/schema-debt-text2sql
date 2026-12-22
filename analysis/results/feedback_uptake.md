# Uptake of expert corrections

Next turn after each selected context: applied / same context again / incorrect query resent unchanged / not executable.

| Family | Strong: applied | Strong: repeated | Strong: unchanged | Strong: regressed | Weak: applied | Weak: repeated | Weak: unchanged | Weak: regressed |
|---|---|---|---|---|---|---|---|---|
| BIZ_FILTER | 220/226 (97%) | 0/226 (0%) | 0/226 (0%) | 6/226 (3%) | 124/244 (51%) | 14/244 (6%) | 4/244 (2%) | 102/244 (42%) |
| BIZ_TERM | 48/55 (87%) | 4/55 (7%) | 0/55 (0%) | 3/55 (5%) | 27/129 (21%) | 45/129 (35%) | 8/129 (6%) | 49/129 (38%) |
| MISLEAD | 62/86 (72%) | 16/86 (19%) | 1/86 (1%) | 7/86 (8%) | 15/95 (16%) | 20/95 (21%) | 11/95 (12%) | 49/95 (52%) |
| REL | 10/13 (77%) | 2/13 (15%) | 1/13 (8%) | 0/13 (0%) | 4/57 (7%) | 20/57 (35%) | 10/57 (18%) | 23/57 (40%) |
| AGG | 11/12 (92%) | 1/12 (8%) | 0/12 (0%) | 0/12 (0%) | 15/41 (37%) | 12/41 (29%) | 1/41 (2%) | 13/41 (32%) |
| GEN | 1/1 (100%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 2/18 (11%) | 7/18 (39%) | 0/18 (0%) | 9/18 (50%) |
| ALL | 352/393 (90%) | 23/393 (6%) | 2/393 (1%) | 16/393 (4%) | 187/584 (32%) | 118/584 (20%) | 34/584 (6%) | 245/584 (42%) |

Unassessable uses (next response was the final, uncorrected one; excluded above): strong 8; weak 77
Of these, the final query was the previous one unchanged: strong 1; weak 39. Counting them as not applied: strong 352/394 (89%); weak 187/623 (30%).

Applied without CTX-029, CTX-061 (ambiguous wording): strong 340/381 (89%); weak 184/563 (33%)


## Context uses by prompt variant

| Group | low | high |
|---|---|---|
| strong | 358 | 43 |
| weak | 468 | 193 |

Contexts used only for strong models: 6; only for weak models: 30; for both: 27.

## Uptake per context

| Context | Family | Group | Uses | Applied |
|---|---|---|---|---|
| CTX-001 | BIZ_TERM | strong | 10 | 10 |
| CTX-001 | BIZ_TERM | weak | 15 | 2 |
| CTX-002 | MISLEAD | strong | 21 | 21 |
| CTX-002 | MISLEAD | weak | 19 | 4 |
| CTX-003 | BIZ_TERM | weak | 5 | 2 |
| CTX-004 | BIZ_FILTER | strong | 71 | 69 |
| CTX-004 | BIZ_FILTER | weak | 48 | 33 |
| CTX-005 | BIZ_FILTER | weak | 17 | 9 |
| CTX-006 | BIZ_FILTER | strong | 1 | 1 |
| CTX-006 | BIZ_FILTER | weak | 5 | 3 |
| CTX-007 | BIZ_FILTER | strong | 74 | 72 |
| CTX-007 | BIZ_FILTER | weak | 54 | 35 |
| CTX-008 | MISLEAD | strong | 1 | 1 |
| CTX-008 | MISLEAD | weak | 5 | 3 |
| CTX-009 | REL | strong | 11 | 8 |
| CTX-009 | REL | weak | 26 | 1 |
| CTX-010 | BIZ_TERM | strong | 16 | 15 |
| CTX-010 | BIZ_TERM | weak | 31 | 6 |
| CTX-011 | BIZ_FILTER | strong | 42 | 40 |
| CTX-011 | BIZ_FILTER | weak | 45 | 22 |
| CTX-012 | MISLEAD | strong | 12 | 10 |
| CTX-012 | MISLEAD | weak | 24 | 1 |
| CTX-013 | BIZ_FILTER | strong | 12 | 12 |
| CTX-013 | BIZ_FILTER | weak | 17 | 6 |
| CTX-014 | GEN | strong | 1 | 1 |
| CTX-014 | GEN | weak | 18 | 2 |
| CTX-015 | BIZ_FILTER | strong | 2 | 2 |
| CTX-015 | BIZ_FILTER | weak | 5 | 2 |
| CTX-016 | MISLEAD | strong | 2 | 2 |
| CTX-016 | MISLEAD | weak | 2 | 0 |
| CTX-017 | REL | strong | 1 | 1 |
| CTX-017 | REL | weak | 4 | 0 |
| CTX-018 | AGG | strong | 1 | 1 |
| CTX-018 | AGG | weak | 3 | 3 |
| CTX-019 | BIZ_TERM | strong | 4 | 4 |
| CTX-020 | BIZ_TERM | strong | 2 | 2 |
| CTX-020 | BIZ_TERM | weak | 8 | 3 |
| CTX-021 | MISLEAD | strong | 8 | 7 |
| CTX-021 | MISLEAD | weak | 7 | 1 |
| CTX-022 | BIZ_TERM | strong | 1 | 1 |
| CTX-023 | BIZ_TERM | strong | 8 | 6 |
| CTX-023 | BIZ_TERM | weak | 12 | 4 |
| CTX-024 | BIZ_TERM | strong | 8 | 5 |
| CTX-024 | BIZ_TERM | weak | 3 | 0 |
| CTX-025 | BIZ_TERM | strong | 1 | 1 |
| CTX-025 | BIZ_TERM | weak | 13 | 1 |
| CTX-026 | MISLEAD | strong | 35 | 17 |
| CTX-026 | MISLEAD | weak | 17 | 1 |
| CTX-027 | BIZ_TERM | strong | 1 | 1 |
| CTX-028 | BIZ_FILTER | strong | 12 | 12 |
| CTX-028 | BIZ_FILTER | weak | 2 | 0 |
| CTX-029 | BIZ_FILTER | strong | 12 | 12 |
| CTX-029 | BIZ_FILTER | weak | 18 | 2 |
| CTX-030 | AGG | strong | 4 | 3 |
| CTX-031 | AGG | weak | 8 | 2 |
| CTX-032 | BIZ_TERM | strong | 4 | 3 |
| CTX-032 | BIZ_TERM | weak | 11 | 0 |
| CTX-033 | MISLEAD | strong | 7 | 4 |
| CTX-033 | MISLEAD | weak | 14 | 3 |
| CTX-034 | REL | strong | 1 | 1 |
| CTX-035 | AGG | strong | 6 | 6 |
| CTX-035 | AGG | weak | 6 | 3 |
| CTX-036 | BIZ_FILTER | weak | 10 | 1 |
| CTX-037 | BIZ_FILTER | weak | 3 | 0 |
| CTX-038 | AGG | weak | 10 | 4 |
| CTX-039 | BIZ_TERM | weak | 9 | 0 |
| CTX-040 | AGG | weak | 5 | 0 |
| CTX-041 | BIZ_FILTER | weak | 14 | 6 |
| CTX-042 | BIZ_TERM | weak | 7 | 5 |
| CTX-043 | MISLEAD | weak | 2 | 1 |
| CTX-044 | MISLEAD | weak | 2 | 0 |
| CTX-045 | AGG | weak | 3 | 1 |
| CTX-046 | AGG | weak | 1 | 1 |
| CTX-047 | REL | weak | 14 | 3 |
| CTX-048 | BIZ_TERM | weak | 3 | 1 |
| CTX-049 | BIZ_FILTER | weak | 5 | 4 |
| CTX-050 | REL | weak | 9 | 0 |
| CTX-051 | BIZ_TERM | weak | 3 | 1 |
| CTX-052 | REL | weak | 4 | 0 |
| CTX-053 | BIZ_TERM | weak | 3 | 0 |
| CTX-054 | BIZ_TERM | weak | 2 | 1 |
| CTX-056 | BIZ_TERM | weak | 3 | 1 |
| CTX-057 | MISLEAD | weak | 3 | 1 |
| CTX-058 | BIZ_TERM | weak | 1 | 0 |
| CTX-059 | BIZ_FILTER | weak | 1 | 1 |
| CTX-060 | AGG | weak | 1 | 0 |
| CTX-061 | AGG | weak | 3 | 1 |
| CTX-062 | AGG | weak | 1 | 0 |
| CTX-064 | AGG | strong | 1 | 1 |

## Loops (runs of identical consecutive SQL queries)

| Model | Runs | Runs lasting until the end of the trial | Repeated pairs |
|---|---|---|---|
| Mistral Large | 6 | 1 | 9 |
| Devstral | 0 | 0 | 0 |
| EuroLLM | 31 | 28 | 58 |
| ALIA | 49 | 42 | 87 |
| Bielik | 36 | 28 | 64 |
| PLLuM | 25 | 19 | 42 |
| Claude Opus 5.5 | 0 | 0 | 0 |
| Gemini 3.8 Flash | 0 | 0 | 0 |

## Input tokens per successful trial

Provider-reported prompt tokens summed over all turns (each model's own tokenizer).

| Model | Input tokens | Successes | Tokens per success |
|---|---|---|---|
| Mistral Large | 2,472,865 | 66 | 37,467 |
| Devstral | 2,661,788 | 70 | 38,025 |
| EuroLLM | 7,722,286 | 8 | 965,285 |
| ALIA | 6,208,288 | 0 | n/a |
| Bielik | 7,069,064 | 31 | 228,034 |
| PLLuM | 4,252,087 | 33 | 128,851 |
| Claude Opus 5.5 | 3,152,079 | 72 | 43,778 |
| Gemini 3.8 Flash | 2,337,230 | 72 | 32,461 |
