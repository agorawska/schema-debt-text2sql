#!/usr/bin/env python3
"""Record the current results in tests/expected_results.json.

Usage:
    python reproduce.py --update

Use this only after checking that a change in the results is intended. The file holds
the detection counts and the SHA-256 hash of every input and output, except each
README.md, which records the time of the run.
"""
import json
import sys
from pathlib import Path

# Keep the project free of generated files.
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import run_sqlcheck as rs  # noqa: E402


def output_files():
    """Return the paths of all outputs, relative to the results folder."""
    inputs = set(rs.discover_schemas())
    files = [path for ddl in inputs for path in rs.results_dir(ddl).rglob("*") if path.is_file()]
    return sorted(path.relative_to(rs.RESULTS_ROOT).as_posix() for path in files
                  if path.name != "README.md" and path not in inputs)


def main():
    from report_xlsx import parse_summary

    expected = {"ddl": {}, "outputs": {}}
    for path in rs.discover_schemas():
        output = (rs.results_dir(path) / "sqlcheck_output.txt").read_text(encoding="utf-8")
        name = path.name
        expected["ddl"][name] = {"sha256": rs.file_hash(path), "summary": parse_summary(output)}
    for name in output_files():
        expected["outputs"][name] = rs.file_hash(rs.RESULTS_ROOT / name)
    target = ROOT / "tests" / "expected_results.json"
    target.write_bytes((json.dumps(expected, indent=2) + "\n").encode("utf-8"))
    print("Recorded {} outputs in {}".format(len(expected["outputs"]), target))


if __name__ == "__main__":
    main()
