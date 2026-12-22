"""Copy study logs without query results (the database content is confidential).

Usage:
    python tools/logs/logs_export.py                              # logs/ -> logs_export_<time>/
    python tools/logs/logs_export.py logs other_logs --out export_dir
    python tools/logs/logs_export.py --archive                    # additionally pack the copy into <out>.tar.gz

What is removed:
  result-NN.jsonl                          full query results (files are not copied)
  state.json turns[].execution.preview     first rows of a query result (emptied; row_count is kept)
  state.json turns[].comparison.missing_rows / extra_rows
                                           sample rows from the comparison with the expected result
                                           (emptied; missing_count / extra_count are kept)
Everything else is copied unchanged: conversations, SQL, operator verdicts and feedback, column names,
row counts, comparison reasons, events and summaries. Only known log files are copied (state.json,
summary.json, events.jsonl, *.txt notes); other files are listed and skipped.

After copying, the whole export is scanned: no result file may be present and no JSON value may be a
list of rows (a list of lists). If anything is found, the export is reported as unsafe and the script
exits with an error. The export folder gets EXPORT.md describing what was removed.

logs_verify.py run on an export will report the missing result files; that is expected.
"""
import argparse
import json
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # repository root
COPIED = {"state.json", "summary.json", "events.jsonl"}
IGNORED = {"run.lock"}  # lock file of the study program, not data


class ExportError(Exception):
    pass


def redact_state(state):
    """Return (redacted state, number of emptied row lists)."""
    emptied = 0
    for turn in state.get("turns", []):
        execution = turn.get("execution") or {}
        if execution.get("preview"):
            emptied += 1
        if "preview" in execution:
            execution["preview"] = []
        for comparison in [turn.get("comparison")] + list(turn.get("comparisons") or []):
            for key in ("missing_rows", "extra_rows"):
                if comparison and key in comparison:
                    emptied += bool(comparison[key])
                    comparison[key] = []
    return state, emptied


def parse_events(text):
    decoder, pos, events = json.JSONDecoder(), 0, []
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            return events
        obj, pos = decoder.raw_decode(text, pos)
        events.append(obj)


def row_lists(obj, path="$"):
    """Paths of non-empty lists whose items are all lists (i.e. result rows)."""
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            found += row_lists(v, f"{path}.{k}")
    elif isinstance(obj, list):
        if obj and all(isinstance(x, list) for x in obj):
            found.append(path)
        for i, v in enumerate(obj):
            found += row_lists(v, f"{path}[{i}]")
    return found


def scan(out):
    """Problems in an export: result files or row lists in any JSON file."""
    problems = []
    for p in sorted(out.rglob("*")):
        if not p.is_file():
            continue
        if p.name.startswith("result-") and p.suffix == ".jsonl":
            problems.append(f"{p}: result file")
        elif p.suffix in {".json", ".jsonl"}:
            text = p.read_text(encoding="utf-8")
            objs = parse_events(text) if p.suffix == ".jsonl" else [json.loads(text)]
            for obj in objs:
                problems += [f"{p}: {where}" for where in row_lists(obj)]
    return problems


def export(sources, out, out_print=print):
    out = Path(out).resolve()
    for src in sources:
        src = Path(src).resolve()
        if out == src or src in out.parents:
            raise ExportError(f"The export folder must not be inside {src}.")
    if out.exists() and any(out.iterdir()):
        raise ExportError(f"{out} already exists and is not empty.")
    stats = {"trials": 0, "result_files_skipped": 0, "row_lists_emptied": 0, "other_files_skipped": []}
    for src in sources:
        src = Path(src)
        for trial in sorted(p for p in src.iterdir() if p.is_dir()):
            if not (trial / "state.json").is_file():
                stats["other_files_skipped"].append(str(trial))
                continue
            target = out / src.name / trial.name
            target.mkdir(parents=True)
            stats["trials"] += 1
            for f in sorted(trial.iterdir()):
                if f.name.startswith("result-") and f.suffix == ".jsonl":
                    stats["result_files_skipped"] += 1
                elif f.name == "state.json":
                    state, emptied = redact_state(json.loads(f.read_text(encoding="utf-8")))
                    stats["row_lists_emptied"] += emptied
                    (target / f.name).write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
                    shutil.copystat(f, target / f.name)
                elif f.name in COPIED or f.suffix == ".txt":
                    shutil.copy2(f, target / f.name)
                elif f.name not in IGNORED:
                    stats["other_files_skipped"].append(str(f))
    problems = scan(out)
    (out / "EXPORT.md").write_text(manifest(sources, stats, problems), encoding="utf-8")
    out_print(f"Exported {stats['trials']} trials to {out}")
    out_print(f"  result files left out: {stats['result_files_skipped']}")
    out_print(f"  row lists emptied in state.json: {stats['row_lists_emptied']}")
    for f in stats["other_files_skipped"]:
        out_print(f"  skipped (unknown file): {f}")
    if problems:
        for p in problems:
            out_print(f"UNSAFE: {p}")
        raise ExportError(f"The export still contains query results ({len(problems)} places); do not share it.")
    out_print("Check passed: no result files and no result rows in the export.")
    return out, stats


def manifest(sources, stats, problems):
    return "\n".join([
        "# Study logs export without query results",
        "",
        f"Created: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"Sources: {', '.join(str(Path(s).name) for s in sources)}",
        f"Trials: {stats['trials']}",
        "",
        "Removed because the database content is confidential:",
        f"- result-NN.jsonl files with full query results ({stats['result_files_skipped']} files not copied);",
        "- `turns[].execution.preview` in state.json (first rows of each result; emptied, `row_count` kept);",
        "- `turns[].comparison.missing_rows` and `extra_rows` (sample rows from the comparison with the "
        "expected result; emptied, `missing_count` and `extra_count` kept).",
        f"Row lists emptied: {stats['row_lists_emptied']}.",
        "",
        "Kept unchanged: conversations with the models, SQL, operator verdicts and feedback, column names, "
        "row counts, comparison reasons, events and summaries.",
        "logs_verify.py will report the missing result files; that is expected for this export.",
        "",
        "Final check: " + ("passed, no result files and no result rows." if not problems
                           else f"FAILED, {len(problems)} places still contain results."),
        "",
    ])


def main(argv=None):
    p = argparse.ArgumentParser(description="Copy study logs without query results.")
    p.add_argument("sources", nargs="*", type=Path, default=[ROOT / "logs"], help="Log folders (default: logs)")
    p.add_argument("--out", type=Path, help="Export folder (default: logs_export_<time>)")
    p.add_argument("--archive", action="store_true", help="Also pack the export into <out>.tar.gz")
    args = p.parse_args(argv)
    out = args.out or ROOT / f"logs_export_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    try:
        missing = [str(s) for s in args.sources if not s.is_dir()]
        if missing:
            raise ExportError(f"Folder not found: {', '.join(missing)}")
        out, _ = export(args.sources, out)
        if args.archive:
            archive = out.with_name(out.name + ".tar.gz")
            with tarfile.open(archive, "w:gz") as tar:
                tar.add(out, arcname=out.name)
            print(f"Archive: {archive}")
    except ExportError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
