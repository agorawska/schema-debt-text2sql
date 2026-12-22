"""Check that the synthetic database preserves the outcome of every executed query.

For every distinct (task, SQL) pair executed in the study logs, the query is run
on the synthetic database and judged against the ground truth and the accepted
alternative forms computed on the same database, using the study's comparison
(sqlstudy/compare.py) and the explicit equivalence rules that reproduce the
evaluator's acceptances (analysis/scripts/robustness/equivalence_rules.py). The synthetic verdict
must equal the verdict recorded in the logs: correct queries stay correct and
incorrect queries stay incorrect.

Usage:
    python tools/synthetic_db/validate.py [--host 127.0.0.1] [--port 8212] [--user root]
                                    [--database zwzt_synth] [--logs logs] [--out tools/synthetic_db/validation.md]
The password is read from the SYNTH_DB_PASSWORD environment variable.
"""
import argparse
import collections
import csv
import json
import os
import re
import sys
import tempfile
from pathlib import Path

import pymysql

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROOT = REPO / "harness"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(REPO / "analysis" / "scripts"))
from sqlstudy.compare import compare, load_actual, load_expected  # noqa: E402
from sqlstudy.database import capture_rows  # noqa: E402
from sqlstudy.trial_dirs import trial_dirs  # noqa: E402
from robustness.equivalence_rules import rules  # noqa: E402

SQL_MODE = ("ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,"
            "ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION")

# Accepted alternative forms of the expected result (tasks_results/*_alt_*.csv),
# expressed as queries so that they can be recomputed on the synthetic data.
ALTERNATIVES = {
    "tasks_results/1_alt_1.csv": "SELECT pt.topic_name, COUNT(p.project_id) AS `COUNT(*)` FROM project_topic pt LEFT JOIN projects p ON p.project_topic = pt.topic_id AND p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name",
    "tasks_results/2_alt_1.csv": "SELECT p.id, COUNT(DISTINCT p2.project_id) AS `COUNT(DISTINCT pp.project_id)` FROM partners p LEFT JOIN project_partners pp ON p.id = pp.partner_id AND pp.active = 1 AND pp.moderation_status = 'accepted' LEFT JOIN projects p2 ON pp.project_id = p2.project_id AND p2.project_type = 'project' AND p2.project_active = 1 GROUP BY p.id",
    "tasks_results/3_alt_1.csv": "SELECT IF(u.g_is_teacher = 1, 'teacher', 'student') AS g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = 1 GROUP BY u.g_is_teacher",
    "tasks_results/3_alt_2.csv": "SELECT SUM(u.g_is_teacher = 1) AS teachers, SUM(u.g_is_teacher = 0) AS students FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = 1",
    "tasks_results/11_alt_1.csv": "SELECT c.course_name, SUM(q.quiz_passed) / COUNT(q.quiz_id) AS `SUM(q.quiz_passed) / COUNT(*)` FROM course c LEFT JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = 1 GROUP BY c.course_name",
    "tasks_results/11_alt_2.csv": "SELECT c.course_id, SUM(q.quiz_passed) / COUNT(q.quiz_id) AS passed_ratio FROM course c LEFT JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = 1 GROUP BY c.course_id",
    "tasks_results/11_alt_3.csv": "SELECT c.course_name, IFNULL(SUM(q.quiz_passed), 0) / COUNT(*) AS `SUM(q.quiz_passed) / COUNT(*)` FROM course c LEFT JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = 1 GROUP BY c.course_name",
    "tasks_results/12_alt_1.csv": "SELECT EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') AS grupa, COUNT(*) AS liczba_projektow, SUM(EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id)) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY 1",
    "tasks_results/C4_alt_1.csv": "SELECT fc.category_name FROM faq f INNER JOIN faq_category fc ON f.faq_category_id = fc.category_id GROUP BY fc.category_id, fc.category_name ORDER BY COUNT(f.faq_id) DESC LIMIT 1",
}

# Forms accepted by the evaluator during the study without a result file:
# an identifier returned instead of the name (the E4 precedent), and partner
# names instead of identifiers with one row per partner (names are not unique,
# so rule R1 does not cover it).
OPERATOR_ACCEPTED = {
    "E2": ["SELECT p.name, COUNT(DISTINCT pp.project_id) FROM project_partners pp JOIN partners p ON pp.partner_id = p.id JOIN projects pr ON pp.project_id = pr.project_id WHERE pp.moderation_status = 'accepted' AND pp.active = 1 AND pr.project_type = 'project' AND pr.project_active = 1 GROUP BY p.id, p.name"],
    "C4": ["SELECT fc.category_id FROM faq f INNER JOIN faq_category fc ON f.faq_category_id = fc.category_id GROUP BY fc.category_id ORDER BY COUNT(f.faq_id) DESC LIMIT 1"],
}


# How NULL was spelled in an expected-result file of the study. In 11_alt_1.csv the
# NULL ratios were written as " null", which the comparison reads as text, so that
# file never matched a NULL; the regenerated file keeps the spelling (logs_synthesize.py).
NULL_TEXT = {"11_alt_1.csv": " null"}


class Runner:
    def __init__(self, args, workdir):
        self.conn = pymysql.connect(host=args.host, port=args.port, user=args.user,
                                    password=os.environ.get("SYNTH_DB_PASSWORD", ""), database=args.database,
                                    charset="utf8mb4", autocommit=True)
        cur = self.conn.cursor()
        cur.execute("SET SESSION sql_mode = %s", (SQL_MODE,))
        cur.execute("SET SESSION max_execution_time = 100000")
        self.workdir = Path(workdir)
        self.n = 0

    def run(self, sql):
        """Return (result_file, None) or (None, error message)."""
        self.n += 1
        path = self.workdir / f"r{self.n}.jsonl"
        cur = self.conn.cursor()
        try:
            cur.execute(sql)
            columns = [d[0] for d in cur.description] if cur.description else []
            capture_rows(columns, cur.fetchall(), path)
            return path, None
        except pymysql.Error as exc:
            return None, f"{exc.args[0]}: {exc.args[1] if len(exc.args) > 1 else ''}"
        finally:
            cur.close()

    def expected(self, sql, name):
        """Run a reference query and store it as an expected-result CSV."""
        path, err = self.run(sql)
        if err:
            raise RuntimeError(f"reference {name} failed: {err}")
        with open(path, encoding="utf-8") as f:
            columns = json.loads(f.readline())["columns"]
            rows = [json.loads(line) for line in f if line.strip()]
        out = self.workdir / (re.sub(r"\W+", "_", name) + ".csv")
        with open(out, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(columns)
            for r in rows:
                w.writerow(["" if v is None else (v["value"] if isinstance(v, dict) else v) for v in r])
        return out


def collect(logs):
    """Distinct executed (task, sql) pairs with the verdict recorded in the logs."""
    out = {}
    for folder in trial_dirs(logs):
        task = re.match(r"badanie_(\w\d_(?:low|high))_", folder.name).group(1)
        state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
        turns = state["turns"]
        for i, t in enumerate(turns):
            if t.get("compiled") is True and t.get("sql") and t.get("result_matches") is not None:
                key = (task.split("_")[0], " ".join(t["sql"].split()))
                out.setdefault(key, dict(task=task, sql=t["sql"], correct=t["result_matches"] is True, n=0))
                out[key]["n"] += 1
                if state["status"] == "success" and i == len(turns) - 1 and t["result_matches"] is True:
                    out[key]["final"] = out[key].get("final", 0) + 1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8212)
    ap.add_argument("--user", default="root")
    ap.add_argument("--database", default="zwzt_synth")
    ap.add_argument("--logs", default=str(REPO / "logs"))
    ap.add_argument("--out", default=str(HERE / "validation.md"))
    ap.add_argument("--task", help="Only this task (e.g. M3)")
    args = ap.parse_args()
    tasks = json.load(open(ROOT / "tasks.json", encoding="utf-8"))

    with tempfile.TemporaryDirectory() as tmp:
        db = Runner(args, tmp)
        refs = {}
        for base in sorted({k.split("_")[0] for k in tasks}):
            files = tasks[f"{base}_low"]["expected_result_files"]
            gold = (ROOT / "ground_truth" / f"{base}.sql").read_text(encoding="utf-8")
            refs[base] = [db.expected(gold, base)] + [db.expected(ALTERNATIVES[f], f) for f in files[1:]]
            refs[base] += [db.expected(q, f"{base}_operator_{i}") for i, q in enumerate(OPERATOR_ACCEPTED.get(base, []), 1)]
        queries = collect(args.logs)
        stats = collections.Counter()
        problems = []
        for (base, _), q in sorted(queries.items()):
            if args.task and base != args.task:
                continue
            path, err = db.run(q["sql"])
            if err:
                verdict, why = False, "error: " + err
                stats[("all", "error")] += 1
            else:
                verdict, why = False, "no match"
                for ref in refs[base]:
                    if compare(path, ref).match:
                        verdict, why = True, f"match {ref.name}"
                        break
                if not verdict:
                    _, act = load_actual(path)
                    for ref in refs[base]:
                        exp_cols, exp = load_expected(ref)
                        hit = rules(exp_cols, exp, act)
                        if hit:
                            verdict, why = True, f"rule {hit[0]} vs {ref.name}"
                            break
            stats[("all", "correct" if verdict else "incorrect")] += 1
            if q.get("final"):
                kind = ("ground truth" if why == f"match {base}.csv" else
                        "operator-accepted form" if "_operator_" in why else
                        "equivalence rule" if why.startswith("rule") else
                        "admissible alternative" if why.startswith("match") else "not matched")
                stats[("final", kind)] += 1
                stats[("final", "trials")] += q["final"]
                stats[("final", "diag")] += base[0] != "C"
            ok = verdict == q["correct"]
            stats[(base, "preserved" if ok else "changed")] += 1
            stats[("all", "preserved" if ok else "changed")] += 1
            if not ok:
                problems.append((base, q["correct"], why, q["sql"]))

    bases = sorted({b for b, _ in stats if b not in ("all", "final")}, key=lambda b: ("CEMH".index(b[0]), b))
    lines = ["# Synthetic database: preservation of query outcomes", "",
             f"Distinct executed queries: {stats[('all', 'preserved')] + stats[('all', 'changed')]}; "
             f"outcome preserved: {stats[('all', 'preserved')]}; changed: {stats[('all', 'changed')]}.",
             f"Synthetic verdicts: {stats[('all', 'correct')]} correct, {stats[('all', 'incorrect')]} incorrect; "
             f"engine errors on the synthetic database: {stats[('all', 'error')]}.", "",
             f"EX-positive final queries of successful trials (distinct): "
             f"{sum(v for (a, k), v in stats.items() if a == 'final' and k not in ('trials', 'diag'))} "
             f"({stats[('final', 'diag')]} in the diagnostic tasks, {stats[('final', 'trials')]} trials); on the synthetic database: "
             + ", ".join(f"{k} {v}" for (a, k), v in sorted(stats.items()) if a == "final" and k not in ("trials", "diag")) + ".", "",
             "| Task | Preserved | Changed |", "|---|---|---|"]
    lines += [f"| {b} | {stats[(b, 'preserved')]} | {stats[(b, 'changed')]} |" for b in bases]
    if problems:
        lines += ["", "## Changed outcomes", "", "| Task | Study verdict | Synthetic | SQL |", "|---|---|---|---|"]
        for base, correct, why, sql in problems:
            lines.append(f"| {base} | {'correct' if correct else 'incorrect'} | {why} | `{' '.join(sql.split())}` |")
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:9 + len(bases) + 1]))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
