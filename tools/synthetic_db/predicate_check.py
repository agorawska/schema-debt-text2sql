"""Check that the synthetic database contains rows violating each ground-truth predicate.

For every predicate of every ground-truth query (WHERE conditions, the edition
join of H1, the stage filters of H4, the moderation filter of M4):
  - violating rows: rows of the query's join that satisfy all the other
    predicates but not this one (NULL counts as a violation);
  - mutation: the ground-truth query with the predicate replaced by TRUE; the
    predicate is discriminating if the result changes.
C1, C3 and C4 have no predicates.

Usage: python tools/synthetic_db/predicate_check.py [--port 8212] [--database zwzt_synth] [--out tools/synthetic_db/predicate_check.md]
The password is read from the SYNTH_DB_PASSWORD environment variable.
"""
import argparse
import os
import sys
from pathlib import Path

import pymysql

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "harness"

SQL_MODE = ("ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,"
            "ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION")

# task -> (FROM clause over which violating rows are counted, predicates as written in the ground truth)
SPEC = {
    "E1": ("projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id",
           ["p.project_type = 'project'", "p.project_active = 1", "p.project_completed_at IS NULL"]),
    "E2": ("partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id",
           ["pp.active = true", "moderation_status = 'accepted'", "p2.project_type = 'project'", "p2.project_active = true"]),
    "E3": ("notifications n INNER JOIN users u ON n.user_id = u.user_id",
           ["n.notification_viewed_at IS NOT NULL", "u.user_active = true"]),
    "E4": ("e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id",
           ["u.user_active = true", "tel.completed_at IS NOT NULL"]),
    "M1": ("projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id",
           ["p.project_active = 1", "p.project_type = 'project'", "p.project_completed_at IS NOT NULL"]),
    "M2": ("points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id",
           ["p.project_completed_at IS NOT NULL", "p.project_active = true", "pt.type_active = true", "p.project_type = 'project'"]),
    "M3": ("course c INNER JOIN quiz q ON q.course_id = c.course_id",
           ["c.course_active = true"]),
    "M4": ("projects p",
           ["p.project_active = true", "p.project_type = 'project'", "project_completed_at IS NOT NULL"]),
    "H1": ("projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date",
           ["p.project_type = 'project'", "e.id = '2023/2024'", "p.project_completed_at IS NOT NULL", "p.project_active = 1", "pc.member_active = 1"]),
    "H2": ("users u INNER JOIN schools s ON u.user_school_id = s.school_id",
           ["u.user_active = true", "u.g_is_teacher = 0"]),
    "H3": ("users u INNER JOIN user_sso us ON u.user_id = us.user_id",
           ["us.provider = 'facebook'", "u.g_is_teacher = true", "u.user_active = true"]),
    "H4": ("projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id",
           ["p.project_active = 1", "p.project_type = 'project'"]),
    "C2": ("city", ["city_name LIKE 'K%'"]),
}

# predicates outside the WHERE clause: (task, predicate, SQL counting the violating rows)
EXTRA = [
    ("H1", "p.project_completed_at BETWEEN e.start_date AND e.end_date (join)",
     "SELECT COUNT(*) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id "
     "WHERE p.project_type = 'project' AND p.project_active = 1 AND pc.member_active = 1 "
     "AND p.project_completed_at IS NOT NULL AND NOT EXISTS (SELECT 1 FROM editions e WHERE e.id = '2023/2024' "
     "AND p.project_completed_at BETWEEN e.start_date AND e.end_date)",
     "p.project_completed_at BETWEEN e.start_date AND e.end_date", "TRUE"),
    ("H4", "stage_id = 2 (planning subquery)",
     "SELECT COUNT(*) FROM projects_stage s JOIN projects p ON p.project_id = s.project_id "
     "WHERE s.stage_id <> 2 AND p.project_active = 1 AND p.project_type = 'project'",
     "WHERE stage_id = 2", "WHERE TRUE"),
    ("H4", "stage_id = 3 (execution subquery)",
     "SELECT COUNT(*) FROM projects_stage s JOIN projects p ON p.project_id = s.project_id "
     "WHERE s.stage_id <> 3 AND p.project_active = 1 AND p.project_type = 'project'",
     "WHERE stage_id = 3", "WHERE TRUE"),
    ("M4", "pk.moderation_status = 'accepted' (EXISTS)",
     "SELECT COUNT(*) FROM projects p JOIN projects_keepers pk ON pk.project_id = p.project_id "
     "WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL "
     "AND pk.moderation_status <> 'accepted'",
     "AND pk.moderation_status = 'accepted'", ""),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8212)
    ap.add_argument("--user", default="root")
    ap.add_argument("--database", default="zwzt_synth")
    ap.add_argument("--out", default=str(HERE / "predicate_check.md"))
    args = ap.parse_args()
    conn = pymysql.connect(host=args.host, port=args.port, user=args.user,
                           password=os.environ.get("SYNTH_DB_PASSWORD", ""), database=args.database,
                           charset="utf8mb4", autocommit=True)
    cur = conn.cursor()
    cur.execute("SET SESSION sql_mode = %s", (SQL_MODE,))

    def rows(sql):
        cur.execute(sql)
        return sorted(cur.fetchall(), key=repr)

    def mutate(task, old, new):
        gold = (ROOT / "ground_truth" / f"{task}.sql").read_text(encoding="utf-8")
        assert gold.count(old) == 1, (task, old)
        return rows(gold) != rows(gold.replace(old, new))

    out = []
    for task, (frm, preds) in SPEC.items():
        for i, pred in enumerate(preds):
            others = [p for j, p in enumerate(preds) if j != i]
            where = " AND ".join(others + [f"NOT COALESCE({pred}, FALSE)"])
            violating = rows(f"SELECT COUNT(*) FROM {frm} WHERE {where}")[0][0]
            out.append((task, pred, violating, mutate(task, pred, "TRUE")))
    for task, label, count_sql, old, new in EXTRA:
        out.append((task, label, rows(count_sql)[0][0], mutate(task, old, new)))

    order = lambda r: ("CEMH".index(r[0][0]), r[0])  # noqa: E731
    out.sort(key=order)
    n_viol = sum(1 for r in out if r[2] > 0)
    n_mut = sum(1 for r in out if r[3])
    lines = ["# Synthetic database: rows violating each ground-truth predicate", "",
             f"Predicates: {len(out)}; with violating rows: {n_viol}; result changes when the predicate is removed: {n_mut}.", "",
             "| Task | Predicate | Violating rows | Result changes without it |", "|---|---|---|---|"]
    lines += [f"| {t} | `{p}` | {v} | {'yes' if m else 'NO'} |" for t, p, v, m in out]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if n_viol == n_mut == len(out) else 1


if __name__ == "__main__":
    sys.exit(main())
