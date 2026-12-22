"""Correction uptake: does the next response follow the expert's correction?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re  # noqa: E402
from collections import Counter  # noqa: E402

from common.names import FILTER, GROUPS, MISLEADING, MODELS, PATH, AGG_RESULT, REPEATED, SCHEMA, TERM  # noqa: E402
from common.report import Report, percent, share  # noqa: E402
from common.trials import context_family, diagnostic, resent_unchanged, sql_of  # noqa: E402
from common.uptake import NOT_EXECUTED, OUTCOMES, TAKEN_UP, UNDETERMINED, determined, uses  # noqa: E402

ALL = uses(diagnostic())
U = determined(ALL)
FAM = context_family()
FAMILIES = [FILTER, TERM, MISLEADING, PATH, AGG_RESULT, REPEATED]
of = lambda q, o: sum(u.outcome == o for u in q)  # noqa: E731
group = lambda g, q=U: [u for u in q if u.trial.group == g]  # noqa: E731

r = Report(__file__, "Correction uptake", "Do the models follow the corrections of the expert?",
           "the paragraph on correction uptake in section \"Quantitative Error Analysis\"")
r.section("Definition", """
Each use of a feedback context is judged by the next response:

- **taken up**: the trial was solved, or a changed query executed and the same context was not needed again;
- **same context needed again**: the query executed, but the evaluator had to select the same context again;
- **query resent unchanged**: the incorrect query was resent, and the evaluator selected other contexts (usually CTX-014,
  "the query is unchanged");
- **next query not executable**: rejected by the validator or failed in the engine. This counts as not taken up, even if
  the query contains the requested condition (see the bounds below).

Uses followed by the last, uncorrected response of a trial cannot be judged and are left out.""")
r.section("Uptake by model group and error family")
rows = []
for g in GROUPS:
    for f in FAMILIES + ["all"]:
        q = [u for u in group(g) if f in ("all", FAM[u.context])]
        rows.append([g, f, len(q)] + [f"{of(q, o)} ({percent(of(q, o), len(q))})" for o in OUTCOMES])
r.table(["Models", "Family", "Uses"] + OUTCOMES, rows)
r.csv(["models", "family", "uses"] + OUTCOMES,
      [[g, f, sum(of(q, o) for o in OUTCOMES)] + [of(q, o) for o in OUTCOMES] for g in GROUPS for f in FAMILIES
       for q in [[u for u in group(g) if FAM[u.context] == f]]])

r.section("Bounds by model", "Lower bound: uptake as defined above. Upper bound: as if every non-executable next query had "
          "followed the correction. Last column: only uses after which the next query executed.")
rows = [[name, len(q), of(q, TAKEN_UP), of(q, NOT_EXECUTED), percent(of(q, TAKEN_UP), len(q)),
         percent(of(q, TAKEN_UP) + of(q, NOT_EXECUTED), len(q)),
         share(of(q, TAKEN_UP), len(q) - of(q, NOT_EXECUTED))]
        for name, q in [(g, group(g)) for g in GROUPS]
        + [(MODELS[m], [u for u in U if u.trial.model == m]) for m in MODELS]]
r.table(["Models", "Uses", "Taken up", "Next query not executable", "Lower bound", "Upper bound",
         "Taken up, if the next query executed"], rows, "bounds")
r.text("Confidence intervals: `../robustness/results_without_repairs.md`.")

lost = [u for u in U if u.outcome == NOT_EXECUTED]
schema = lambda u: SCHEMA in u.trial.families[u.turn + 1]  # noqa: E731
r.section("Checks")
r.bullets(
    [f"{g}: {len(group(g, lost))} uses were followed by a non-executable response "
     f"({len({(u.trial.name, u.turn) for u in group(g, lost)})} distinct responses), {sum(map(schema, group(g, lost)))} of "
     "them with an invalid schema reference." for g in GROUPS]
    + [f"{g}: {len(q)} uses cannot be judged; in {again} of them the last query was the previous one unchanged. Counting "
       f"these as not taken up: {share(of(group(g), TAKEN_UP), len(group(g)) + again)}."
       for g in GROUPS for q in [[u for u in group(g, ALL) if u.outcome == UNDETERMINED]]
       for again in [sum(resent_unchanged(u.trial.turns[u.turn], u.trial.turns[u.turn + 1]) for u in q)]]
    + ["Without CTX-029 and CTX-061, whose wording can be misread: " + "; ".join(
        f"{g} {share(of(q, TAKEN_UP), len(q))}" for g in GROUPS
        for q in [[u for u in group(g) if u.context not in ("CTX-029", "CTX-061")]]) + "."])

FILTERS = {
    "CTX-004": ("active project", r"[\w.`]*\bproject_active`?\s*(?:=|is\b)\s*\w+"),
    "CTX-005": ("completed project", r"[\w.`]*\bproject_completed(?:_at)?`?\s*(?:between\b|is\b|>=|=|<)\s*[\w'.]+(?:\s+null)?"),
    "CTX-007": ("project of type 'project'",
                r"[\w.`]*\b(?:project_type|base_type_name|type_name)`?\s*(?:=|in\b|like\b)\s*\(?\s*[\w'.]+"),
    "CTX-011": ("active user", r"[\w.`]*\buser_active`?\s*(?:=|is\b)\s*\w+"),
}
r.section("Simple filters: did non-executable queries at least try to follow the correction?", """
Uses of four contexts followed by a non-executable response.

- The four contexts were chosen after the runs, because each asks for one condition that can be recognized in the SQL.
- Detection by regular expressions (`FILTERS` in the script). *Tried* means that the new query contains more matching
  conditions than the corrected one.
- It is an attempt, not a correct condition: it also counts if the condition refers to the wrong table, e.g.
  `t.user_active = 1` with `t` = `teachers` (E4_low EuroLLM r3, turn 2), although the column belongs to `users`.""")
tried, cases = Counter(), []
for u in lost:
    if u.context in FILTERS:
        pattern, g = FILTERS[u.context][1], u.trial.group
        before, after = (re.findall(pattern, sql_of(u.trial.turns[u.turn + k]), re.I) for k in (0, 1))
        added = len(after) > len(before)
        for c in (u.context, "all"):
            tried[g, c, "n"] += 1
            tried[g, c, "tried"] += added
            tried[g, c, "schema"] += added and schema(u)
        cases.append([g, u.context, u.trial.label, u.turn + 2, "yes" if added else "no",
                      "; ".join(dict.fromkeys(re.sub(r"\s+", " ", x) for x in after)), u.trial.name])
r.table(["Context", "Requested condition"] + [f"{g}: tried" for g in GROUPS],
        [[c, FILTERS[c][0] if c in FILTERS else ""] + [f"{tried[g, c, 'tried']}/{tried[g, c, 'n']}" for g in GROUPS]
         for c in list(FILTERS) + ["all"]])
r.text("Attempts that failed on an invalid schema reference: " + "; ".join(
    f"{g} {tried[g, 'all', 'schema']} of {tried[g, 'all', 'tried']}" for g in GROUPS)
    + ". Every case is listed in `correction_uptake__simple_filters.csv`.")
r.csv(["models", "context", "trial", "turn", "tried", "matching_conditions", "log"],
      sorted(cases, key=lambda x: (x[0], x[1], x[4], x[6], x[3])), "simple_filters")
r.save()
