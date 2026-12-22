"""Does a second person, who does not see the model, agree with the reference queries and the accepted results?

The judgments of the first author are in blind_review/accepted_results/.
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "analysis" / "scripts"), str(REPO / "blind_review" / "accepted_results")]

import csv  # noqa: E402
from collections import Counter  # noqa: E402

import list_items  # noqa: E402
from common.names import GROUPS, MODELS, TASKS  # noqa: E402
from common.report import Report  # noqa: E402

REASONS = {"1": "groups encoded differently", "2": "additional groups with zero or NULL measures",
           "3": "additional group with a NULL key", "4": "same values in one row instead of several",
           "5": "H4 without the project with identical timestamps", "6": "other"}

CATEGORY = {"1": "encoding", "2": "empty_groups", "3": "null_group", "4": "layout", "5": "numeric", "6": "other"}


def read(name):
    with open(REPO / "blind_review" / "accepted_results" / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def queries():
    return read("reference_queries.csv")


def judgments():
    rows = read("choices.csv")
    trials = list_items.accepted()
    assert [(r["item"], r["task"]) for r in rows] == [(str(n), t.task) for n, t in enumerate(trials, 1)]
    return [r | {"trial": t} for r, t in zip(rows, trials)]


def report():
    refs, rows = queries(), judgments()
    r = Report(__file__, "Blind check of the reference queries and the accepted results",
               "Does a second person, who does not see the model, agree with the reference queries and with the results that the "
               "evaluator accepted?", '"checked all reference queries and all 89 accepted results" in "Robustness of the results"',
               f"the {len(refs)} reference queries of the diagnostic tasks and all {len(rows)} accepted results ("
               + ", ".join(f"{sum(x['trial'].group == g for x in rows)} {g}" for g in GROUPS)
               + "); materials in `blind_review/accepted_results/`")
    r.section("Agreement")
    r.table(["Checked by the first author", "Number", "Agreed", "Disagreed"],
            [[label, len(v), sum(x[k] == "yes" for x in v), sum(x[k] != "yes" for x in v)]
             for label, v, k in (("reference queries", refs, "correct"), ("accepted results", rows, "agree"))])
    n = Counter((x["reason"], x["task"]) for x in rows)
    r.section("Why the accepted results differ from the reference", "Reason given by the first author, by task:")
    used = [t for t in TASKS if any(x["task"] == t for x in rows)]
    r.table(["Reason"] + used + ["All"], [[v] + [n[k, t] for t in used] + [sum(n[k, t] for t in used)] for k, v in REASONS.items()])
    r.section("Comments on the reference queries", "Both conditions are among those that do not change the result "
              "(`redundant_predicates.md`).")
    r.bullets([f"{x['task']}: {x['comment']}" for x in refs if x["comment"]])
    r.section("Limits")
    r.bullets(["The check reported in the paper left no record of the single items. These judgments were written down afterwards, for "
               "the published items.",
               "The first author chose the reasons from the given list, before "
               "seeing the categories of `accepted_results.md`; the two agree for all items.",
               "The items show the results of the synthetic database.",
               "Only accepted results were checked; for the rejected ones see `equivalence_rules.md`.",
               "The first author is an author of the paper, not an independent expert."])
    r.csv(["item", "task", "prompt", "model", "repetition", "agree", "reason", "comment", "folder"],
          [[x["item"], t.task, t.variant, MODELS[t.model], t.rep, x["agree"], REASONS[x["reason"]], x["comment"],
            t.folder.relative_to(REPO / "logs").as_posix()] for x in rows for t in [x["trial"]]])
    r.save()


if __name__ == "__main__":
    report()
