#!/usr/bin/env python3
"""Record the current results in tests/expected_results.json.

Usage:
    python reproduce.py --update

Use this only after checking that a change in the results is intended. The file
holds the smell counts and the SHA-256 hash of every input and output, except each
README.md, which records the time of the run.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

# Keep the project free of generated files.
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import run_dbdeo as rd  # noqa: E402

SMELLS = ("GodTable", "ObsoleteColumnTypes", "DuplicateColumnNames", "MulticolumnAttribute", "AdjacencyList",
          "MetadataAsData", "CloneTables", "ValuesInColDef", "IndexShotgun1", "IndexShotgun2", "IndexShotgun3")


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def output_files():
    """Return the paths of all outputs, relative to the results folder."""
    inputs = set(rd.discover_schemas())
    files = [path for ddl in inputs for path in rd.results_dir(ddl).rglob("*") if path.is_file()]
    return sorted(path.relative_to(rd.RESULTS_ROOT).as_posix() for path in files
                  if path.name != "README.md" and path not in inputs)


def main():
    expected = {"ddl": {}, "outputs": {}}
    for path in rd.discover_schemas():
        results = rd.results_dir(path) / "dbSmellsData" / "aggregated_results.csv"
        with results.open(encoding="utf-8", newline="") as handle:
            row = next(r for r in csv.DictReader(handle) if r["Repo"] == "ddl.txt")
        name = path.name
        expected["ddl"][name] = {"sha256": file_hash(path), "smells": {smell: int(row[smell]) for smell in SMELLS}}
    for name in output_files():
        expected["outputs"][name] = file_hash(rd.RESULTS_ROOT / name)
    target = ROOT / "tests" / "expected_results.json"
    target.write_bytes((json.dumps(expected, indent=2) + "\n").encode("utf-8"))
    print("Recorded {} outputs in {}".format(len(expected["outputs"]), target))


if __name__ == "__main__":
    main()
