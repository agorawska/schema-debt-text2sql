#!/usr/bin/env python3
"""Run the whole analysis of the database schema with one command.

Usage:
    python reproduce_all.py            reproduce all results and compare them with the recorded ones
    python reproduce_all.py --update   analyze new or changed schemas and record the new results

The schemas to analyze are the .sql files in data/, where the DDL of the study is copied from
harness/simplified_ddl.sql. The script runs both tools on all of them,
runs their automated tests, and checks that the two documents in results/ agree with the
reports. It needs only Python 3.13, as the tools and all libraries are in vendor/.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

# Keep the project free of generated files.
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "source"))

from study_ddl import prepare_data  # noqa: E402

DATA = prepare_data()
TOOLS = ("dbdeo", "sqlcheck")
SUMMARY = ROOT / "source" / "summary"
REQUIRED_PYTHON = (3, 13)


def check_schemas(update):
    """Stop before a run that would mix the results of different schemas."""
    ddls = sorted(DATA.glob("*.sql"))
    if not ddls:
        sys.exit("There are no .sql files in {}.".format(DATA))
    names = {ddl.stem for ddl in ddls}
    for tool in TOOLS:
        results = ROOT / "results" / tool
        for folder in sorted(path for path in results.iterdir() if path.is_dir() and path.name not in names):
            sys.exit("{} has no DDL file in data/. Restore the file, or delete the folders of that schema in "
                     "results/ if it is no longer needed.".format(folder.relative_to(ROOT)))
        if update:
            continue
        recorded = json.loads((ROOT / "source" / tool / "tests" / "expected_results.json").read_text(encoding="utf-8"))
        for ddl in ddls:
            digest = hashlib.sha256(ddl.read_bytes()).hexdigest()
            if recorded["ddl"].get(ddl.name, {}).get("sha256") != digest:
                sys.exit("{} is new or has changed. Run python reproduce_all.py --update to analyze it and to record "
                         "the new results.".format(ddl.name))


def run(folder, *arguments):
    """Run one step, and stop at the first one that fails, as its message says what to do."""
    print("\n=== {}".format(" ".join([str(Path(folder).relative_to(ROOT) / arguments[0])] + list(arguments[1:]))))
    if subprocess.call([sys.executable] + list(arguments), cwd=str(folder)):
        sys.exit("\nStopped at {}. The message above explains why.".format(arguments[0]))


def main():
    parser = argparse.ArgumentParser(description="Run the whole analysis of the database schema.")
    parser.add_argument("--update", action="store_true", help="analyze new or changed schemas and record the new results")
    args = parser.parse_args()
    if sys.version_info[:2] != REQUIRED_PYTHON:
        sys.exit("Python {}.{} is required.".format(*REQUIRED_PYTHON))

    started = time.perf_counter()
    check_schemas(args.update)
    for tool in TOOLS:
        run(ROOT / "source" / tool, "reproduce.py", *(["--update"] if args.update else []))
    if args.update:
        run(SUMMARY, "schema_debt_summary.py")
    run(SUMMARY, "schema_debt_summary.py", "--check")
    print("\nAll results reproduced and verified in {:.0f} s.".format(time.perf_counter() - started))


if __name__ == "__main__":
    main()
