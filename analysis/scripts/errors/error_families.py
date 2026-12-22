"""Distribution of error families over models, first responses, prompt variants and task groups."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collections import Counter  # noqa: E402

from common import names  # noqa: E402
from common.names import BUSINESS, DIFFICULTY, FAMILIES, GROUPS, MODELS, SCHEMA, UNLABELED, VARIANTS  # noqa: E402
from common.report import Report, fixed  # noqa: E402
from common.trials import diagnostic, engine_error, everything, executed, rejected  # noqa: E402

T = diagnostic()
COLUMNS = [f for f in FAMILIES if any(f in x for t in T for x in t.families)]


def turns_with(trials, first_only=False):
    """Family -> number of turns with that family."""
    return Counter(f for t in trials for x in (t.families[:1] if first_only else t.families) for f in x)


def table(rows, first_only=False, csv_name=None):
    out = []
    for label, q in rows:
        n = turns_with(q, first_only)
        out.append([label] + [n[f] for f in COLUMNS] + [sum(n[f] for f in COLUMNS), n[UNLABELED]])
    r.table(["Trials"] + COLUMNS + ["all families", "unlabeled turns"], out, csv_name)


MODEL_ROWS = [(MODELS[m], [t for t in T if t.model == m]) for m in MODELS]
r = Report(__file__, "Error families", "What kinds of errors do the models make?",
           "the table \"Error families and their source signals\", part (b) of the figure \"Outcomes and errors per "
           "model\", and section \"Quantitative Error Analysis\"")
r.section("How the families are assigned", """
No turn was annotated by hand or by a model. The numbers are **turns**: a turn whose correction combined contexts of
several families counts once in each of them. Correct results are not counted.

- Response not executed: the family follows from the validator's reason or the MySQL error code
  (`analysis/data/engine_families.csv`): *schema grounding*, *syntax*, *generation*, *aggregation (engine error)*.
- Query executed, but the result was wrong: the family follows from the feedback contexts the evaluator selected
  (`analysis/data/context_families.csv`): *aggregation (wrong result)*, *relational path*, *misleading element*,
  *business filter*, *business term*, *repeated query*. These errors are visible only if the SQL runs.
- *Unlabeled*: the last response of a trial that used up its semantic budget; no correction followed it.

The paper merges the two aggregation columns into one family.""")
turns = [x for t in T for x in t.turns]
failed = [x for t in T for x in t.families if x]
r.section("Turns")
r.bullets([f"Diagnostic tasks: {len(turns)} turns; {sum(map(rejected, turns))} rejected by the validator, "
           f"{sum(map(engine_error, turns))} failed in the database engine, {sum(map(executed, turns))} executed.",
           f"Failed turns: {len(failed)} (" + ", ".join(
               f"{g} {sum(bool(x) for t in T if t.group == g for x in t.families)}" for g in GROUPS)
           + f"), of which {sum(x != {UNLABELED} for x in failed)} have a family and "
           f"{sum(x == {UNLABELED} for x in failed)} are unlabeled.",
           "Failed turns that did not execute: " + ", ".join(
               f"{g} {sum(not executed(x) for t in T if t.group == g for x in t.turns)}" for g in GROUPS) + ".",
           f"With the control queries: {sum(len(t.turns) for t in everything())} turns."])
r.section("All turns, by model")
table(MODEL_ROWS, csv_name="")
r.section("Errors per trial, by model", "The table above divided by the 72 trials, with the aggregation columns merged as "
          "in the figure of the paper.")
merged = [names.SCHEMA, names.SYNTAX, names.GENERATION, "aggregation", names.PATH, names.MISLEADING, names.FILTER,
          names.TERM, names.REPEATED]
rows = []
for label, q in MODEL_ROWS:
    n = turns_with(q)
    n["aggregation"] = n[names.AGG_ENGINE] + n[names.AGG_RESULT]
    rows.append([label] + [fixed(n[f] / 72) for f in merged] + [fixed(sum(n[f] for f in merged) / 72)])
r.table(["Model"] + merged + ["all"], rows, "per_trial")
r.section("First responses, by model")
table(MODEL_ROWS, first_only=True, csv_name="first_responses")
has = lambda t, fams: bool(t.families[0] & set(fams))
r.bullets([f"First responses of the {g} models (of 288) with a business error (filter, term or misleading element): "
           f"{sum(has(t, BUSINESS) for t in T if t.group == g)}; with a schema error: "
           f"{sum(has(t, [SCHEMA]) for t in T if t.group == g)}" for g in GROUPS])
r.section("By prompt variant")
table([(f"{g}, {v}", [t for t in T if t.group == g and t.variant == v]) for g in GROUPS for v in VARIANTS]
      + [(f"all models, {v}", [t for t in T if t.variant == v]) for v in VARIANTS])
r.section("By task group")
table([(f"{g}, {d}1-{d}4 ({name})", [t for t in T if t.group == g and t.task[0] == d])
       for g in GROUPS for d, name in DIFFICULTY.items()]
      + [(f"all models, {d}1-{d}4", [t for t in T if t.task[0] == d]) for d in DIFFICULTY])
r.save()
