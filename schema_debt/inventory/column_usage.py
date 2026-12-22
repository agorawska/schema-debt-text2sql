"""Which columns were abandoned, added later or never used? Classification of the fill counts in column_usage_counts.csv.

Input: table|split|n|n_old|n_new|fill|columns. fill = 'all,old,recent' counts per non-key column in DDL order. 'columns' is
empty, except for project_data: its 15 metric columns were counted separately, split by the creation date of the project
(production_queries.sql, section 6). The counts come from the production database (column_usage_sql.py).

Usage: uv run python schema_debt/inventory/column_usage.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "analysis" / "scripts"))

import re  # noqa: E402

from common.report import Report, percent  # noqa: E402

CLASSES = {"abandoned": "filled in at least 30 old rows, but in none or at most 2% of the recent rows (in the latter case, "
                        "at least 20% of the old rows)",
           "added": "filled in at most 2% of the old rows, but in at least 20% of the recent rows",
           "never used": "no filled value; boolean flags are left out, because 0 is a valid value",
           "sparse": "filled in less than 5% of all rows; boolean flags are left out"}


def ddl_columns():
    out = {}
    ddl = (REPO / "harness" / "simplified_ddl.sql").read_text(encoding="utf-8")
    for blk in re.split(r"(?=CREATE TABLE)", ddl)[1:]:
        t = re.match(r"CREATE TABLE `?(\w+)`?", blk).group(1)
        m = re.search(r"PRIMARY KEY \(`(\w+)`\)", blk)
        out[t] = [(c, ty.lower()) for c, ty in re.findall(r"^\s*`(\w+)`\s+(\w+)", blk, re.M) if not m or c != m.group(1)]
    return out


def classify(n, n_old, n_new, a, o, w, flag):
    if a == 0:
        return None if flag else "never used"
    if n_old >= 50 and n_new >= 50:
        if o >= 30 and w / n_new <= 0.02 and (o / n_old >= 0.2 or w == 0):
            return "abandoned"
        if o / n_old <= 0.02 and w / n_new >= 0.2:
            return "added"
    return "sparse" if a / n < 0.05 and not flag else None


def main():
    cols, rows, legacy, examined, active = ddl_columns(), [], [], 0, 0
    for line in (HERE / "column_usage_counts.csv").read_text(encoding="utf-8").splitlines()[1:]:
        t, split, n, n_old, n_new, fill, subset = line.split("|")
        n, n_old, n_new = int(n), int(n_old), int(n_new)
        vals = [tuple(map(int, v.split(","))) for v in fill.split(";")]
        tcols = [(c, dict(cols[t])[c]) for c in subset.split(",")] if subset else cols[t]
        assert len(vals) == len(tcols), t
        if split.startswith("date") and n_old and not n_new:
            legacy.append([f"`{t}`", n])
            continue
        active += 1
        for (c, ty), (a, o, w) in zip(tcols, vals):
            examined += 1
            if kind := classify(n, n_old, n_new, a, o, w, ty == "tinyint"):
                rows.append([kind, t, c, percent(a, n, 1), percent(o, n_old), percent(w, n_new)])
    r = Report(__file__, "Column usage over time", "Which columns were abandoned, added later or never used?",
               "the row on abandoned, added and unused columns in the inventory of schema debt",
               "all tables of the production database with at least 1,000 rows; aggregate counts only", HERE)
    r.section("Definitions", "Old rows date from before 2020, recent rows from 2024 onward. Tables without a creation date are "
              "split into the lowest and highest quarter of the key range. A value is filled if it is not NULL, not an empty "
              "string and, for numbers, positive.")
    r.table(["Class", "Columns", "Definition"], [[k, sum(x[0] == k for x in rows), v] for k, v in CLASSES.items()])
    r.text(f"Examined: {examined} columns in {active} tables. "
           "The paper counts the abandoned, added and never used columns, not the sparse ones.")
    rows.sort(key=lambda x: list(CLASSES).index(x[0]))
    for k in CLASSES:
        r.section(k.capitalize())
        r.table(["Table", "Column", "Filled, all rows", "Old rows", "Recent rows"], [x[1:] for x in rows if x[0] == k])
    r.csv(["class", "table", "column", "filled_all", "filled_old", "filled_recent"], rows)
    r.section("Tables with old rows but no recent ones", "Left out above, because the whole table is no longer used.")
    r.table(["Table", "Rows"], sorted(legacy, key=lambda x: -x[1]))
    r.save()


if __name__ == "__main__":
    main()
