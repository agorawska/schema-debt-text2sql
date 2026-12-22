"""Automatically countable part of the schema-debt inventory (simplified_ddl.sql).

Counts: empty tables (from a row-count export), legacy copies of current entities
(tables prefixed old_), identifier-like columns (*_id) that are neither primary nor
declared foreign keys, and column names shared by projects and project_data.
Legacy or misleading attributes and undocumented conventions cannot be detected
from the DDL; they are listed from expert knowledge in the paper.

Usage: uv run python analysis/scripts/debt_inventory.py --row-counts row_counts.json
       (row_counts.json: [{"table_name": ..., "row_count": ...}, ...] exported from the database)
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, HERE)
from paths import HARNESS, RESULTS  # noqa: E402
ROOT = HARNESS


def parse(ddl):
    cols, pk, fk = {}, {}, {}
    for blk in re.split(r"(?=CREATE TABLE)", ddl)[1:]:
        t = re.match(r"CREATE TABLE `?(\w+)`?", blk).group(1)
        cols[t] = [m.group(1) for m in re.finditer(r"^\s*`(\w+)`\s+\w", blk, re.M)]
        m = re.search(r"PRIMARY KEY \(([^)]*)\)", blk)
        pk[t] = set(re.findall(r"`(\w+)`", m.group(1))) if m else set()
        # every column of a foreign key, including composite keys such as (stage_id, course_id)
        fk[t] = {c for m in re.finditer(r"FOREIGN KEY \(([^)]*)\)", blk) for c in re.findall(r"\w+", m.group(1))}
    return cols, pk, fk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--row-counts", required=True)
    ap.add_argument("--out", default=os.path.join(RESULTS, "debt_inventory.md"))
    args = ap.parse_args()
    cols, pk, fk = parse(open(os.path.join(ROOT, "simplified_ddl.sql"), encoding="utf-8").read())
    rows = {d["table_name"]: d["row_count"] for d in json.load(open(args.row_counts, encoding="utf-8"))}
    empty = sorted(t for t in cols if rows.get(t, 0) == 0)
    old = sorted(t for t in cols if t.startswith("old_"))
    undeclared = sorted((t, c) for t in cols for c in cols[t]
                        if re.search(r"(^|_)id$|_id_", c) and c not in pk[t] and c not in fk[t])
    dup = sorted(set(cols["projects"]) & set(cols["project_data"]) - {"project_id"})
    out = ["# Schema-debt inventory (automatic part)", "",
           f"- Tables: {len(cols)}, columns: {sum(map(len, cols.values()))}",
           f"- Empty tables ({len(empty)}): {', '.join(empty)}",
           f"- Legacy copies of current entities ({len(old)}): "
           + ", ".join(f"{t} ({rows.get(t, 0)} rows)" for t in old),
           f"- Identifier-like columns without a declared FK ({len(undeclared)}): "
           + ", ".join(f"{t}.{c}" for t, c in undeclared),
           f"- Columns shared by projects and project_data ({len(dup)}): {', '.join(dup)}"]
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
