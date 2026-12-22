# Error-family distribution (from the logs)

Trials: 576, turns: 1708. Numbers are turns with the given family; an executed turn with contexts of several families counts once in each of them. Successful turns are not counted.

Legend: `GEN` = Generation (format, no SQL); `SYNTAX` = Syntax / query construction; `SCHEMA` = Non-existent schema element; `AGG_ENGINE` = Aggregation (engine error); `BIZ_FILTER` = Missing / wrong business filter; `BIZ_TERM` = Business term / population; `MISLEAD` = Misleading legacy element; `REL` = Relational path; `AGG` = Aggregation / result shape; `GEN_REPEAT` = Repeated query unchanged; `UNLABELED` = Executed, wrong, no correction (budget end)

## All turns by model

| Model | GEN | SYNTAX | SCHEMA | AGG_ENGINE | BIZ_FILTER | BIZ_TERM | MISLEAD | REL | AGG | GEN_REPEAT | UNLABELED | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mistral Large | 0 | 0 | 3 | 3 | 29 | 12 | 31 | 4 | 2 | 2 | 6 | 92 |
| Devstral | 7 | 0 | 7 | 2 | 33 | 23 | 30 | 9 | 0 | 0 | 2 | 113 |
| EuroLLM | 2 | 29 | 182 | 16 | 30 | 32 | 24 | 19 | 7 | 0 | 11 | 352 |
| ALIA | 0 | 24 | 249 | 0 | 23 | 13 | 12 | 8 | 7 | 1 | 5 | 342 |
| Bielik | 49 | 19 | 68 | 2 | 48 | 35 | 19 | 14 | 5 | 24 | 22 | 305 |
| PLLuM | 16 | 9 | 66 | 2 | 51 | 48 | 41 | 22 | 26 | 16 | 24 | 321 |
| Claude Opus 5.5 | 0 | 0 | 0 | 0 | 28 | 11 | 12 | 0 | 6 | 0 | 0 | 57 |
| Gemini 3.8 Flash | 0 | 0 | 0 | 0 | 29 | 9 | 17 | 0 | 4 | 0 | 0 | 59 |

## First turn by model

| Model | GEN | SYNTAX | SCHEMA | AGG_ENGINE | BIZ_FILTER | BIZ_TERM | MISLEAD | REL | AGG | GEN_REPEAT | UNLABELED | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mistral Large | 0 | 0 | 1 | 3 | 25 | 12 | 14 | 0 | 1 | 0 | 0 | 56 |
| Devstral | 7 | 0 | 2 | 1 | 26 | 15 | 18 | 3 | 0 | 0 | 0 | 72 |
| EuroLLM | 0 | 12 | 37 | 2 | 7 | 11 | 7 | 1 | 2 | 0 | 0 | 79 |
| ALIA | 0 | 7 | 52 | 0 | 13 | 7 | 6 | 3 | 1 | 0 | 0 | 89 |
| Bielik | 35 | 3 | 12 | 0 | 14 | 5 | 3 | 1 | 1 | 0 | 0 | 74 |
| PLLuM | 0 | 0 | 22 | 0 | 33 | 18 | 9 | 9 | 6 | 0 | 0 | 97 |
| Claude Opus 5.5 | 0 | 0 | 0 | 0 | 24 | 11 | 9 | 0 | 5 | 0 | 0 | 49 |
| Gemini 3.8 Flash | 0 | 0 | 0 | 0 | 25 | 7 | 13 | 0 | 3 | 0 | 0 | 48 |

## By task group

| Group | GEN | SYNTAX | SCHEMA | AGG_ENGINE | BIZ_FILTER | BIZ_TERM | MISLEAD | REL | AGG | GEN_REPEAT | UNLABELED | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E | 15 | 10 | 194 | 2 | 106 | 49 | 26 | 15 | 11 | 5 | 10 | 443 |
| M | 25 | 47 | 182 | 11 | 83 | 26 | 60 | 33 | 36 | 15 | 30 | 548 |
| H | 34 | 24 | 199 | 12 | 82 | 108 | 100 | 28 | 10 | 23 | 30 | 650 |

## By prompt variant

| Variant | GEN | SYNTAX | SCHEMA | AGG_ENGINE | BIZ_FILTER | BIZ_TERM | MISLEAD | REL | AGG | GEN_REPEAT | UNLABELED | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | 33 | 35 | 272 | 10 | 235 | 152 | 124 | 34 | 41 | 17 | 41 | 994 |
| high | 41 | 46 | 303 | 15 | 36 | 31 | 62 | 42 | 16 | 26 | 29 | 647 |

## Persistence of the error in the next turn

| Family | Occurrences with a next turn | Same family in the next turn | Share |
|---|---|---|---|
| GEN | 65 | 6 | 9% |
| SYNTAX | 63 | 48 | 76% |
| SCHEMA | 452 | 335 | 74% |
| AGG_ENGINE | 21 | 10 | 48% |
| BIZ_FILTER | 271 | 21 | 8% |
| BIZ_TERM | 183 | 47 | 26% |
| MISLEAD | 186 | 38 | 20% |
| REL | 76 | 23 | 30% |
| AGG | 57 | 15 | 26% |
| GEN_REPEAT | 43 | 7 | 16% |

## Contexts per correction

| Number of contexts | Corrections |
|---|---|
| 1 | 252 |
| 2 | 107 |
| 3 | 114 |
| 4 | 44 |
| 5 | 6 |
| 6 | 8 |

## Context usage (descending)

| Context | Family | Uses |
|---|---|---|
| CTX-007 | BIZ_FILTER | 128 |
| CTX-004 | BIZ_FILTER | 119 |
| CTX-011 | BIZ_FILTER | 88 |
| CTX-026 | MISLEAD | 60 |
| CTX-010 | BIZ_TERM | 49 |
| CTX-014 | GEN | 43 |
| CTX-009 | REL | 41 |
| CTX-002 | MISLEAD | 41 |
| CTX-012 | MISLEAD | 38 |
| CTX-029 | BIZ_FILTER | 31 |
| CTX-013 | BIZ_FILTER | 30 |
| CTX-001 | BIZ_TERM | 26 |
| CTX-033 | MISLEAD | 24 |
| CTX-023 | BIZ_TERM | 21 |
| CTX-032 | BIZ_TERM | 19 |
| CTX-005 | BIZ_FILTER | 17 |
| CTX-025 | BIZ_TERM | 17 |
| CTX-041 | BIZ_FILTER | 15 |
| CTX-021 | MISLEAD | 15 |
| CTX-047 | REL | 14 |
| CTX-028 | BIZ_FILTER | 14 |
| CTX-024 | BIZ_TERM | 13 |
| CTX-050 | REL | 13 |
| CTX-039 | BIZ_TERM | 13 |
| CTX-038 | AGG | 12 |
| CTX-035 | AGG | 12 |
| CTX-036 | BIZ_FILTER | 11 |
| CTX-020 | BIZ_TERM | 10 |
| CTX-031 | AGG | 10 |
| CTX-015 | BIZ_FILTER | 7 |
| CTX-042 | BIZ_TERM | 7 |
| CTX-006 | BIZ_FILTER | 6 |
| CTX-008 | MISLEAD | 6 |
| CTX-040 | AGG | 6 |
| CTX-017 | REL | 6 |
| CTX-016 | MISLEAD | 6 |
| CTX-049 | BIZ_FILTER | 6 |
| CTX-057 | MISLEAD | 5 |
| CTX-003 | BIZ_TERM | 5 |
| CTX-052 | REL | 4 |
| CTX-018 | AGG | 4 |
| CTX-019 | BIZ_TERM | 4 |
| CTX-030 | AGG | 4 |
| CTX-051 | BIZ_TERM | 4 |
| CTX-048 | BIZ_TERM | 4 |
| CTX-056 | BIZ_TERM | 3 |
| CTX-053 | BIZ_TERM | 3 |
| CTX-044 | MISLEAD | 3 |
| CTX-045 | AGG | 3 |
| CTX-037 | BIZ_FILTER | 3 |
| CTX-061 | AGG | 3 |
| CTX-043 | MISLEAD | 2 |
| CTX-058 | BIZ_TERM | 2 |
| CTX-054 | BIZ_TERM | 2 |
| CTX-060 | AGG | 2 |
| CTX-064 | AGG | 1 |
| CTX-055 | BIZ_FILTER | 1 |
| CTX-059 | BIZ_FILTER | 1 |
| CTX-022 | BIZ_TERM | 1 |
| CTX-046 | AGG | 1 |
| CTX-034 | REL | 1 |
| CTX-062 | AGG | 1 |
| CTX-027 | BIZ_TERM | 1 |

Unused contexts (0): none
