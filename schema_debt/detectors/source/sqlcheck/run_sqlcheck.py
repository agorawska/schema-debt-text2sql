#!/usr/bin/env python3
"""Run SQLCheck (github.com/jarulraj/sqlcheck) on a single DDL file.

Usage:
    python run_sqlcheck.py ../../data/<file>.sql

This folder holds the code. The DDL files are in ../../data, and the results of each one
are stored in its own folder in ../../results/sqlcheck. Unlike DbDeo, SQLCheck reads a multi-line DDL as it is, so the
file is not changed in any way.

The script:
  1. creates a virtual environment outside OneDrive from the files in ../../vendor,
     so no internet connection is needed,
  2. runs the compiled SQLCheck for the current system from ../../vendor/sqlcheck/bin,
  3. runs it again on a copy without backticks, as they stop several rules from matching,
  4. writes the raw output, Excel reports and the statistics of the run.

The folder of the results of a DDL holds only the latest run:
  README.md                  when the run took place, stage durations, versions, results
  report_<file_name>.xlsx    Excel report
  sqlcheck_output.txt        raw SQLCheck output
  no_backticks/              the second run, on a copy of the DDL without backticks
"""
import argparse
import datetime
import hashlib
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import venv
from pathlib import Path

# Keep the project free of generated files.
sys.dont_write_bytecode = True

PROJECT_DIR = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_DIR.parent.parent
sys.path.insert(0, str(ROOT_DIR / "source"))

from study_ddl import prepare_data  # noqa: E402

DATA_DIR = prepare_data()
RESULTS_ROOT = ROOT_DIR / "results" / "sqlcheck"
# The results were produced on this version of Python.
REQUIRED_PYTHON = (3, 13)

SQLCHECK_COMMIT = "cb672ff4c9a1120e259ec358674ab843876521a1"
# The run on a copy without backticks has its own subfolder, so the main results stay apart.
VARIANT_DIR = "no_backticks"
BIN_DIR = ROOT_DIR / "vendor" / "sqlcheck" / "bin"
WHEELS_DIR = ROOT_DIR / "vendor" / "python_libs"
REQUIREMENTS = PROJECT_DIR / "requirements.txt"
# SHA-256 of the compiled programs, see build_sqlcheck.py.
BINARIES = {
    "sqlcheck-windows-x86_64.exe": "e473af3750cb4b35f94e672e189c2d5bed0efb8416c6443260c9a51242e054d4",
    "sqlcheck-linux-x86_64": "fbbe0bddbebedd439aa7658c82547f03047db369659934c950489404b9710c22",
    "sqlcheck-linux-aarch64": "d86a40a831a7264d7a4e6d4eeb7c961b0bc6b64755a78a11fe6d84d980084e2b",
    "sqlcheck-macos-x86_64": "a7ea93b05f48a22e690ae7f9c4e8676916525e4071d870b6414ea0d45a849f30",
    "sqlcheck-macos-aarch64": "9f8bf2cd4978789057cdb7ba1ee18a142d3b8bd25c6198f1d59eccc370e48975",
}

# The virtual environment lives outside the project folder, so that OneDrive does
# not have to sync its files. See run_dbdeo.py in ../dbdeo for details.
TOOL_HOME = Path(os.environ.get("SQLCHECK_RUNNER_HOME", str(Path.home() / "SqlCheckRunner")))
VENV_DIR = TOOL_HOME / "venv"
VENV_PY = VENV_DIR / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS_STAMP = VENV_DIR / "requirements.installed"


def binary_name(system=None, machine=None):
    """Return the name of the compiled SQLCheck for a system, by default the current one."""
    system = (system or platform.system()).lower()
    machine = (machine or platform.machine()).lower()
    architecture = "aarch64" if machine in ("arm64", "aarch64") else "x86_64"
    if system == "windows":
        return "sqlcheck-windows-x86_64.exe"
    if system == "darwin":
        return "sqlcheck-macos-{}".format(architecture)
    if system == "linux":
        return "sqlcheck-linux-{}".format(architecture)
    sys.exit("No compiled SQLCheck for {} {}.".format(system, machine))


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure_environment():
    """Check the Python version and install the pinned dependencies, if needed."""
    if sys.version_info[:2] != REQUIRED_PYTHON:
        sys.exit("Python {}.{} is required, found {}.".format(*REQUIRED_PYTHON, platform.python_version()))
    TOOL_HOME.mkdir(parents=True, exist_ok=True)
    if not VENV_PY.exists():
        print("Creating the Python environment...")
        venv.create(VENV_DIR, with_pip=True)

    # The stamp is written only after a successful install, so an interrupted
    # install is repeated, and a change in requirements.txt triggers a new one.
    wanted = REQUIREMENTS.read_text(encoding="utf-8")
    installed = REQUIREMENTS_STAMP.read_text(encoding="utf-8") if REQUIREMENTS_STAMP.exists() else None
    if installed != wanted:
        print("Installing dependencies...")
        subprocess.check_call([str(VENV_PY), "-m", "pip", "install", "--quiet", "--no-index", "--find-links",
                               str(WHEELS_DIR), "--require-hashes", "-r", str(REQUIREMENTS)])
        REQUIREMENTS_STAMP.write_text(wanted, encoding="utf-8")


def find_ddl(argument):
    """Return the path of the DDL, which must be in the data folder."""
    path = Path(argument).resolve()
    if not path.is_file():
        sys.exit("File not found: {}".format(path))
    if path.parent != DATA_DIR.resolve() or path.suffix != ".sql":
        sys.exit("Place the DDL in {}, so that its results are kept with those of the other schemas.".format(DATA_DIR))
    return path


def discover_schemas():
    """Return the DDL files of the project, which are the .sql files in the data folder."""
    return sorted(DATA_DIR.glob("*.sql")) if DATA_DIR.exists() else []


def results_dir(ddl):
    """Return the folder for the results of this DDL, named after it."""
    return RESULTS_ROOT / ddl.stem


def write_lines(path, lines):
    """Write text with Unix line endings, so that the file is the same on every system."""
    path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def run_sqlcheck(ddl):
    """Run SQLCheck on a DDL and return its output, with Unix line endings.

    It runs in the folder of the DDL and gets only the file name, because the name
    appears in the output, which should not depend on where the project is. SQLCheck
    exits with 1 when it finds something, so only other codes mean a failure.
    """
    binary = BIN_DIR / binary_name()
    if file_hash(binary) != BINARIES[binary.name]:
        sys.exit("{} differs from the pinned version.".format(binary))
    if os.name != "nt":
        binary.chmod(binary.stat().st_mode | stat.S_IEXEC)
    result = subprocess.run([str(binary), "-f", ddl.name], cwd=str(ddl.parent), stdout=subprocess.PIPE)
    if result.returncode not in (0, 1):
        sys.exit("SQLCheck failed (exit code {}).".format(result.returncode))
    return result.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")


def without_backticks(data):
    """Return the bytes of a DDL with the backticks around names removed.

    This is the only change. SQLCheck's rules are patterns on plain text, such as
    "id varchar", which do not match the text `id` varchar. The DDL means the same.
    """
    return data.replace(b"`", b"")


def write_readme(folder, ddl, started, finished, stages, output, rows, variant_output):
    """Write README.md with the statistics of this run."""
    import collections

    import openpyxl

    from report_xlsx import parse_output, parse_summary

    def table(header, items):
        lines = ["| {} | {} |".format(*header), "| --- | ---: |"]
        return lines + ["| {} | {} |".format(label, value) for label, value in items]

    counts = collections.Counter(row[0] for row in rows)
    lines = ["# SQLCheck run: {}".format(ddl.name), ""]
    lines += ["This file records the latest run of SQLCheck on this DDL: when it took place, how long each stage took, "
              "the results and the versions used.", ""]
    lines += ["## Run", ""]
    lines += ["- Started: {}".format(started.isoformat(timespec="seconds"))]
    lines += ["- Finished: {}".format(finished.isoformat(timespec="seconds"))]
    lines += ["- Total time: {:.1f} s".format((finished - started).total_seconds()), ""]
    lines += ["## Stages", ""]
    lines += table(("Stage", "Seconds"), [(name, "{:.1f}".format(seconds)) for name, seconds in stages])
    lines += ["", "## Input", ""]
    lines += ["- File: data/{}".format(ddl.name), "- Size: {} bytes".format(ddl.stat().st_size)]
    lines += ["- SHA-256: {}".format(file_hash(ddl)), ""]
    lines += ["## Results", ""]
    lines += table(("SQLCheck summary", "Count"), parse_summary(output).items())
    lines += [""] + table(("Rule", "Detections"), counts.most_common())
    lines += ["", "## Results without backticks", ""]
    lines += table(("SQLCheck summary", "Count"), parse_summary(variant_output).items())
    variant_counts = collections.Counter(row[0] for row in parse_output(variant_output))
    lines += [""] + table(("Rule", "Detections"), variant_counts.most_common())
    lines += ["", "## Environment", ""]
    lines += ["- Tool: SQLCheck, commit {}".format(SQLCHECK_COMMIT)]
    lines += ["- Program: {}".format(binary_name()), "- Program SHA-256: {}".format(BINARIES[binary_name()])]
    lines += ["- Python: {}".format(platform.python_version()), "- openpyxl: {}".format(openpyxl.__version__)]
    lines += ["- System: {} {}".format(platform.system(), platform.release()), ""]
    lines += ["## Files", ""]
    lines += ["- `sqlcheck_output.txt`: raw SQLCheck output"]
    lines += ["- `report_{}.xlsx`: Excel report".format(ddl.stem)]
    lines += ["- `{}/`: the second run, on a copy of the DDL without backticks".format(VARIANT_DIR), ""]
    write_lines(folder / "README.md", lines)


def write_variant_readme(folder, ddl):
    """Write README.md, which explains the folder of the run without backticks."""
    lines = ["# SQLCheck run without backticks: {}".format(ddl.name), ""]
    lines += ["This folder repeats the analysis on a copy of `{}` with the backticks around".format(ddl.name)]
    lines += ["names removed. Nothing else was changed. The run on the unchanged file is in the folder above.", ""]
    lines += ["The rules of SQLCheck are patterns on plain text, so backticks prevent several of them from"]
    lines += ["matching. The figures on affected tables in the summary therefore come from this run. The raw"]
    lines += ["counts here are not a measure of debt, as some matches are accidental. The sheet"]
    lines += ["`Without backticks` in the report in the folder above compares both runs.", ""]
    lines += ["| File | Content |", "| --- | --- |"]
    lines += ["| `{}_{}` | Copy of the DDL, the input of this run |".format(VARIANT_DIR, ddl.name)]
    lines += ["| `sqlcheck_output_no_backticks.txt` | Raw SQLCheck output |"]
    lines += ["| `report_{}_no_backticks.xlsx` | Excel report |".format(ddl.stem), ""]
    write_lines(folder / "README.md", lines)


def publish_results(staging, final):
    """Copy the finished run into the results folder, replacing the previous run.

    Files are overwritten in place instead of swapping folders, because OneDrive can
    deny renaming or deleting a synced folder for a long time, while writing to its
    files still works. A file open in Excel cannot be written, so all files are checked
    first, and in that case the previous results stay untouched.
    """
    new_files = {path.relative_to(staging) for path in staging.rglob("*") if path.is_file()}
    try:
        for name in new_files:
            if (final / name).exists():
                with open(str(final / name), "r+b"):
                    pass
    except OSError:
        sys.exit("Could not replace the results in {}. Close the report in Excel and run the "
                 "script again. The new results are in {}.".format(final, staging))

    for name in sorted(new_files):
        (final / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(staging / name), str(final / name))


def read_text(path):
    """Read the DDL in whichever encoding it was exported."""
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1250")


def main():
    parser = argparse.ArgumentParser(description="Analyze a DDL file with SQLCheck.")
    parser.add_argument("ddl", help="path to the .sql file with the DDL")
    args = parser.parse_args()

    started = datetime.datetime.now().astimezone()
    stages = []

    # Step 1: run SQLCheck on the unchanged file.
    ddl = find_ddl(args.ddl)
    mark = time.perf_counter()
    output = run_sqlcheck(ddl)
    stages.append(("Run SQLCheck", time.perf_counter() - mark))

    # Step 2: save the raw output in a working folder, outside OneDrive. The previous
    # results stay in place until this run finishes.
    work_dir = Path(tempfile.mkdtemp(prefix="sqlcheck_"))
    write_lines(work_dir / "sqlcheck_output.txt", output.splitlines())

    # Step 3: run SQLCheck on a copy without backticks, in a subfolder of its own.
    variant_dir = work_dir / VARIANT_DIR
    variant_dir.mkdir()
    variant = variant_dir / "{}_{}".format(VARIANT_DIR, ddl.name)
    variant.write_bytes(without_backticks(ddl.read_bytes()))
    mark = time.perf_counter()
    variant_output = run_sqlcheck(variant)
    stages.append(("Run SQLCheck without backticks", time.perf_counter() - mark))
    write_lines(variant_dir / "sqlcheck_output_no_backticks.txt", variant_output.splitlines())

    # Step 4: build the Excel reports and check that nothing was lost when reading the output.
    from report_xlsx import build_report, parse_output, parse_summary

    mark = time.perf_counter()
    count = build_report(work_dir / "report_{}.xlsx".format(ddl.stem), ddl.name, read_text(ddl), output,
                         SQLCHECK_COMMIT, variant_output=variant_output)
    variant_count = build_report(variant_dir / "report_{}_no_backticks.xlsx".format(ddl.stem), variant.name,
                                 read_text(variant), variant_output, SQLCHECK_COMMIT,
                                 input_changes="Backticks around names removed. Nothing else was changed.")
    stages.append(("Build the Excel reports", time.perf_counter() - mark))
    for read, text in ((count, output), (variant_count, variant_output)):
        reported = parse_summary(text).get("All Anti-Patterns and Hints", 0)
        if read != reported:
            sys.exit("Read {} detections, but SQLCheck reports {}.".format(read, reported))

    # Step 5: write the run statistics and replace the previous results.
    write_readme(work_dir, ddl, started, datetime.datetime.now().astimezone(), stages, output,
                 parse_output(output), variant_output)
    write_variant_readme(variant_dir, ddl)
    publish_results(work_dir, results_dir(ddl))
    shutil.rmtree(str(work_dir), ignore_errors=True)

    print("File: {}".format(ddl.name))
    for name, value in parse_summary(output).items():
        print("  {:<30}{}".format(name, value))
    print("Without backticks: {}".format(variant_count))
    print("\nResults: {}".format(results_dir(ddl)))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    # When started with the system Python, set up the environment and restart this
    # script inside the virtual environment, where openpyxl is installed.
    if Path(sys.prefix).resolve() != VENV_DIR.resolve():
        ensure_environment()
        sys.exit(subprocess.call([str(VENV_PY), str(Path(__file__).resolve())] + sys.argv[1:]))
    main()
