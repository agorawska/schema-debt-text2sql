#!/usr/bin/env python3
"""Reproduce all results from the DDL files with one command.

Usage:
    python reproduce.py            reproduce and compare with the recorded results
    python reproduce.py --update   reproduce and record the results as the new reference

Every .sql file in ../../data is a schema. The tests compare
every output byte for byte with tests/expected_results.json. It needs only Python 3.13:
SQLCheck and the libraries are in ../../vendor, so no internet connection is used. Each run
replaces the previous results.
"""
import subprocess
import sys
from pathlib import Path

# Keep the project free of generated files.
sys.dont_write_bytecode = True

import run_sqlcheck as rs  # noqa: E402


def run(*arguments):
    arguments = [str(argument) for argument in arguments]
    print("\n=== {}".format(" ".join(arguments)))
    subprocess.check_call([sys.executable] + arguments, cwd=str(rs.PROJECT_DIR))


def main():
    update = sys.argv[1:] == ["--update"]
    schemas = rs.discover_schemas()
    for ddl in schemas:
        run("run_sqlcheck.py", ddl)
    if not schemas:
        print("No schemas found, so only the tests will run.")
    if update:
        run("tests/update_expected.py")
    run("run_tests.py")
    print("\nAll results reproduced and verified.")


if __name__ == "__main__":
    # Same as run_sqlcheck.py: restart inside the virtual environment if needed.
    if Path(sys.prefix).resolve() != rs.VENV_DIR.resolve():
        rs.ensure_environment()
        sys.exit(subprocess.call([str(rs.VENV_PY), str(Path(__file__).resolve())] + sys.argv[1:]))
    main()
