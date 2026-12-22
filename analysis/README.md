# Analysis

`results/` holds the results for reading (`.md`) and for computing (`.csv`). Each begins with its question, its data and its
place in the paper, and is written by the script of the same name in `scripts/`. To start from the paper instead, use the
[paper map](../docs/paper_map.md).

```bash
uv run python analysis/run_all.py                       # everything
uv run python analysis/run_all.py errors                # one theme
uv run python analysis/run_all.py correction_uptake     # one topic
```

Unless a result says otherwise, it covers the 576 diagnostic trials. No database is needed.

## Performance: how often do the models succeed?

| Result | Question |
|---|---|
| [consistency_across_repetitions](results/performance/consistency_across_repetitions.md) | Do the three repetitions of a configuration lead to the same outcome? |
| [control_queries](results/performance/control_queries.md) | Can every model, as served in the study, answer simple questions over the same DDL? |
| [model_comparison_tests](results/performance/model_comparison_tests.md) | Which models differ from the two reference models, given only 12 tasks? |
| [model_performance](results/performance/model_performance.md) | How often does each model solve a task, at once and with feedback, and how many turns and errors does it take? |
| [prompt_variant_effect](results/performance/prompt_variant_effect.md) | How much does a high-context prompt help, and does it help both model groups? |
| [success_by_task](results/performance/success_by_task.md) | Which tasks are difficult, at once and with feedback? |
| [success_by_turn](results/performance/success_by_turn.md) | How quickly do the models reach a correct result? |
| [task_difficulty](results/performance/task_difficulty.md) | Is first-attempt success related to schema debt or to the structure of the query? |

## Errors: what goes wrong?

| Result | Question |
|---|---|
| [bielik_format_rejections](results/errors/bielik_format_rejections.md) | Why did the validator reject responses of Bielik, and how much could that matter? |
| [bielik_template_check](results/errors/bielik_template_check.md) | Did Bielik's endpoint use the published chat template? (checked by hand) |
| [distractor_tables](results/errors/distractor_tables.md) | Do the models use the obsolete and empty tables that were left in the schema? |
| [error_families](results/errors/error_families.md) | What kinds of errors do the models make? |
| [error_recurrence](results/errors/error_recurrence.md) | After an error of a family, does the next response make the same kind of error? |
| [false_schema_denials_check](results/errors/false_schema_denials_check.md) | Which claims that a table or column is missing are false? (checked by hand) |
| [response_patterns](results/errors/response_patterns.md) | What else is noticeable in the answers besides the errors? |
| [schema_errors](results/errors/schema_errors.md) | Which invalid tables and columns do the models use, and do they repeat them? |

## Feedback: do corrections help?

| Result | Question |
|---|---|
| [blind_review](results/feedback/blind_review.md) | Does a second person, who sees neither the model nor the evaluator's choice, select the same contexts? |
| [context_selection_consistency](results/feedback/context_selection_consistency.md) | Did the evaluator, who saw which model was judged, treat the models alike? |
| [context_usage](results/feedback/context_usage.md) | Which feedback messages were used, how often, and for whom? |
| [correction_uptake](results/feedback/correction_uptake.md) | Do the models follow the corrections of the expert? |
| [expert_intervention](results/feedback/expert_intervention.md) | How many expert corrections does a solved trial cost? |
| [repeated_queries](results/feedback/repeated_queries.md) | How often do the models resend the same query, and how often must the expert repeat a correction? |

## Robustness: do the conclusions depend on our decisions?

| Result | Question |
|---|---|
| [accepted_results](results/robustness/accepted_results.md) | Which answers count as correct although they matched no reference automatically, and why? |
| [blind_check](results/robustness/blind_check.md) | Does a second person, who does not see the model, agree with the reference queries and the accepted results? |
| [equivalence_rules](results/robustness/equivalence_rules.md) | Can the evaluator's judgments be reproduced by explicit rules? |
| [redundant_predicates](results/robustness/redundant_predicates.md) | Can a query be counted as correct although it omits a business rule? |
| [results_without_repairs](results/robustness/results_without_repairs.md) | Would the conclusions change without the trials that were continued or replaced after the initial runs? |

## Data

| File | Content |
|---|---|
| `data/engine_families.csv` | MySQL error code → error family |
| `data/context_families.csv` | feedback context → error family of the response it corrects |
| `data/repairs.csv` | the 81 diagnostic trials continued or replaced after the initial runs (86 rows; five were repaired twice) |

## Terms

- **Large API models**: Claude Opus 5.5, Gemini 3.8 Flash (the references), Devstral, Mistral Large. **Self-deployed models**:
  PLLuM, Bielik, EuroLLM, ALIA.
- **Configuration**: a task with a prompt variant (24). **Trial**: one conversation. **Turn**: one response in it.
- **EX**: execution accuracy; *initial* for the first response, *final* for the last one.
- **Context**: a message of the [feedback repository](../docs/feedback.md). **Use**: a context given in a correction.

Shared code (loading the logs, error families, statistics, output) is in `scripts/common/`.
