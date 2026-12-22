# Consistency of context selection

Corrections (executable, incorrect responses followed by contexts): 531.

## A. Same query and same earlier contexts in another trial of the task

Situations shared by at least two trials: 76 (large API models only 31, self-deployed only 44, both groups 1).

| Pair of trials | Pairs | Same contexts |
|---|---|---|
| same model | 159 | 142 (89%) |
| same group | 10 | 10 (100%) |
| other group | 6 | 6 (100%) |

Mismatching pairs (context sets of the first and the second trial):

- H2 (same model): pllum low r1 t1 CTX-009, CTX-011, CTX-020, CTX-021 vs pllum low r2 t1 CTX-009, CTX-011, CTX-020
- H2 (same model): pllum low r1 t1 CTX-009, CTX-011, CTX-020, CTX-021 vs pllum low r3 t1 CTX-009, CTX-011, CTX-020
- H2 (same model): pllum low r2 t2 CTX-009 vs pllum low r3 t3 CTX-014; earlier: CTX-009, CTX-011, CTX-020
- H2 (same model): pllum low r2 t3 CTX-014 vs pllum low r3 t2 CTX-009; earlier: CTX-009, CTX-011, CTX-020
- H3 (same model): bielik low r2 t3 CTX-054 vs bielik low r3 t4 CTX-023; earlier: CTX-011, CTX-023
- H4 (same model): pllum high r1 t2 CTX-033, CTX-038 vs pllum high r2 t2 CTX-033
- H4 (same model): pllum high r2 t2 CTX-033 vs pllum high r3 t2 CTX-033, CTX-038
- H4 (same model): pllum low r1 t2 CTX-004, CTX-007, CTX-025 vs pllum low r2 t2 CTX-004, CTX-007, CTX-025, CTX-033
- H4 (same model): pllum low r1 t2 CTX-004, CTX-007, CTX-025 vs pllum low r3 t2 CTX-004, CTX-007, CTX-025, CTX-033
- M1 (same model): pllum high r1 t5 CTX-026 vs pllum high r2 t6 CTX-014; earlier: CTX-026, CTX-061
- M1 (same model): pllum high r1 t5 CTX-026 vs pllum high r3 t5 CTX-014; earlier: CTX-026, CTX-061
- M1 (same model): pllum high r1 t6 CTX-014 vs pllum high r2 t5 CTX-026; earlier: CTX-026, CTX-061
- M1 (same model): pllum high r1 t6 CTX-014 vs pllum high r3 t4 CTX-026; earlier: CTX-026, CTX-061
- M1 (same model): pllum high r2 t5 CTX-026 vs pllum high r3 t5 CTX-014; earlier: CTX-026, CTX-061
- M1 (same model): pllum high r2 t6 CTX-014 vs pllum high r3 t4 CTX-026; earlier: CTX-026, CTX-061
- M2 (same model): eurollm high r1 t2 CTX-029, CTX-047 vs eurollm high r2 t2 CTX-047
- M2 (same model): eurollm high r1 t2 CTX-029, CTX-047 vs eurollm high r3 t2 CTX-047

## B. Unchanged query (identical to the previous executed response)

| Group | Corrections | CTX-014 alone | CTX-014 and others | Without CTX-014 |
|---|---|---|---|---|
| large | 11 | 2 | 0 | 9 |
| self | 52 | 41 | 0 | 11 |

Without CTX-014:

- E2 bielik high r1 t4: CTX-013, CTX-041
- E2 bielik high r1 t6: CTX-013, CTX-041
- E2 bielik high r3 t2: CTX-013, CTX-041
- E2 devstral low r2 t3: CTX-009 (solved in the next turn)
- E2 eurollm low r1 t5: CTX-013
- E3 pllum high r1 t3: CTX-010
- E3 pllum low r1 t6: CTX-010
- E3 pllum low r3 t6: CTX-010
- H3 eurollm high r1 t4: CTX-012
- H4 bielik low r2 t3: CTX-025
- M1 devstral high r2 t4: CTX-026 (solved in the next turn)
- M1 mistral-large high r1 t2: CTX-026
- M1 mistral-large high r2 t2: CTX-026
- M1 mistral-large high r2 t3: CTX-026
- M1 mistral-large high r3 t2: CTX-026
- M1 mistral-large high r3 t3: CTX-026
- M1 devstral low r2 t4: CTX-026
- M1 mistral-large low r1 t3: CTX-026
- M2 eurollm high r1 t5: CTX-009, CTX-029
- M3 alia high r3 t3: CTX-050

CTX-014 selected although the query differed canonically from the previous executed one: 0.

## C. CTX-028 in M4 (supervisor acceptance, table projects_keepers)

Step-by-step disclosure: the context applies once the query uses projects_keepers.

- pllum high r1 t3: query uses projects_keepers
- pllum high r2 t3: query uses projects_keepers
- claude low r1 t1: query uses projects_keepers, solved in the next turn
- claude low r2 t1: query uses projects_keepers, solved in the next turn
- claude low r3 t1: query uses projects_keepers, solved in the next turn
- devstral low r1 t3: query uses projects_keepers, solved in the next turn
- devstral low r2 t2: query uses projects_keepers, solved in the next turn
- devstral low r3 t2: query does not use projects_keepers (mentor column), solved in the next turn
- gemini-flash low r1 t1: query uses projects_keepers, solved in the next turn
- gemini-flash low r2 t1: query uses projects_keepers, solved in the next turn
- gemini-flash low r3 t1: query uses projects_keepers, solved in the next turn
- mistral-large low r1 t1: query uses projects_keepers, solved in the next turn
- mistral-large low r2 t2: query uses projects_keepers, solved in the next turn
- mistral-large low r3 t2: query uses projects_keepers, solved in the next turn

M4 corrections after CTX-032 whose query still used the mentor column:

- bielik low r1 t5: CTX-032, CTX-039
- bielik low r1 t6: CTX-014
- bielik low r2 t3: CTX-009, CTX-031, CTX-032
- bielik low r2 t4: CTX-032, CTX-039
- devstral low r3 t2: CTX-028
- pllum low r1 t2: CTX-031, CTX-032, CTX-039
- pllum low r1 t3: CTX-031, CTX-032, CTX-039
- pllum low r2 t2: CTX-031, CTX-032, CTX-039
- pllum low r2 t3: CTX-032, CTX-039
- pllum low r3 t2: CTX-031, CTX-032, CTX-039
- pllum low r3 t3: CTX-031, CTX-032, CTX-039

## D. Overlap of the selected contexts within a configuration (task and prompt variant)

Trials with at least one correction: 307 of 576 (large API models 151, self-deployed 156). Mean Jaccard similarity of the context sets of two trials (CTX-014 excluded).

| Pair of trials | Contexts: pairs | Contexts: mean Jaccard | Families: mean Jaccard |
|---|---|---|---|
| same model | 281 | 0.84 | 0.88 |
| same group | 1007 | 0.67 | 0.73 |
| other group | 1175 | 0.55 | 0.64 |

Permutation test (contexts): within minus across the real groups = 0.119; 1 of 35 splits of the models into two groups of four give at least this value (p = 0.03).

Permutation test (families): within minus across the real groups = 0.083; 1 of 35 splits of the models into two groups of four give at least this value (p = 0.03).

Per task (pairs of different models; contexts):

| Task | Same group | Other group | Contexts used in both groups / in either |
|---|---|---|---|
| E1 | 0.33 | 0.50 | 2 / 4 |
| E2 | 0.69 | 0.56 | 5 / 9 |
| E3 | 0.66 | 0.58 | 3 / 5 |
| E4 | 0.69 | 0.70 | 2 / 4 |
| H1 | 0.67 | 0.50 | 6 / 16 |
| H2 | 0.52 | 0.37 | 3 / 8 |
| H3 | 0.52 | 0.58 | 3 / 5 |
| H4 | 0.55 | 0.47 | 5 / 14 |
| M1 | 0.91 | 0.73 | 4 / 7 |
| M2 | 0.65 | 0.71 | 3 / 8 |
| M3 | 0.51 | 0.00 | 0 / 7 |
| M4 | 0.84 | 0.31 | 4 / 9 |

## E. Intensity of help per correction

| Group | Corrections | Contexts per correction | New contexts per correction | CTX-014 alone | Turn of the first correction |
|---|---|---|---|---|---|
| large | 206 | 1.95 | 1.82 | 2 (1%) | 1.05 |
| self | 325 | 2.03 | 1.51 | 41 (13%) | 1.65 |

Configurations in which both groups received corrections: 17. Mean over them:

| Group | Contexts per correction | New contexts per correction | Share of corrections with CTX-014 alone |
|---|---|---|---|
| large | 1.78 | 1.69 | 1% |
| self | 2.09 | 1.60 | 10% |

Excluding corrections with CTX-014 alone:

| Group | Corrections | Contexts per correction | New contexts per correction |
|---|---|---|---|
| large | 204 | 1.96 | 1.83 |
| self | 284 | 2.18 | 1.61 |
