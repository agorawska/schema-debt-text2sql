"""Add the automatic comparison with the expected results to evaluated turns that do not have it.

Usage:
    python tools/logs/maintenance/logs_add_comparison.py                 # preview for logs/
    python tools/logs/maintenance/logs_add_comparison.py --apply         # archive the changed files (next to logs/), then add the comparisons

Trials started before the program compared results automatically were judged by the operator only. For every such
turn (SQL executed, result judged, no "comparison") the saved result-NN.jsonl is compared with the task's expected
results from tasks.json in the same way as the program does (expected results in order, the first match wins,
otherwise the closest one is kept). The turn gets "comparison" and "comparisons" in the program's format, and
"comparison" also records "compared_at", the time the comparison was made; the trial gets "expected_results" (paths
and SHA-256). The operator's verdict and result_evaluation_source stay as they are. state.json changes, and in
summary.json only fields derived from the comparison, if the file has them; modification times are kept.

A trial is skipped when the comparison disagrees with the operator's verdict on any turn: the outcome would then
depend on the comparison, which needs a separate decision.
"""
import argparse
import json
import os
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "harness"))

ROOT = Path(__file__).resolve().parents[3]  # repository root
from sqlstudy.compare import compare, file_sha256  # noqa: E402
from sqlstudy.trial_dirs import trial_dirs  # noqa: E402


def missing_turns(state):
    return [t for t in state["turns"] if (t.get("execution") or {}).get("status") == "ok"
            and t.get("result_matches") is not None and "comparison" not in t]


def task_golds(tasks_file, task_name):
    task = json.loads(Path(tasks_file).read_text(encoding="utf-8")).get(task_name) or {}
    base = Path(tasks_file).resolve().parent
    return [base / p for p in task.get("expected_result_files", [])]


def compare_turn(result_file, golds):
    """The program's rule (runner.compare_with_expected): first matching gold, otherwise the closest one."""
    results = []
    for gold in golds:
        c = compare(result_file, gold).to_dict()
        c["expected_file"] = gold.name
        results.append(c)
        if c["match"]:
            break
    chosen = next((c for c in results if c["match"]), None) or min(
        results, key=lambda c: (c["missing_count"] + c["extra_count"], abs(c["actual_rows"] - c["expected_rows"])))
    listed = [{"expected_file": c["expected_file"], "match": c["match"], "reason": c["reason"]} for c in results]
    return chosen, listed


def plan(dirs, tasks_file, now):
    todo, skipped = [], []
    for base in dirs:
        for folder in (p for p in trial_dirs(base) if (p / "state.json").is_file()):
            state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
            turns = missing_turns(state)
            if not turns:
                continue
            golds = task_golds(tasks_file, state["task_name"])
            if not golds or state.get("expected_results") or state.get("expected_result"):
                skipped.append((folder, "no expected results for the task, or the trial already lists some"))
                continue
            rows, disagree = [], []
            for t in turns:
                chosen, listed = compare_turn(folder / f"result-{t['number']:02}.jsonl", golds)
                if chosen["match"] != t["result_matches"] and not (t["result_matches"] and not chosen["match"]):
                    disagree.append(t["number"])
                rows.append((t["number"], chosen, listed))
            if disagree:
                skipped.append((folder, f"comparison disagrees with the operator's verdict in turns {disagree}"))
                continue
            for n, chosen, listed in rows:
                turn = state["turns"][n - 1]
                turn["comparison"] = {**chosen, "compared_at": now}
                turn["comparisons"] = listed
            state["expected_results"] = [{"path": str(g), "sha256": file_sha256(g)} for g in golds]
            todo.append((folder, state, rows))
    return todo, skipped


def updated_summary(folder, state):
    """summary.json with the comparison-derived fields refreshed, if the file has them (older ones do not)."""
    path = folder / "summary.json"
    if not path.is_file():
        return None
    summary = json.loads(path.read_text(encoding="utf-8"))
    last = (state["turns"][-1].get("comparison") or {}) if state["turns"] else {}
    fresh = {"expected_results": [Path(g["path"]).name for g in state["expected_results"]],
             "final_matched_expected": last.get("expected_file") if last.get("match") else None,
             "final_auto_match": last.get("match")}
    changed = {k: v for k, v in fresh.items() if k in summary and summary[k] != v}
    return {**summary, **changed} if changed else None


def write_keeping_mtime(path, text):
    st = path.stat()
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(text, encoding="utf-8")
    os.replace(temp, path)
    os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))


def main(argv=None):
    p = argparse.ArgumentParser(description="Add the automatic comparison to evaluated turns that lack it.")
    p.add_argument("dirs", nargs="*", type=Path, default=[ROOT / "logs"])
    p.add_argument("--tasks-file", type=Path, default=ROOT / "harness" / "tasks.json")
    p.add_argument("--apply", action="store_true", help="Write the comparisons (otherwise preview only)")
    args = p.parse_args(argv)
    now = datetime.now(timezone.utc).isoformat()
    todo, skipped = plan(args.dirs, args.tasks_file, now)
    for folder, _, rows in todo:
        print(folder.name)
        for n, c, _ in rows:
            print(f"  t{n}: {'match' if c['match'] else 'mismatch'} with {c['expected_file']} - {c['reason']}")
    for folder, why in skipped:
        print(f"Skipped {folder.name}: {why}")
    print(f"Trials to complete: {len(todo)}; turns: {sum(len(r) for _, _, r in todo)}")
    if not args.apply or not todo:
        if not args.apply:
            print("Preview mode: nothing changed. Add --apply to write.")
        return 0
    stamp = now[:19].replace("-", "").replace(":", "") + "Z"
    archive = Path(args.dirs[0]).resolve().parent / f"logs_comparison_backup_{stamp}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        for folder, _, _ in todo:
            for name in ("state.json", "summary.json"):
                if (folder / name).is_file():
                    tar.add(folder / name, arcname=f"{folder.parent.name}/{folder.name}/{name}")
    for folder, state, _ in todo:
        write_keeping_mtime(folder / "state.json", json.dumps(state, ensure_ascii=False, indent=2))
        summary = updated_summary(folder, state)
        if summary is not None:
            write_keeping_mtime(folder / "summary.json", json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"Archive of the previous state.json files: {archive}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
