"""Classify column usage from the fill counts produced by column_usage_sql.py.

Input: analysis/data/column_usage_results.csv (table|split|n|n_old|n_new|fill|columns, fill = 'all,old,recent'
counts per non-key column in DDL order; old = created before 2020, recent = from 2024; tables without a
creation date are split by the lowest and highest quarter of the key range). 'columns' is empty, except
for project_data: its 15 metric columns were counted separately, split by the creation date of the
project (query in analysis/data/debt_inventory_db.sql, section 6).
Tables with old rows but no recent ones are reported as legacy. In the others a column is
  never used:  no filled value;
  abandoned:   filled in >= 30 old rows (and >= 20% of them, or any) but in none or <= 2% of recent rows;
  added:       filled in <= 2% of old rows but >= 20% of recent rows;
  sparse:      filled in < 5% of rows overall.
Boolean flags (tinyint) are left out of 'never' and 'sparse', because 0 is a valid value.
Usage: python analysis/scripts/column_usage.py
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, HERE)
from paths import HARNESS, DATA  # noqa: E402
ROOT = HARNESS


def ddl_columns():
    out = {}
    for blk in re.split(r"(?=CREATE TABLE)", open(os.path.join(ROOT, "simplified_ddl.sql"), encoding="utf-8").read())[1:]:
        t = re.match(r"CREATE TABLE `?(\w+)`?", blk).group(1)
        m = re.search(r"PRIMARY KEY \(`(\w+)`\)", blk)
        out[t] = [(c, ty.lower()) for c, ty in re.findall(r"^\s*`(\w+)`\s+(\w+)", blk, re.M) if not m or c != m.group(1)]
    return out


def main():
    cols = ddl_columns()
    res = {k: [] for k in ("legacy", "never", "abandoned", "added", "sparse")}
    examined = active = 0
    for line in open(os.path.join(DATA, "column_usage_results.csv"), encoding="utf-8").read().splitlines()[1:]:
        t, split, n, n_old, n_new, fill, subset = line.split("|")
        n, n_old, n_new = int(n), int(n_old), int(n_new)
        vals = [tuple(map(int, v.split(","))) for v in fill.split(";")]
        tcols = cols[t]
        if subset:
            types = dict(tcols)
            tcols = [(c, types[c]) for c in subset.split(",")]
        assert len(vals) == len(tcols), t
        if split.startswith("date") and n_old and not n_new:
            res["legacy"].append(f"{t} ({n})")
            continue
        active += 1
        for (c, ty), (a, o, w) in zip(tcols, vals):
            examined += 1
            flag = ty == "tinyint"
            name = f"{t}.{c}"
            if a == 0:
                if not flag:
                    res["never"].append(name)
                continue
            if n_old >= 50 and n_new >= 50:
                ro, rw = o / n_old, w / n_new
                if o >= 30 and rw <= 0.02 and (ro >= 0.2 or w == 0):
                    res["abandoned"].append(f"{name} ({ro:.0%} -> {rw:.0%})")
                    continue
                if ro <= 0.02 and rw >= 0.2:
                    res["added"].append(f"{name} ({ro:.0%} -> {rw:.0%})")
                    continue
            if a / n < 0.05 and not flag:
                res["sparse"].append(f"{name} ({a / n:.1%})")
    print(f"Columns examined in active tables: {examined} in {active} tables")
    for k, v in res.items():
        print(f"\n{k} ({len(v)}): " + ", ".join(v))


if __name__ == "__main__":
    main()
