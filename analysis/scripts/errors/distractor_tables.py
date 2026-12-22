"""Use of legacy, empty and superseded tables, which no reference query needs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402

import sqlglot  # noqa: E402
from sqlglot import exp  # noqa: E402

from common.names import MODELS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import diagnostic, sql_of  # noqa: E402

DISTRACTORS = {
    "legacy": """old_files old_prizes old_projects old_projects_meta old_schools old_users projects_history
        projects_history_members users_history_prizes virtual_money_history user_partners invitations invitations_usage
        notification news landings reason_unsubscribe payments alumn_info projects_members_points feedback email""".split(),
    "empty": """course_price_tiers events_visits facebook_shares hr_favorite_alumns hr_selected_alumns
        pitch_contest_requests project_leader projects_files schools_ambassadors_stats system_notifications tokens""".split(),
    "superseded": ["removes", "resignations", "projects_requests"]}
assert len(DISTRACTORS["legacy"]) == 22 and len(DISTRACTORS["empty"]) == 11


def tables_of(sql):
    try:
        return {x.name.lower() for x in sqlglot.parse_one(sql, read="mysql").find_all(exp.Table)}
    except Exception:  # noqa: BLE001 - unparsable queries are searched as text
        return {w.lower() for w in re.findall(r"(?:from|join)\s+`?(\w+)", sql, re.I)}


queries, hits, trials, used, any_hit = Counter(), Counter(), defaultdict(set), Counter(), Counter()
for t in diagnostic():
    for x in t.turns:
        if sql_of(x):
            queries[t.model] += 1
            names = tables_of(sql_of(x))
            any_hit[t.model] += any(names & set(v) for v in DISTRACTORS.values())
            for kind, listed in DISTRACTORS.items():
                if names & set(listed):
                    hits[t.model, kind] += 1
                    trials[t.model, kind].add(t.name)
                    used.update((kind, k) for k in names & set(listed))

r = Report(__file__, "Distractor tables", "Do the models use the obsolete and empty tables that were left in the schema?",
           "the sentence on obsolete and empty structures in section \"Quantitative Error Analysis\"")
r.section("Queries that use a distractor table", "Responses with extracted SQL, in brackets the number of trials. The tables "
          "are listed in the script (`DISTRACTORS`); their kinds are those of the schema-debt inventory.")
rows = [[MODELS[m], queries[m]] + [f"{hits[m, k]} ({len(trials[m, k])} trials)" for k in DISTRACTORS] + [any_hit[m]]
        for m in MODELS]
r.table(["Model", "Queries"] + [f"with a {k} table" if k != "empty" else "with an empty table" for k in DISTRACTORS]
        + ["with any of them"], rows + [["All models", sum(queries.values())]
        + [str(sum(hits[m, k] for m in MODELS)) for k in DISTRACTORS] + [sum(any_hit.values())]], "")
r.section("Tables used")
r.table(["Table", "Kind", "Queries"], [[f"`{k}`", kind, v] for (kind, k), v in used.most_common()])
r.save()
