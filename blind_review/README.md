# Blind review

The evaluator judged the results and selected the corrections knowing which model was evaluated. The first author checked both
without seeing the model.

| Check | Outcome | Results | Materials |
|---|---|---|---|
| Are the 12 reference queries and the 89 accepted results correct? | agreed in every case | [blind_check](../analysis/results/robustness/blind_check.md) | [accepted_results/](accepted_results) |
| Would a second person select the same feedback contexts for 100 of the 307 first corrections? | 93% of the evaluator's contexts | [blind_review](../analysis/results/feedback/blind_review.md) | [contexts/](contexts) |

## Accepted results

| File | Content |
|---|---|
| [items.md](accepted_results/items.md) | the 89 results: question, query of the model, its result, reference result and reference query |
| [choices.csv](accepted_results/choices.csv) | for each item: does the first author agree, and why does the result differ from the reference |
| [reference_queries.csv](accepted_results/reference_queries.csv) | the judgments of the 12 reference queries, which are shown on the [task pages](../docs/tasks/README.md) |
| `list_items.py` | lists the results from the logs and writes `items.md` |

Reasons in `choices.csv`: 1 groups encoded differently, 2 additional groups with zero or NULL measures, 3 additional group with a
NULL key, 4 same values in one row instead of several, 5 H4 without the project with identical timestamps, 6 other.

## Selected contexts

| File | Content |
|---|---|
| [items.md](contexts/items.md) | the 100 items: task, question, query of the model, its result, reference result and reference query |
| [choices.csv](contexts/choices.csv) | the contexts that the first author chose for each item, from the [feedback repository](../docs/feedback.md) |
| `draw_sample.py` | draws the sample from the logs and writes `items.md` |

The first author selected the contexts with the query results of the production database, which cannot be published.

## Using the items again

`items.md` names no model and no choice of the evaluator, so both lists can be used for another review. The model of each item is
only in the CSV files of the results. All published items show results of the synthetic database.

```bash
uv run python blind_review/accepted_results/list_items.py        # the same 89 items
uv run python blind_review/contexts/draw_sample.py               # the same 100 items
uv run python analysis/run_all.py blind_check blind_review       # the results
```
