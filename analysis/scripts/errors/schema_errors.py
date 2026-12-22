"""Invalid table and column references: do the names exist elsewhere in the schema, and are they repeated?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402

from common.names import GROUPS, MODELS, SCHEMA, SELF, TASKS, VARIANTS  # noqa: E402
from common.report import Report, share  # noqa: E402
from common.stats import task_test  # noqa: E402
from common.schema_reference import KINDS, invalid_reference  # noqa: E402
from common.trials import diagnostic, rejected  # noqa: E402

T = diagnostic()
AFTER = ["same invalid reference", "another invalid reference", "no invalid reference"]

kinds, after, tables = Counter(), Counter(), Counter()
for t in T:
    refs = [invalid_reference(x) for x in t.turns]
    for name, kind in refs:
        if name:
            kinds[t.model, kind] += 1
            if kind == KINDS[2]:
                tables[name.split(".")[-1]] += 1
    for (a, _), (b, _) in zip(refs, refs[1:]):
        if a:
            after[t.group, AFTER[0] if a == b else AFTER[1] if b else AFTER[2]] += 1

r = Report(__file__, "Schema errors", "Which invalid tables and columns do the models use, and do they repeat them?",
           "section \"Valid SQL Rate and Syntactic Adherence\", and the results on schema errors by prompt variant in "
           "section \"Quantitative Error Analysis\"")
r.section("Invalid references by kind", "Turns that failed with MySQL error 1054 (unknown column) or 1146 (unknown table). "
          "*Existing column*: a column of this name exists in the DDL, but not in the table the query takes it from.")
rows = [[MODELS[m]] + [kinds[m, k] for k in KINDS] + [sum(kinds[m, k] for k in KINDS)] for m in MODELS]
r.table(["Model"] + KINDS + ["all"], rows + [["All models"] + [sum(x[i] for x in rows) for i in range(1, 5)]], "")
r.text("Unknown tables used most often: " + ", ".join(f"`{k}` ({v})" for k, v in tables.most_common(8)) + ".")
r.section("The next response after an invalid reference")
r.table(["Models"] + AFTER, [[g] + [share(after[g, k], sum(after[g, x] for x in AFTER)) for k in AFTER] for g in GROUPS])

r.section("First responses by prompt variant", "First responses (of 144 per group and variant) with a schema error. A response "
          "rejected by the validator is not executed, so the rejection can hide a schema error.")
is_schema = lambda t: SCHEMA in t.families[0]  # noqa: E731
is_rejected = lambda t: rejected(t.turns[0])  # noqa: E731
SETS = [(g, [t for t in T if t.group == g]) for g in GROUPS]
SETS += [(f"{SELF} without Bielik", [t for t in SETS[1][1] if t.model != "bielik"])]
per_task = lambda q, key, v: [sum(key(t) for t in q if t.task == k and t.variant == v) for k in TASKS]  # noqa: E731
r.table(["Models", "Schema errors, low", "high", "Rejected by the validator, low", "high"],
        [[name] + [f"{sum(per_task(q, key, v))}/{len(q) // 2}" for key in (is_schema, is_rejected) for v in VARIANTS]
         for name, q in SETS])
r.bullets([f"{name}, high vs. low: " + task_test([h - x for h, x in zip(per_task(q, is_schema, "high"),
                                                                       per_task(q, is_schema, "low"))], len(q) // 24) + "."
           for name, q in SETS[1:]])
r.text("Self-deployed models, first responses that were not rejected, by the number of tables in the query:")
size = defaultdict(list)
for t in SETS[1][1]:
    if not is_rejected(t) and t.turns[0].get("sql"):
        k = len({w.lower() for w in re.findall(r"\b(?:from|join)\s+`?(\w+)", t.turns[0]["sql"], re.I)})
        size[min(k, 4), t.variant].append(is_schema(t))
r.table(["Tables in the query", "Schema errors, low", "high"],
        [["4 or more" if k == 4 else k] + [f"{sum(size[k, v])}/{len(size[k, v])}" for v in VARIANTS] for k in range(1, 5)])
r.save()
