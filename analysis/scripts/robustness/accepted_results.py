"""Final results that the evaluator accepted although they matched no reference file automatically.

The category says how a result differs from the result of the reference query (the first expected-result file of the task).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json  # noqa: E402
from collections import Counter  # noqa: E402
from decimal import Decimal  # noqa: E402

from common.names import HARNESS, MODELS, TASKS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import diagnostic  # noqa: E402
from equivalence_rules import is_empty, key_like, match  # noqa: E402
from sqlstudy.compare import load_actual, load_expected, rounded  # noqa: E402

CATEGORIES = {"encoding": "groups encoded differently (e.g. names instead of codes)",
              "empty_groups": "additional groups with zero or NULL measures",
              "null_group": "additional group with a NULL key", "layout": "same values in one row instead of several",
              "numeric": "H4 without the project with identical timestamps (a data error the reference keeps)",
              "other": "other"}


def results(t):
    """Header and rows of the reference query, and the rows of the accepted result."""
    task = tasks[f"{t.task}_{t.variant}"]
    columns, reference = load_expected(str(HARNESS / task["expected_result_files"][0]))
    _, rows = load_actual(str(t.folder / Path(t.turns[-1]["execution"]["result_file"]).name))
    return columns, reference, rows


def categorize(columns, reference, rows):
    """How a result differs from the result of the reference query, whose first column is the group."""
    if len(columns) == len(reference) == 1:
        return "numeric"
    numbers = lambda values: sorted(v for v in values if isinstance(v, Decimal))  # noqa: E731
    if len(rows) == 1 and numbers(rows[0]) == numbers(r[-1] for r in reference):
        return "layout"
    groups = {str(r[0]) for r in reference}
    column = next((c for c in range(len(rows[0])) if groups <= {str(r[c]) for r in rows}), None)
    if column is None:  # the groups of the reference do not occur: other labels, same measures
        measures = lambda table, c: Counter(rounded(r[c], 4) for r in table)  # noqa: E731
        same = all(any(measures(rows, c) == measures(reference, k) for c in range(len(rows[0]))) for k in range(1, len(columns)))
        return "encoding" if same else "other"
    if not match(reference, [r for r in rows if str(r[column]) in groups]):
        return "other"
    extra = [r for r in rows if str(r[column]) not in groups]
    if extra and all(r[column] is None for r in extra):
        return "null_group"
    labels = {c for c in range(len(rows[0])) if key_like(rows, c) or any(isinstance(r[c], str) for r in rows)}
    empty = all(is_empty(v) for r in extra for c, v in enumerate(r) if c not in labels)
    return "empty_groups" if extra and empty else "other"


tasks = json.loads((HARNESS / "tasks.json").read_text(encoding="utf-8"))
found = [(t, categorize(*results(t))) for t in diagnostic()
         if t.solved and t.turns[-1].get("result_evaluation_source") == "operator_after_mismatch"]
r = Report(__file__, "Results accepted by the evaluator", "Which answers count as correct although they matched no reference "
           "automatically, and why?", "the 89 accepted results in section \"Conversational Evaluation Framework\" and the count of automatic matches in "
           "\"Robustness of the results\"",
           f"the {len(found)} solved diagnostic trials whose final result was accepted by the evaluator")
n = Counter((c, t.model) for t, c in found)
kinds = [c for c in CATEGORIES if any(k == c for _, k in found)]
r.section("By reason and model", "Each result is compared with the result of the reference query, not with the accepted alternatives.")
r.table(["Reason"] + list(MODELS.values()) + ["All"],
        [[CATEGORIES[c]] + [n[c, m] for m in MODELS] + [sum(n[c, m] for m in MODELS)] for c in kinds]
        + [["all"] + [sum(n[c, m] for c in kinds) for m in MODELS] + [len(found)]])
auto = {m: sum(t.solved for t in diagnostic() if t.model == m) - sum(n[c, m] for c in kinds) for m in MODELS}
r.section("Solved trials without these judgments", "Trials of 72 whose final result matched a reference automatically.")
r.table(list(MODELS.values()), [list(auto.values())])
n = Counter((c, t.task) for t, c in found)
r.section("By reason and task")
r.table(["Reason"] + TASKS, [[CATEGORIES[c]] + [n[c, k] for k in TASKS] for c in kinds])
r.section("Checks of these judgments", """
- The first author, blinded to the model, agreed with all of them: `blind_check.md`.
- Explicit rules reproduce all but one: `equivalence_rules.md`.
- Every accepted result is listed in `accepted_results.csv`, with its number of rows and that of the reference query on the
  synthetic database.""")
r.csv(["task", "variant", "model", "repetition", "category", "rows", "reference_rows", "log"],
      [[t.task, t.variant, t.model, t.rep, c, len(rows), len(reference), t.name]
       for t, c in found for _, reference, rows in [results(t)]])
r.save()
