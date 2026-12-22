"""Generate SQL that compares column fill rates between old and recent rows of every table.

A value counts as filled when value > '' holds: not NULL, not an empty string and, for numbers, positive.
Old rows: created before 2020-01-01; recent rows: created from 2024-01-01 (creation column chosen
by name). Tables without a creation column are split by the integer primary key: the lowest and
highest quarter of the key range. Each query returns one row per table with the share of filled
values (all, old, recent) as counts 'all,old,recent' per column, separated by ';' in the column order\nwritten to the matching .cols file.

Usage: python analysis/scripts/column_usage_sql.py OUTDIR row_counts.json
       (one .sql and .cols file per batch of tables with at least MIN_ROWS rows)
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import HARNESS  # noqa: E402
MIN_ROWS = 1000  # smaller tables are dictionaries or configuration
DATE_PREF = [r"(^|_)created_at$", r"_created_at$", r"create_date$", r"created", r"_date$", r"_time$", r"_at$"]


def parse(ddl):
    tabs = {}
    for blk in re.split(r"(?=CREATE TABLE)", ddl)[1:]:
        t = re.match(r"CREATE TABLE `?(\w+)`?", blk).group(1)
        cols = re.findall(r"^\s*`(\w+)`\s+(\w+)", blk, re.M)
        m = re.search(r"PRIMARY KEY \(`(\w+)`\)", blk)
        tabs[t] = (cols, m.group(1) if m else None)
    return tabs


def date_col(cols):
    dates = [c for c, ty in cols if ty.lower() in ("datetime", "timestamp", "date")]
    for pat in DATE_PREF:
        for c in dates:
            if re.search(pat, c):
                return c
    return None


def query(t, cols, pk):
    d = date_col(cols)
    ints = {c for c, ty in cols if ty.lower() in ("int", "bigint", "smallint", "mediumint", "tinyint")}
    if d:
        split = f"date:{d}"
        src = f"SELECT x.*, IFNULL(x.`{d}` < '2020-01-01',0) AS o_, IFNULL(x.`{d}` >= '2024-01-01',0) AS w_ FROM `{t}` x"
    elif pk in ints:
        split = f"pk:{pk}"
        src = (f"SELECT x.*, x.`{pk}` <= r.lo AS o_, x.`{pk}` >= r.hi AS w_ FROM `{t}` x CROSS JOIN "
               f"(SELECT MIN(`{pk}`) + (MAX(`{pk}`) - MIN(`{pk}`)) / 4 AS lo, "
               f"MAX(`{pk}`) - (MAX(`{pk}`) - MIN(`{pk}`)) / 4 AS hi FROM `{t}`) r")
    else:
        split, src = "none", f"SELECT x.*, 0 AS o_, 0 AS w_ FROM `{t}` x"
    cs = [c for c, _ in cols if c != pk]
    flags = "".join(f",IFNULL(x.`{c}`>'',0) AS f{i}" for i, c in enumerate(cs))
    src = src.replace("SELECT x.*,", "SELECT " + flags[1:] + ",", 1)
    sums = ",';',".join(f"SUM(f{i}),',',SUM(f{i}*o_),',',SUM(f{i}*w_)" for i in range(len(cs)))
    return (f"SELECT '{t}' AS t,'{split}' AS s,COUNT(*) AS n,SUM(o_) AS n_old,SUM(w_) AS n_new,"
            f"CAST(CONCAT({sums}) AS CHAR(8000)) AS fill FROM ({src}) q")


def main():
    out, counts = sys.argv[1], sys.argv[2]
    rows = {d["table_name"]: d["row_count"] for d in json.load(open(counts, encoding="utf-8"))}
    tabs = parse(open(os.path.join(HARNESS, "simplified_ddl.sql"), encoding="utf-8").read())
    names = sorted((t for t in tabs if rows.get(t, 0) >= MIN_ROWS and [c for c, _ in tabs[t][0] if c != tabs[t][1]]),
                   key=lambda t: rows[t])
    batches, cur, size = [], [], 0
    for t in names:  # batches of about 3M rows, so each query stays short
        cur.append(t); size += rows[t]
        if size > 3_000_000 or len(cur) == 20:
            batches.append(cur); cur, size = [], 0
    batches += [cur] if cur else []
    for k, batch in enumerate(batches):
        open(os.path.join(out, f"batch_{k:02d}.cols"), "w").write(
            "\n".join(t + ":" + ",".join(c for c, _ in tabs[t][0] if c != tabs[t][1]) for t in batch) + "\n")
        sql = "\nUNION ALL\n".join(query(t, *tabs[t]) for t in batch)
        open(os.path.join(out, f"batch_{k:02d}.sql"), "w").write(sql + "\n")
    print(len(names), "tables")


if __name__ == "__main__":
    main()
