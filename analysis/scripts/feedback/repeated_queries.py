"""Queries resent unchanged, and corrections that had to be repeated."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collections import Counter  # noqa: E402

from common.names import GROUPS, GROUP_OF, MODELS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import diagnostic, sql_of  # noqa: E402

pairs, after_engine_error, runs, runs_to_end, reselected, any_reselected = (Counter() for _ in range(6))
after_gap = 0
UNCHANGED = "CTX-014"  # "the query is unchanged": no business correction
for t in diagnostic():
    sql, run = [sql_of(x) for x in t.turns], 1
    for i in range(1, len(sql) + 1):
        if i < len(sql) and sql[i - 1] and sql[i - 1] == sql[i]:
            pairs[t.model] += 1
            after_engine_error[t.model] += t.turns[i - 1].get("compiled") is False
            run += 1
            continue
        if run > 1:
            runs[t.model] += 1
            runs_to_end[t.model] += i == len(sql)
        run = 1
    last, again, gap = {}, set(), False
    for i, cids in enumerate(t.contexts):
        for c in cids:
            if c in last:
                again.add(c)
                gap |= any(t.contexts[j] and c not in t.contexts[j] for j in range(last[c] + 1, i))
            last[c] = i
    reselected[t.model] += bool(again - {UNCHANGED})
    any_reselected[t.model] += bool(again)
    after_gap += gap

r = Report(__file__, "Repeated queries and corrections", "How often do the models resend the same query, and how often must the "
           "expert repeat a correction?", "the last paragraph of section \"Qualitative Analysis of Failure Modes\"")
r.section("By model", "*Resent*: a response with exactly the SQL of the previous response, whether or not it executed. *Run*: "
          "a series of identical queries in consecutive responses. *Correction repeated*: the same context was selected "
          "twice in the trial. As in the paper, CTX-014 is left out, because it only says that the query is unchanged; the "
          "last column includes it.")
COUNTERS = (pairs, after_engine_error, runs, runs_to_end, reselected, any_reselected)
r.table(["Model", "Resent queries", "of these, after an engine error", "Runs", "Runs until the end of the trial",
         "Trials in which a correction was repeated", "with CTX-014 counted"],
        [[MODELS[m]] + [c[m] for c in COUNTERS] for m in MODELS]
        + [[f"all {g}"] + [sum(c[m] for m in MODELS if GROUP_OF[m] == g) for c in COUNTERS] for g in GROUPS], "")
r.bullets([f"Trials in which a correction was repeated after an intervening correction without it: {after_gap}.",
           "The error family *repeated query* (`../errors/error_families.md`) counts a resent query only if it executed and "
           "the evaluator answered with CTX-014."])
r.save()
