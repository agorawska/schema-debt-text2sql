"""Replace production query results in the logs with results from the synthetic database.

The study ran on a production snapshot that cannot be published. This script
prepares logs for publication: every query that executed successfully in the
study is re-executed on the synthetic database (tools/synthetic_db/), and everything
derived from production data is replaced:

- result-NN.jsonl files, execution.preview and execution.row_count;
- the comparison with the expected results ("comparison", "comparisons") and
  the sql_execution_finished / result_comparison events, recomputed against
  expected-result files regenerated on the synthetic database (harness/tasks_results/);
- absolute paths, which become relative to the repository.

What the study recorded is kept unchanged: model responses, SQL, validation,
engine errors (including timeouts), execution times (execution.duration_seconds),
feedback, verdicts (result_matches, result_evaluation_source), error counters
and trial status. The trial gets
"results_source": "synthetic". tools/synthetic_db/validate.py shows that every
executed query keeps its correct/incorrect classification on the synthetic data;
this script reports, per executed turn, whether the automatic comparison agrees
with the one recorded in the study.

Usage:
    python tools/logs/logs_synthesize.py --logs DIR [--logs DIR ...] [--expected-dir harness/tasks_results] [--port 8212] [--dry-run]
The password of the synthetic database is read from SYNTH_DB_PASSWORD.
Run it on a copy of the logs first; it rewrites the given directories in place.
"""
import argparse
import collections
import csv
import datetime as dt
import decimal
import json
import os
import shutil
import sys
from dataclasses import asdict
from pathlib import Path

import pymysql

REPO = Path(__file__).resolve().parents[2]
HARNESS = REPO / "harness"
ROOT = HARNESS
sys.path.insert(0, str(HARNESS))
sys.path.insert(0, str(REPO / "tools" / "synthetic_db"))
from sqlstudy.compare import compare, file_sha256  # noqa: E402
from sqlstudy.database import DatabaseRunner  # noqa: E402
from sqlstudy.trial_dirs import trial_dirs  # noqa: E402
from validate import ALTERNATIVES, NULL_TEXT, SQL_MODE  # noqa: E402

PREFIX = str(REPO) + "/"


def logs_parent(folder):
    """Directory that contains the log directory of a trial (logs/<trial> or logs/<kind>/<model>/<trial>)."""
    folder = Path(folder).resolve()
    return next((p.parent for p in folder.parents if p.name == "logs"), folder.parent.parent)


def csv_value(v):
    if v is None:
        return ""
    if isinstance(v, (dt.datetime, dt.date)):
        return v.isoformat(sep=" ") if isinstance(v, dt.datetime) else v.isoformat()
    if isinstance(v, bytes):
        return v.decode("utf-8", "replace")
    if isinstance(v, float):
        return repr(v)
    if isinstance(v, decimal.Decimal):
        return str(v)
    return str(v)


def regenerate_expected(conn, out_dir):
    """Write every expected-result file of tasks.json, computed on the synthetic database."""
    tasks = json.load(open(ROOT / "tasks.json", encoding="utf-8"))
    files = {}
    for task in tasks.values():
        base = None
        for i, f in enumerate(task["expected_result_files"]):
            name = Path(f).name
            if i == 0:
                base = name
                sql = (ROOT / "ground_truth" / f"{task_base(tasks, task)}.sql").read_text(encoding="utf-8")
            else:
                sql = ALTERNATIVES[f"tasks_results/{name}"]
            files[name] = sql
        assert base
    cur = conn.cursor()
    for name, sql in sorted(files.items()):
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        with open(Path(out_dir) / name, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(cols)
            for row in cur.fetchall():
                w.writerow([NULL_TEXT.get(name, "") if v is None else csv_value(v) for v in row])
    return sorted(files)


def task_base(tasks, task):
    for name, t in tasks.items():
        if t is task:
            return name.split("_")[0]
    raise KeyError


def relative(obj, bases):
    """Make absolute paths relative: strip the given base directories from every string of a JSON value."""
    if isinstance(obj, str):
        for b in bases:
            obj = obj.replace(b, "")
        return obj
    if isinstance(obj, list):
        return [relative(v, bases) for v in obj]
    if isinstance(obj, dict):
        return {k: relative(v, bases) for k, v in obj.items()}
    return obj


def compare_all(result_file, golds):
    """The runner's choice: the first matching gold file, otherwise the closest one."""
    results = []
    for gold in golds:
        c = compare(result_file, gold).to_dict()
        c["expected_file"] = Path(gold).name
        results.append(c)
        if c["match"]:
            break
    chosen = next((c for c in results if c["match"]), None) or min(
        results, key=lambda c: (c["missing_count"] + c["extra_count"], abs(c["actual_rows"] - c["expected_rows"])))
    return chosen, results


def process_trial(folder, expected_dir, stats, dry_run):
    folder = Path(folder)
    state = json.load(open(folder / "state.json", encoding="utf-8"))
    events = [json.loads(line) for line in open(folder / "events.jsonl", encoding="utf-8") if line.strip()]
    # trials started before alternative expected files existed keep a single "expected_result"
    legacy = not state.get("expected_results") and "expected_result" in state
    paths = [state["expected_result"]] if legacy else [g["path"] for g in state.get("expected_results") or []]
    golds = [str(Path(expected_dir) / Path(p).name) for p in paths]
    runner = DatabaseRunner(state["database_config"])
    work = folder / ".synthetic"
    work.mkdir(exist_ok=True)
    executed = {}   # sql text -> (Execution, path)

    def run(sql, number):
        if sql not in executed:
            path = work / f"result-{number:02}-{len(executed)}.jsonl"
            res = runner.execute(sql, path)
            if res.status != "ok":
                raise RuntimeError(f"{folder.name} turn {number}: {res.status} {res.error}")
            executed[sql] = (res, path)
        return executed[sql]

    # state turns
    final_files = {}
    for t in state["turns"]:
        ex = t.get("execution")
        if not ex or ex.get("status") != "ok":
            continue
        res, path = run(t["sql"], t["number"])
        name = f"result-{t['number']:02}.jsonl"
        final_files[name] = path
        new_ex = asdict(res)
        new_ex["result_file"] = str((folder / name).resolve())
        if "duration_seconds" in ex:  # execution time measured in the study
            new_ex["duration_seconds"] = ex["duration_seconds"]
        t["execution"] = new_ex
        if "comparison" in t:
            old = t["comparison"]
            chosen, results = compare_all(path, golds)
            stats["turns"] += 1
            stats["match agrees" if chosen["match"] == old.get("match") else "match differs"] += 1
            if chosen["match"] != old.get("match"):
                stats.setdefault("differs", []).append((folder.name, t["number"], old.get("match"), chosen["match"]))
            elif chosen["match"] and chosen["expected_file"] != old.get("expected_file"):
                stats["matched file differs"] += 1
                stats[("file", old.get("expected_file"), chosen["expected_file"])] += 1
            # same fields as the study recorded (older comparisons have fewer)
            new = {k: chosen.get(k, old[k]) for k in old}
            new.update({k: v for k, v in chosen.items() if k not in old and k != "expected_file"})
            stats["new keys"] += any(k not in old for k in chosen if k != "expected_file")
            t["comparison"] = new
            if "comparisons" in t:
                t["comparisons"] = [{k: c.get(k) for k in t["comparisons"][0]} for c in results]

    # events: re-execute the SQL announced by each sql_execution_started
    last_sql = {}
    for e in events:
        if e["event"] == "sql_execution_started":
            last_sql[e["turn"]] = e["sql"]
        elif e["event"] == "sql_execution_finished" and e.get("execution_status") == "ok":
            res, _ = run(last_sql[e["turn"]], e["turn"])
            e["row_count"] = res.row_count
        elif e["event"] == "result_comparison":
            _, path = run(last_sql[e["turn"]], e["turn"])
            chosen, results = compare_all(path, golds)
            new = dict(match=chosen["match"], reason=chosen["reason"], expected_file=chosen["expected_file"],
                       expected_files_checked=len(results), expected_rows=chosen["expected_rows"],
                       actual_rows=chosen["actual_rows"], column_mapping=chosen["column_mapping"])
            # only the fields the event had; an event without a file name keeps none
            e.update({k: (v if e[k] is not None or k != "expected_file" else None) for k, v in new.items() if k in e})

    if legacy:
        state["expected_result"] = str(Path(golds[0]).resolve())
        state["expected_result_sha256"] = file_sha256(golds[0])
    elif "expected_results" in state:
        state["expected_results"] = [{"path": str(Path(g).resolve()), "sha256": file_sha256(g)} for g in golds]
    state["results_source"] = "synthetic"
    # paths become relative to the directory that holds the logs and the expected results
    bases = sorted({PREFIX, str(logs_parent(folder)) + "/", *([] if str(Path(expected_dir).resolve()).startswith(PREFIX) else [str(Path(expected_dir).resolve().parent) + "/"])},
                   key=len, reverse=True)
    state = relative(state, bases)
    events = [relative(e, bases) for e in events]
    finished = {e["turn"]: e["timestamp"] for e in events if e["event"] == "sql_execution_finished"}
    if dry_run:
        for p in work.iterdir():
            p.unlink()
        work.rmdir()
        return
    for old in folder.glob("result-*.jsonl"):
        old.unlink()
    for name, path in final_files.items():
        shutil.copyfile(path, folder / name)
        # file time = the time the study recorded for that execution
        when = dt.datetime.fromisoformat(finished[int(name[7:9])]).timestamp()
        os.utime(folder / name, (when, when))
    for p in work.iterdir():
        p.unlink()
    work.rmdir()
    with open(folder / "state.json", "w", encoding="utf-8") as fh:
        json.dump(state, fh, ensure_ascii=False, indent=2)
    with open(folder / "events.jsonl", "w", encoding="utf-8") as fh:
        for e in events:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    # summary.json holds no results, and the automatic matches agree with the study, so it is
    # left as recorded (older trials have fewer fields); only absolute paths become relative
    summary = folder / "summary.json"
    if summary.exists():
        text = summary.read_text(encoding="utf-8")
        new_text = json.dumps(relative(json.loads(text), bases), indent=2, ensure_ascii=False)
        if new_text != text:
            summary.write_text(new_text, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--logs", action="append", required=True, help="Log directory (repeatable)")
    ap.add_argument("--expected-dir", default=str(ROOT / "tasks_results"),
                    help="Where to write the regenerated expected-result files")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8212)
    ap.add_argument("--user", default="root")
    ap.add_argument("--database", default="zwzt_synth")
    ap.add_argument("--dry-run", action="store_true", help="Only report agreement; change no log")
    args = ap.parse_args()
    password = os.environ.get("SYNTH_DB_PASSWORD", "")
    os.environ.update(MYSQL_HOST=args.host, MYSQL_PORT=str(args.port), MYSQL_USER=args.user,
                      MYSQL_PASSWORD=password, MYSQL_DATABASE=args.database)
    conn = pymysql.connect(host=args.host, port=args.port, user=args.user, password=password,
                           database=args.database, charset="utf8mb4")
    conn.cursor().execute("SET SESSION sql_mode = %s", (SQL_MODE,))
    Path(args.expected_dir).mkdir(parents=True, exist_ok=True)
    names = regenerate_expected(conn, args.expected_dir)
    print(f"expected-result files: {len(names)} in {args.expected_dir}")
    stats = collections.Counter()
    trials = [str(d / "state.json") for logs in args.logs for d in trial_dirs(logs) if (d / "state.json").is_file()]
    for i, path in enumerate(trials, 1):
        process_trial(os.path.dirname(path), args.expected_dir, stats, args.dry_run)
        if i % 100 == 0:
            print(f"  {i}/{len(trials)}")
    differs = stats.pop("differs", [])
    print(f"trials: {len(trials)}; compared turns: {stats['turns']}; automatic match agrees with the study: "
          f"{stats['match agrees']}; differs: {stats['match differs']}; same verdict, other matched file: "
          f"{stats['matched file differs']}")
    for d in differs:
        print("  differs:", *d)
    for k, v in sorted(((k, v) for k, v in stats.items() if isinstance(k, tuple)), key=repr):
        print(f"  matched {k[2]} instead of {k[1]}: {v}")
    return 1 if differs else 0


if __name__ == "__main__":
    sys.exit(main())
