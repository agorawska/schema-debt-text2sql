"""Quick summary of study logs: a table per model and task.

Usage:
    python tools/logs/logs_summary.py [LOGS_DIR] [--expected N] [-m MODEL ...] [-t TASK ...] [-o FILE ...]

Examples:
    python tools/logs/logs_summary.py -m claude eurollm      # only these models
    python tools/logs/logs_summary.py -t M1                  # M1_low and M1_high
    python tools/logs/logs_summary.py -t m1 M2_low -m alia   # M1_low, M1_high, M2_low for alia
    python tools/logs/logs_summary.py -o results.csv results.md # export (format by extension: .csv, .md, .json)
    python tools/logs/logs_summary.py -o results.csv --sep ';' # CSV for Excel with a decimal-comma locale (e.g. Polish)

For each (model, task) pair it prints:
  - the number of trials (log directories),
  - whether all trials are finished (phase == FINISHED),
  - the number of successes,
  - the number of failures due to non-compilable SQL (syntactic error budget),
  - the number of failures due to an exhausted semantic error budget,
  - the number of turns needed to succeed (for each successful trial, by repetition number),
  - in how many finished trials the first turn compiled,
  - in how many finished trials all turns compiled,
  - in how many finished trials the model repeated SQL from an earlier turn (total number of
    repeated turns in parentheses).
If a pair does not have exactly N (default 3) finished trials, or has suspended/unfinished
trials (e.g. running/DB_PAUSED), it prints a warning.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "harness"))
from sqlstudy.task_ids import normalize_task_filter, task_sort_key  # noqa: E402
from sqlstudy.trial_dirs import trial_dirs  # noqa: E402


def failure_reason(summary: dict, state: dict | None) -> str:
    """Return 'syntactic' or 'semantic' for a trial that ended with status failed_budget."""
    if state and state.get("turns"):
        reason = state["turns"][-1].get("error_type")
        if reason in ("syntactic", "semantic"):
            return reason
    # Fallback: which counter exceeded the correction budget.
    limit = (state or {}).get("max_corrections", 3)
    errors = summary.get("errors") or {}
    if errors.get("syntactic", 0) > limit:
        return "syntactic"
    if errors.get("semantic", 0) > limit:
        return "semantic"
    return "unknown"


def load_trial(trial_dir: Path) -> dict | None:
    summary_file = trial_dir / "summary.json"
    state_file = trial_dir / "state.json"
    if summary_file.exists():
        summary = json.loads(summary_file.read_text())
    elif state_file.exists():
        summary = json.loads(state_file.read_text())
        summary.setdefault("model", summary.get("model_name"))
        summary.setdefault("task", summary.get("task_name"))
    else:
        return None
    state = json.loads(state_file.read_text()) if state_file.exists() else None
    finished = summary.get("phase") == "FINISHED" and summary.get("status") in ("success", "failed_budget")
    reason = failure_reason(summary, state) if summary.get("status") == "failed_budget" else None
    # A turn is compilable only when compiled == True; None means it was rejected by validation
    # before execution (the runner counts that as a syntactic error).
    turns = (state or {}).get("turns") or []
    compiled = [t.get("compiled") is True for t in turns]
    return {
        "dir": trial_dir.name,
        "model": summary.get("model"),
        "task": summary.get("task"),
        "repetition": summary.get("repetition") or 0,
        "status": summary.get("status"),
        "phase": summary.get("phase"),
        "finished": finished,
        "reason": reason,
        "turns": summary.get("turn_count") or len(turns),
        "first_compiled": bool(compiled) and compiled[0],
        "all_compiled": bool(compiled) and all(compiled),
        # Turns whose SQL repeated an earlier turn (exactly or up to formatting).
        "repeated_turns": len(summary.get("repeated_sql_turns")
                              or [t for t in turns if t.get("repeated_sql")]),
    }


def task_matches(task: str, filters: list[str]) -> bool:
    return any(task == f or task.startswith(f + "_") for f in filters)


def task_matches_any(task_filter: str, tasks: list[str]) -> bool:
    return any(task_matches(t, [task_filter]) for t in tasks)


HEADERS = ["task", "trials", "all finished", "success", "non-compilable", "semantic", "other/running",
           "turns to success", "1st turn compiled", "all turns compiled", "repeated SQL: trials (turns)"]

TOTAL = "TOTAL"  # task label of the per-model totals row

# CSV/JSON export columns: raw numbers instead of "2/3" (Excel may turn that into a date).
EXPORT_FIELDS = ["model", "task", "trials", "finished", "all_finished", "success", "failed_syntactic",
                 "failed_semantic", "other_or_running", "success_turns", "avg_success_turns",
                 "first_turn_compiled", "all_turns_compiled", "repeated_sql_trials", "repeated_sql_turns"]


def task_record(model: str, task: str, trials: list[dict]) -> dict:
    done = sorted((t for t in trials if t["finished"]), key=lambda t: t["repetition"])
    success_turns = [t["turns"] for t in done if t["status"] == "success"]
    success = len(success_turns)
    syntactic = sum(t["reason"] == "syntactic" for t in done)
    semantic = sum(t["reason"] == "semantic" for t in done)
    return {
        "model": model,
        "task": task,
        "trials": len(trials),
        "finished": len(done),
        "all_finished": bool(trials) and len(done) == len(trials),
        "success": success,
        "failed_syntactic": syntactic,
        "failed_semantic": semantic,
        "other_or_running": len(trials) - success - syntactic - semantic,
        "success_turns": success_turns,
        "avg_success_turns": round(sum(success_turns) / len(success_turns), 2) if success_turns else None,
        "first_turn_compiled": sum(t["first_compiled"] for t in done),
        "all_turns_compiled": sum(t["all_compiled"] for t in done),
        "repeated_sql_trials": sum(t["repeated_turns"] > 0 for t in done),
        "repeated_sql_turns": sum(t["repeated_turns"] for t in done),
    }


def totals_record(model: str, records: list[dict]) -> dict:
    total = {"model": model, "task": TOTAL, "all_finished": all(r["all_finished"] for r in records),
             "success_turns": [n for r in records for n in r["success_turns"]]}
    for key in ("trials", "finished", "success", "failed_syntactic", "failed_semantic", "other_or_running",
                "first_turn_compiled", "all_turns_compiled", "repeated_sql_trials", "repeated_sql_turns"):
        total[key] = sum(r[key] for r in records)
    turns = total["success_turns"]
    total["avg_success_turns"] = round(sum(turns) / len(turns), 2) if turns else None
    return total


def display_row(r: dict) -> list:
    totals = r["task"] == TOTAL
    if totals:
        turns = f"avg {r['avg_success_turns']:.2f}" if r["avg_success_turns"] is not None else "-"
    else:
        turns = ",".join(map(str, r["success_turns"])) or "-"
    return [r["task"], r["trials"], "" if totals else ("yes" if r["all_finished"] else "NO"),
            r["success"], r["failed_syntactic"], r["failed_semantic"], r["other_or_running"], turns,
            f"{r['first_turn_compiled']}/{r['finished']}", f"{r['all_turns_compiled']}/{r['finished']}",
            f"{r['repeated_sql_trials']}/{r['finished']} ({r['repeated_sql_turns']})"]


def text_table(rows: list[list]) -> str:
    widths = [max(len(str(x)) for x in col) for col in zip(HEADERS, *rows)]
    line = "-+-".join("-" * w for w in widths)

    def fmt(row):
        return " | ".join(str(v).ljust(w) if i == 0 else str(v).rjust(w) for i, (v, w) in enumerate(zip(row, widths)))

    body = [fmt(r) for r in rows]
    return "\n".join([" | ".join(h.ljust(w) for h, w in zip(HEADERS, widths)), line, *body[:-1], line, body[-1]])


def export_csv(path: Path, tables: dict, warnings: list, sep: str) -> None:
    import csv
    with path.open("w", newline="", encoding="utf-8-sig") as f:  # BOM: lets Excel read non-ASCII characters correctly
        writer = csv.DictWriter(f, fieldnames=EXPORT_FIELDS, delimiter=sep)
        writer.writeheader()
        for records in tables.values():
            for r in records:
                avg = r["avg_success_turns"]
                if avg is not None and sep == ";":  # Excel with a decimal-comma locale
                    avg = str(avg).replace(".", ",")
                writer.writerow({**r, "success_turns": " ".join(map(str, r["success_turns"])),
                                 "all_finished": int(r["all_finished"]), "avg_success_turns": avg})


def export_json(path: Path, tables: dict, warnings: list, sep: str) -> None:
    data = {"rows": [r for records in tables.values() for r in records], "warnings": warnings}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def export_markdown(path: Path, tables: dict, warnings: list, sep: str) -> None:
    lines = []
    for model, records in tables.items():
        lines += [f"## {model}", "", "| " + " | ".join(HEADERS) + " |",
                  "|" + "|".join([":---"] + ["---:"] * (len(HEADERS) - 1)) + "|"]
        for r in records:
            row = display_row(r)
            if r["task"] == TOTAL:
                row = [f"**{v}**" if v != "" else v for v in row]
            lines.append("| " + " | ".join(map(str, row)) + " |")
        lines.append("")
    if warnings:
        lines += [f"## Warnings ({len(warnings)})", ""] + [f"- {w}" for w in warnings]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


EXPORTERS = {".csv": export_csv, ".json": export_json, ".md": export_markdown}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("logs_dir", nargs="?", default="logs", type=Path)
    parser.add_argument("--expected", type=int, default=3, help="expected number of finished trials (default 3)")
    parser.add_argument("-m", "--model", nargs="+", default=[],
                        help="filter by model name (several allowed), e.g. -m claude eurollm")
    parser.add_argument("-t", "--task", nargs="+", default=[],
                        help="filter by task (several allowed); plain M1 selects M1_low and M1_high, "
                             "M1_low only that variant (old identifiers such as T09 are accepted)")
    parser.add_argument("-o", "--output", nargs="+", default=[], type=Path,
                        help="export the tables to one or more files; format by extension: .csv, .md, .json")
    parser.add_argument("--sep", default=",",
                        help="CSV separator (default ','; use ';' for Excel with a decimal-comma locale, e.g. Polish)")
    args = parser.parse_args()
    bad = [o for o in args.output if o.suffix.lower() not in EXPORTERS]
    if bad:
        parser.error(f"unsupported export format: {', '.join(map(str, bad))} (available: .csv, .md, .json)")
    task_filters = [normalize_task_filter(t) for t in args.task]

    if not args.logs_dir.is_dir():
        print(f"Directory not found: {args.logs_dir}", file=sys.stderr)
        return 1

    groups: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    skipped = []
    # logs/excluded/ (versions of repaired trials from before the repair) is not part of the study
    for trial_dir in trial_dirs(args.logs_dir):
        trial = load_trial(trial_dir)
        if trial is None or not trial["model"] or not trial["task"]:
            skipped.append(trial_dir.name)
            continue
        groups[trial["model"]][trial["task"]].append(trial)

    all_tasks = sorted({task for tasks in groups.values() for task in tasks}, key=task_sort_key)
    if args.model:
        unknown = [m for m in args.model if m not in groups]
        if unknown:
            print(f"Unknown models: {', '.join(unknown)}. Available: {', '.join(sorted(groups))}", file=sys.stderr)
        groups = {m: groups[m] for m in args.model if m in groups}
    if task_filters:
        unknown = [f for f in task_filters if not task_matches_any(f, all_tasks)]
        if unknown:
            print(f"Unknown tasks: {', '.join(unknown)}. Available: {', '.join(all_tasks)}", file=sys.stderr)
        all_tasks = [t for t in all_tasks if task_matches(t, task_filters)]
    if not groups or not all_tasks:
        print("No data left after applying the filters.", file=sys.stderr)
        return 1
    warnings = []
    tables: dict[str, list[dict]] = {}  # model -> task records + the TOTAL record at the end
    for model in sorted(groups):
        records = []
        for task in all_tasks:
            trials = groups[model].get(task, [])
            records.append(task_record(model, task, trials))
            unfinished = [f"{t['dir']} ({t['status']}/{t['phase']})" for t in trials if not t["finished"]]
            done = sum(t["finished"] for t in trials)
            if done != args.expected:
                msg = f"{model} / {task}: {done} finished trials instead of {args.expected}"
                if unfinished:
                    msg += "; unfinished: " + ", ".join(unfinished)
                warnings.append(msg)
            elif unfinished:
                warnings.append(f"{model} / {task}: all {done} finished trials present, "
                                f"but there are suspended/unfinished ones: " + ", ".join(unfinished))
        records.append(totals_record(model, records))
        tables[model] = records

    for model, records in tables.items():
        print(f"\n=== {model} ===")
        print(text_table([display_row(r) for r in records]))

    if skipped:
        print(f"\nSkipped directories (no summary.json/state.json): {', '.join(skipped)}")
    if warnings:
        print(f"\n⚠️  WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"  - {w}")
    else:
        print(f"\nAll model/task pairs have {args.expected} finished trials each and none are suspended.")

    for out in args.output:
        try:
            EXPORTERS[out.suffix.lower()](out, tables, warnings, args.sep)
        except OSError as e:
            print(f"Failed to write {out}: {e}", file=sys.stderr)
            return 1
        print(f"Saved: {out}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
