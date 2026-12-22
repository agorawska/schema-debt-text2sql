# From the paper to the repository

Sections, tables and figures in the order of the paper. Every result names the script that wrote it; the script has the same
name.

## Methodology

| In the paper | In the repository |
|---|---|
| Table of the evaluated LLMs | [`harness/models.json`](../harness/models.json), [serving settings](../harness/SERVING.md) |
| Schema (133 tables) and its preprocessing | [`full_schema.sql`](../tools/ddl/full_schema.sql), [`simplified_ddl.sql`](../harness/simplified_ddl.sql), [`simplify_ddl.py`](../tools/ddl/simplify_ddl.py) |
| Schema debt: detections of DbDeo and SQLCheck (39 of 133 tables) | [summary](../schema_debt/detectors/results/schema_debt_summary.md), [`detections.csv`](../schema_debt/detections.csv) |
| Schema debt: table "Inventory of schema debt" | [schema_debt/](../schema_debt/README.md) |
| Table of the diagnostic tasks, prompts | [task pages](tasks/README.md), [`tasks.json`](../harness/tasks.json) |
| System prompt | [`mysql57.txt`](../harness/prompts/mysql57.txt) |
| Conversational Evaluation Framework | [protocol](protocol.md) |
| 89 results accepted by the evaluator | [accepted_results](../analysis/results/robustness/accepted_results.md) |
| Table of the continued or replaced trials | [`repairs.csv`](../analysis/data/repairs.csv), [results_without_repairs](../analysis/results/robustness/results_without_repairs.md) |
| Semantic Feedback Protocol, 64 contexts, rotation of wordings | [feedback contexts](feedback.md), [context_usage](../analysis/results/feedback/context_usage.md) |
| Table "Error families and their source signals" | [`engine_families.csv`](../analysis/data/engine_families.csv), [`context_families.csv`](../analysis/data/context_families.csv), [error_families](../analysis/results/errors/error_families.md) |
| Bielik's chat template | [bielik_template_check](../analysis/results/errors/bielik_template_check.md) |
| Synthetic database | [tools/synthetic_db/](../tools/synthetic_db/README.md) |

## Results

| In the paper | In the repository |
|---|---|
| Figure: successful trials per task, correct first attempts | [success_by_task](../analysis/results/performance/success_by_task.md) |
| Control Queries | [control_queries](../analysis/results/performance/control_queries.md) |
| Main performance table; figure "Outcomes and errors per model" (a); Multi-turn Resolution Rate | [model_performance](../analysis/results/performance/model_performance.md) |
| Figure "Outcomes and errors per model" (b) | [error_families](../analysis/results/errors/error_families.md) |
| Sign tests and confidence intervals | [model_comparison_tests](../analysis/results/performance/model_comparison_tests.md) |
| Robustness of the results: automatic matches only | [accepted_results](../analysis/results/robustness/accepted_results.md) |
| Robustness of the results: reference queries and accepted results checked by the first author | [blind_check](../analysis/results/robustness/blind_check.md), [materials](../blind_review/README.md) |
| Robustness of the results: equivalence rules | [equivalence_rules](../analysis/results/robustness/equivalence_rules.md) |
| Robustness of the results: repaired trials | [results_without_repairs](../analysis/results/robustness/results_without_repairs.md) |
| Success Across Correction Turns | [success_by_turn](../analysis/results/performance/success_by_turn.md) |
| Valid SQL Rate: unknown columns and tables | [schema_errors](../analysis/results/errors/schema_errors.md) |
| Valid SQL Rate: answer format of Bielik | [bielik_format_rejections](../analysis/results/errors/bielik_format_rejections.md) |
| Success by Task Complexity | [success_by_task](../analysis/results/performance/success_by_task.md), [task_difficulty](../analysis/results/performance/task_difficulty.md) |
| Quantitative Error Analysis: families | [error_families](../analysis/results/errors/error_families.md) |
| Quantitative Error Analysis: obsolete and empty tables | [distractor_tables](../analysis/results/errors/distractor_tables.md) |
| Quantitative Error Analysis: errors that persist | [error_recurrence](../analysis/results/errors/error_recurrence.md) |
| Quantitative Error Analysis: correction uptake | [correction_uptake](../analysis/results/feedback/correction_uptake.md) |
| Failure modes: false claims that an element is missing | [false_schema_denials_check](../analysis/results/errors/false_schema_denials_check.md), [response_patterns](../analysis/results/errors/response_patterns.md) |
| Failure modes: repeated queries and corrections | [repeated_queries](../analysis/results/feedback/repeated_queries.md) |
| Prompt Specificity and Success Rates | [prompt_variant_effect](../analysis/results/performance/prompt_variant_effect.md), [expert_intervention](../analysis/results/feedback/expert_intervention.md) |
| Behavioral Consistency | [consistency_across_repetitions](../analysis/results/performance/consistency_across_repetitions.md) |

## Threats to validity

| In the paper | In the repository |
|---|---|
| Predicates that do not change the result | [redundant_predicates](../analysis/results/robustness/redundant_predicates.md), [predicate_check](../tools/synthetic_db/predicate_check.md) |
| Did the evaluator treat the models alike? | [context_selection_consistency](../analysis/results/feedback/context_selection_consistency.md) |
| Contexts selected again by the first author, blinded to the model (93% of 248) | [blind_review](../analysis/results/feedback/blind_review.md), [materials](../blind_review/README.md) |
| Contexts that served only one group of models | [context_usage](../analysis/results/feedback/context_usage.md) |
| Turns with reasoning | [model_performance](../analysis/results/performance/model_performance.md) |
