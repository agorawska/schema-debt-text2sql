#!/usr/bin/env python3
"""Run all automated tests.

Usage:
    python run_tests.py

Tests that need the private DDL files are skipped when those files are missing.
"""
import subprocess
import sys
import unittest
from pathlib import Path

# Keep the project free of generated files.
sys.dont_write_bytecode = True

import run_sqlcheck as rs  # noqa: E402


def main():
    suite = unittest.defaultTestLoader.discover(str(rs.PROJECT_DIR / "tests"), top_level_dir=str(rs.PROJECT_DIR))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    # Same as run_sqlcheck.py: restart inside the virtual environment if needed.
    if Path(sys.prefix).resolve() != rs.VENV_DIR.resolve():
        rs.ensure_environment()
        sys.exit(subprocess.call([str(rs.VENV_PY), str(Path(__file__).resolve())] + sys.argv[1:]))
    main()
