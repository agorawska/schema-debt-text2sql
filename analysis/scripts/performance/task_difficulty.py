"""What makes a task difficult? Structure of the reference queries and number of schema-debt forms per task."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re  # noqa: E402

import sqlglot  # noqa: E402
from sqlglot import exp  # noqa: E402

from common.names import HARNESS, TASKS  # noqa: E402
from common.report import Report  # noqa: E402
from common.stats import permutation_p, spearman  # noqa: E402
from common.trials import diagnostic  # noqa: E402

# Spider 1.0 hardness from a manual count of evaluation.py components (audit spreadsheet);
# H4 and M3 are conditional (derived tables, division), M4 is outside the Spider grammar.
SPIDER_HARDNESS = {"E1": "hard", "E2": "extra", "E3": "hard", "E4": "extra", "M1": "extra", "M2": "extra",
                   "M3": "hard*", "M4": "hard*", "H1": "hard", "H2": "hard", "H3": "medium", "H4": "hard*"}
HARD_RANK = {"medium": 1, "hard": 2, "extra": 3}


def declared_fks(ddl):
    fks = set()
    for blk in re.split(r"(?=CREATE TABLE)", ddl)[1:]:
        t = re.match(r"CREATE TABLE `?(\w+)`?", blk).group(1)
        for m in re.finditer(r"FOREIGN KEY \(`?(\w+)`?\) REFERENCES `?(\w+)`? \(`?(\w+)`?\)", blk):
            fks.add(frozenset({(t, m.group(1)), (m.group(2), m.group(3))}))
    return fks


def depth(node, d=0):
    best = d
    for s in node.iter_expressions():
        if isinstance(s, exp.Select):
            best = max(best, depth(s, d + 1))
        else:
            best = max(best, depth(s, d))
    return best


def metrics(sql, fks):
    tree = sqlglot.parse_one(sql, read="mysql")
    alias = {t.alias_or_name: t.name for t in tree.find_all(exp.Table)}
    tables = {t.name for t in tree.find_all(exp.Table)}
    joins = list(tree.find_all(exp.Join))
    subqueries = [s for s in tree.find_all(exp.Select) if s is not tree]
    where = tree.find(exp.Where)
    preds = 0
    if where:
        preds = len([c for c in where.find_all(exp.Predicate)])
    aggs = len(list(tree.find_all(exp.AggFunc)))
    undeclared = []
    for j in joins:
        on = j.args.get("on")
        if on is None:
            continue
        for eq in on.find_all(exp.EQ):
            l, r = eq.left, eq.right
            if isinstance(l, exp.Column) and isinstance(r, exp.Column):
                if l.table not in alias or r.table not in alias:
                    continue  # derived table (subquery alias): no FK can be declared
                a = (alias[l.table], l.name)
                b = (alias[r.table], r.name)
                if frozenset({a, b}) not in fks:
                    undeclared.append(f"{a[0]}.{a[1]} = {b[0]}.{b[1]}")
        if on.find(exp.Between):
            undeclared.append("temporal BETWEEN join")
    return dict(tables=len(tables), joins=len(joins), subqueries=len(subqueries),
                nesting=depth(tree), predicates=preds, aggregates=aggs,
                tokens=len(sql.split()), undeclared=undeclared)


# Schema debt per task: undocumented rules, and the column "Schema debt" of the task table in the paper.
DEBT = {
    "undocumented rules": TASKS,
    "duplicated attributes": ["E1", "E3", "M1"],
    "legacy tables": ["E1", "E2", "E3", "M1", "M2", "M4", "H1"],
    "empty tables": ["E3"],
    "missing or incomplete foreign keys": ["E2", "M1", "M4", "H2", "H4"],
    "abandoned, added or unused columns": ["E2", "M1", "H2", "H3"],
    "stale or misleading attributes": ["H1", "H4"],
    "relation only via temporal ranges": ["H1"]}
UNUSED = {"legacy tables", "empty tables"}  # no reference query needs them
FK_OF_LEGACY = {"E2", "M1", "M4"}           # the missing foreign keys are those of the legacy tables
NARROW = [{k for k in v if not (f.startswith("missing") and k in FK_OF_LEGACY)} for f, v in DEBT.items() if f not in UNUSED]
SCORES = {"all forms (used in the paper)": [sum(k in v for v in DEBT.values()) for k in TASKS],
          "without legacy and empty tables": [sum(k in v for f, v in DEBT.items() if f not in UNUSED) for k in TASKS],
          "also without foreign keys missing in legacy tables": [sum(k in v for v in NARROW) for k in TASKS]}

first = [sum(t.first_solved for t in diagnostic() if t.task == k) for k in TASKS]
fks = declared_fks((HARNESS / "simplified_ddl.sql").read_text(encoding="utf-8"))
M = [metrics((HARNESS / "ground_truth" / f"{k}.sql").read_text(encoding="utf-8"), fks) for k in TASKS]

r = Report(__file__, "What makes a task difficult", "Is first-attempt success related to schema debt or to the structure of the "
           "query?", "the correlations in section \"Success by Task Complexity\"",
           "the 12 diagnostic tasks and the first responses of all models (48 per task)")
r.text("With 12 tasks, only large correlations are meaningful; the results are exploratory.")
r.section("Schema debt per task")
r.table(["Form of schema debt"] + TASKS, [[f] + ["x" if k in v else "" for k in TASKS] for f, v in DEBT.items()])
r.section("Number of debt forms and first-attempt success", "Spearman's rho with a two-sided permutation p (100,000 permutations). "
          "The association is negative under every definition, but its size depends on whether tables that no reference query "
          "needs are counted. Last row: E = 0, M = 1, H = 2.")
labels = ["EMH".index(k[0]) for k in TASKS]
r.table(["Per task"] + TASKS + ["rho", "p"],
        [["Solved by the first response (of 48)"] + first + ["", ""]]
        + [[f"Debt forms: {name}" if name in SCORES else name] + v
           + [f"{spearman(v, first):.2f}", f"{permutation_p(v, first):.3f}"]
           for name, v in [*SCORES.items(), ("Difficulty group", labels)]], "")
r.section("Structure of the reference queries", "Spider 1.0 hardness was counted by hand from the components of its evaluation "
          "script; * marks conditional values (derived tables, division) and M4, which is outside the Spider grammar. All "
          "queries are \"easy\" under Spider 2.0 (fewer than 80 tokens). *Undeclared joins*: join conditions without a declared "
          "foreign key.")
COLS = ["tables", "joins", "subqueries", "nesting", "predicates", "aggregates", "tokens"]
r.table(["Task"] + COLS + ["Spider 1.0", "Undeclared joins", "Solved by the first response (of 48)"],
        [[k] + [m[c] for c in COLS] + [SPIDER_HARDNESS[k], "; ".join(m["undeclared"]) or "-", n]
         for k, m, n in zip(TASKS, M, first)], "query_structure")
r.text("Correlation with first-attempt success:")
metric = {c: [m[c] for m in M] for c in COLS}
metric["Spider 1.0 hardness"] = [HARD_RANK[SPIDER_HARDNESS[k].rstrip("*")] for k in TASKS]
metric["undeclared joins"] = [len(m["undeclared"]) for m in M]
r.table(["Metric", "rho"], [[k, f"{spearman(v, first):.2f}"] for k, v in metric.items()])
r.section("Challenges by task group", "Assigned by hand from the reference queries.")
r.table(["Challenge", "Domain interpretation (E1-E4)", "Data joining (M1-M4)", "Misleading columns (H1-H4)"], [
    ["Undocumented business term", "yes", "yes", "yes"],
    ["Multi-hop path, bridge tables, attribute choice", "-", "yes", "yes"],
    ["Misleading schema element", "-", "(M1)", "yes"],
    ["Tables joined", "2-3", "2-4", "2-3 (+ subqueries)"],
    ["Join type", "equi", "equi, EXISTS", "equi, temporal, subquery"],
    ["Aggregation", "COUNT", "SUM, AVG, ratio", "COUNT(DISTINCT), AVG"]])
r.save()
