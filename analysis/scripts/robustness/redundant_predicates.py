"""Correct queries that omit a condition of the reference query whose removal does not change the result.

Detection is textual: a condition counts as present if its column occurs in the query outside comments (for H1,
`project_completed_at IS NOT NULL`), so a query that uses the column in another way counts as containing it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re  # noqa: E402
from collections import Counter  # noqa: E402

from common.names import GROUPS, VARIANTS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import correct, diagnostic  # noqa: E402

# (task, predicate, pattern, class, explanation by the domain expert)
PREDICATES = [
    ("E1", "project_type = 'project'", r"\bproject_type\b", "legacy data",
     "Other types (ambassador, leader, mentor projects) were run in the past; the application no longer supports "
     "them and they remain only in the database."),
    ("E2", "project_type = 'project'", r"\bproject_type\b", "organizational rule",
     "Only projects of type 'project' have partners."),
    ("M3", "course_active = true", r"\bcourse_active\b", "property of the snapshot",
     "An inactive course with quizzes is possible, but the snapshot has none."),
    ("H1", "project_active = 1", r"\bproject_active\b", "property of the snapshot",
     "A completed project can be deactivated (disqualified), but none completed in 2023/2024 has active members."),
    ("H1", "project_completed_at IS NOT NULL", r"\bproject_completed_at\W+IS\s+NOT\s+NULL", "logical redundancy",
     "Implied by the join on the edition dates."),
    ("H3", "user_active = true", r"\buser_active\b", "property of the snapshot",
     "An inactive teacher with a Facebook login is possible, but the snapshot has none."),
]


def omitted(task, sql):
    sql = re.sub(r"--[^\n]*|/\*.*?\*/", "", sql, flags=re.S)
    return [i for i, p in enumerate(PREDICATES) if p[0] == task and not re.search(p[2], sql, re.I)]


rows, automatic = [], Counter()
for t in diagnostic():
    for when, x in (("first", t.turns[0]), ("final", t.turns[-1])):
        if correct(x):
            om = omitted(t.task, x["sql"])
            rows.append((when, t.variant, t.group, om))
            if when == "final" and x.get("result_evaluation_source") == "expected_result":
                automatic.update(om)

r = Report(__file__, "Reference conditions that do not change the result",
           "Can a query be counted as correct although it omits a business rule?",
           "\"Six of the 39 predicates in the reference queries do not change the result\" in section \"Threats to Validity\"")
r.section("The six conditions", "The kind was assigned by the domain expert. How they were found: "
          "`tools/synthetic_db/predicate_check.md`.")
r.table(["Task", "Condition", "Kind", "Explanation"], [[p[0], f"`{p[1]}`", p[3], p[4]] for p in PREDICATES])
n = lambda when, var, i: sum(x[0] == when and x[1] == var and i in x[3] for x in rows)  # noqa: E731
r.section("Correct queries that omit the condition", "Last column: final queries that omit it and matched a reference "
          "automatically on the production snapshot, which shows that the omission did not change their result.")
r.table(["Task", "Condition", "First responses, low", "high", "Final responses, low", "high", "Matched automatically"],
        [[p[0], f"`{p[1]}`"] + [n(w, v, i) for w in ("first", "final") for v in VARIANTS] + [automatic[i]]
         for i, p in enumerate(PREDICATES)], "")
r.section("Correct queries that omit any of them", "Without the H1 condition that is logically redundant.")
table = []
for w in ("first", "final"):
    for v in VARIANTS:
        for g in GROUPS + ("all models",):
            q = [x for x in rows if x[:2] == (w, v) and g in (x[2], "all models")]
            om = sum(any(PREDICATES[i][3] != "logical redundancy" for i in x[3]) for x in q)
            table.append([w, v, g, len(q), om, len(q) - om])
r.table(["Response", "Prompt", "Models", "Correct", "Omit a condition", "Contain all"], table)
r.text("""
A correct result ended the trial, so these omissions received no correction. "Contain all" is therefore not the
accuracy the models would have reached had the omissions been corrected.

No counterexample rows were added to the synthetic database: the study evaluates answers on the production snapshot, and
the synthetic database reproduces its verdicts. For the conditions classified as properties of the snapshot, a query
without the condition could return a wrong answer on later data.""")
r.save()
