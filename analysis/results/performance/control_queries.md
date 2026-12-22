# Control queries

- **Question:** Can every model, as served in the study, answer simple questions over the same DDL?
- **Data:** 192 control trials (4 queries C1-C4 without schema debt, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** section "Control Queries".
- **Script:** `analysis/scripts/performance/control_queries.py`
- **As CSV:** [`control_queries.csv`](control_queries.csv)

## Solved trials

Of 6 per query and of 24 per model. The protocol is that of the diagnostic tasks: full DDL, system prompt, validator, error budget.

| Model | C1 | C2 | C3 | C4 | All | Solved by the first response |
|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 6 | 6 | 6 | 6 | 24 | 23 |
| Gemini 3.8 Flash | 6 | 6 | 6 | 6 | 24 | 24 |
| Devstral | 6 | 6 | 6 | 6 | 24 | 24 |
| Mistral Large | 6 | 6 | 6 | 6 | 24 | 24 |
| PLLuM | 6 | 6 | 6 | 6 | 24 | 21 |
| Bielik | 6 | 6 | 6 | 6 | 24 | 10 |
| EuroLLM | 6 | 6 | 0 | 6 | 18 | 15 |
| ALIA | 6 | 6 | 6 | 5 | 23 | 21 |
| All models | 48 | 48 | 42 | 47 | 185 | 162 |

## Turns

- 242 turns: 17 rejected by the validator (Bielik 14, EuroLLM 2, Claude Opus 5.5 1), 20 engine errors (EuroLLM 10, ALIA 7, PLLuM 3), 205 executed.
- Accepted by the evaluator despite an automatic mismatch: ALIA C4_low 3, PLLuM C4_low 3. They return the category identifier instead of its name.
- Feedback contexts used: CTX-014 10 (EuroLLM, C3), CTX-009 5 (EuroLLM, C3).
- Unsolved: C3_high EuroLLM r1 (failed_budget), C3_high EuroLLM r2 (failed_budget), C3_high EuroLLM r3 (failed_budget), C3_low EuroLLM r1 (failed_budget), C3_low EuroLLM r2 (failed_budget), C3_low EuroLLM r3 (failed_budget), C4_high ALIA r3 (failed_budget).

## Excluded first version

A first version of the high-context prompts named tables and columns. Its 96 trials were excluded (not published), and the variant was rerun with prompts that, as in the diagnostic tasks, contain no schema identifiers.
