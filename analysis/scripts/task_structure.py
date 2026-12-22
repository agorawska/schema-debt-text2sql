"""Structural metrics and debt exposure of the 12 ground-truth queries.

For each task (ground_truth/<ID>.sql): tables, joins, subqueries and nesting depth,
WHERE predicates, aggregates, whitespace tokens (Spider 2.0 difficulty uses < 80 tokens
for easy), Spider 1.0 hardness (manual audit, see SPIDER_HARDNESS), and join conditions
that are not backed by a declared foreign key in simplified_ddl.sql. First-attempt
success over all 8 models (out of 48) is taken from the logs, and Spearman's rank
correlation between each metric and first-attempt success is reported (n = 12, so
only large correlations are meaningful).

Usage: uv run python analysis/scripts/task_structure.py [--out analysis/results/task_structure.md]
"""
import argparse
import collections
import glob
import json
import os
import re

import sqlglot
from sqlglot import exp

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, HERE)
from paths import REPO, HARNESS, RESULTS  # noqa: E402
ROOT = HARNESS
TASKS = ["E1", "E2", "E3", "E4", "M1", "M2", "M3", "M4", "H1", "H2", "H3", "H4"]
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


def first_attempt():
    c = collections.Counter()
    for path in glob.glob(os.path.join(REPO, "logs", "badanie_[EMH]*", "state.json")):
        task = re.match(r"badanie_([EMH]\d)_", os.path.basename(os.path.dirname(path))).group(1)
        t = json.load(open(path, encoding="utf-8"))["turns"][0]
        c[task] += t.get("compiled") is True and t.get("result_matches") is True
    return c


def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(RESULTS, "task_structure.md"))
    args = ap.parse_args()
    fks = declared_fks(open(os.path.join(ROOT, "simplified_ddl.sql"), encoding="utf-8").read())
    fa = first_attempt()
    rows = {t: metrics(open(os.path.join(ROOT, "ground_truth", f"{t}.sql"), encoding="utf-8").read(), fks)
            for t in TASKS}
    cols = ["tables", "joins", "subqueries", "nesting", "predicates", "aggregates", "tokens"]
    out = ["# Structure of the ground-truth queries", "",
           "| Task | " + " | ".join(cols) + " | Spider 1.0 | Undeclared join conditions | First attempt (/48) |",
           "|" + "---|" * (len(cols) + 4)]
    for t in TASKS:
        r = rows[t]
        out.append(f"| {t} | " + " | ".join(str(r[c]) for c in cols)
                   + f" | {SPIDER_HARDNESS[t]} | {'; '.join(r['undeclared']) or '-'} | {fa[t]} |")
    out += ["", "Spider 1.0 hardness: manual count of evaluation.py components; * conditional (derived tables, "
            "division) or outside the Spider grammar (M4). All queries are 'easy' under Spider 2.0 (< 80 tokens).", "",
            "## Spearman correlation with first-attempt success (n = 12)", "", "| Metric | rho |", "|---|---|"]
    y = [fa[t] for t in TASKS]
    for c in cols:
        out.append(f"| {c} | {spearman([rows[t][c] for t in TASKS], y):.2f} |")
    out.append(f"| Spider 1.0 hardness | {spearman([HARD_RANK[SPIDER_HARDNESS[t].rstrip('*')] for t in TASKS], y):.2f} |")
    out.append(f"| undeclared joins | {spearman([len(rows[t]['undeclared']) for t in TASKS], y):.2f} |")
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
