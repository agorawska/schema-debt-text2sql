# Numbers cited in the text of the paper

Diagnostic trials (tasks E1-H4) unless noted.

## Turns

- All trials (control queries included): 1950 model turns.
- Diagnostic tasks: 1708 turns; 101 rejected by the validator, 654 failed in the database engine, 953 executed.
- Failed turns: 1356, of which 1286 labeled with an error family (70 final responses without a correction remain unlabeled).

## Recurrence of an error family in the next response

- Schema grounding: 335 of 452 (74%); of these next responses, 15 failed in the validator and 7 with another engine error.
- Syntax: 48 of 63 (76%).
- Self-deployed models, schema grounding: 334 of 442 (76%).

Business families are observable only if the next query executes and is not the final, unlabeled response of a trial. An incorrect query resent unchanged counts as a recurrence of its business errors, even if the evaluator only noted that the query was unchanged.

| Family | Observable: recurred | All next responses | Not executable | Recurred / all | Self-deployed, observable |
|---|---|---|---|---|---|
| business filters | 24 of 198 (12%) | 271 | 67 | 9% | 22 of 83 (27%) |
| misleading elements | 50 of 118 (42%) | 186 | 51 | 27% | 31 of 40 (78%) |
| business terms | 54 of 119 (45%) | 183 | 48 | 30% | 48 of 68 (71%) |

## Trials

- Trials that started with a schema error and succeeded: large API models 3 of 3, self-deployed models 8 of 123.
- Failed trials of the self-deployed models: 216; 154 ended on the syntactic budget, 123 of them with a schema error in the final response.

## Turns by prompt variant and task group

- Schema grounding: low 272, high 303; business filters: low 235, high 36; business terms: low 152, high 31.
- Schema grounding of the self-deployed models by task group: E 192, M 180, H 193.

## Corrections

- Corrections (executable, incorrect responses with contexts): 531, 252 with a single context.
- Rotation of variants (variant r in repetition r at the first use, then cycling): 976 of 1062 uses follow it; of the others, 72 differ in the first use and 14 in a later one.

## Correction uptake

- Context uses: 1062 (a context repeated within one message counts once).
- Self-deployed models: 245 uses followed by a non-executable response (107 distinct responses), 216 of them by one with an invalid schema reference (taken up, repeated and unassessable uses: feedback_uptake.md).

## Repetition loops and re-selected corrections

| Model | Identical consecutive queries | after an engine error | Runs | Runs until the end of the trial | Trials with a re-selected correction |
|---|---|---|---|---|---|
| Mistral Large | 9 | 0 | 6 | 1 | 6 |
| Devstral | 0 | 0 | 0 | 0 | 11 |
| Claude Opus 5.5 | 0 | 0 | 0 | 0 | 1 |
| Gemini 3.8 Flash | 0 | 0 | 0 | 0 | 1 |
| ALIA | 87 | 76 | 49 | 42 | 6 |
| Bielik | 64 | 24 | 36 | 28 | 29 |
| EuroLLM | 58 | 54 | 31 | 28 | 16 |
| PLLuM | 42 | 16 | 25 | 19 | 33 |
| Self-deployed, total | 251 | 170 | 141 | 117 | - |

Trials in which a correction was selected again after an intervening correction without it: 7.
