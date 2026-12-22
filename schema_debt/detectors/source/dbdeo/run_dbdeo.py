#!/usr/bin/env python3
"""Run DbDeo (github.com/tushartushar/DbDeo) on a single DDL file.

Usage:
    python run_dbdeo.py ../../data/<file>.sql

This folder holds the code. The DDL files are in ../../data, and the results of each
one are stored in its own folder in ../../results/dbdeo.

DbDeo cannot read a typical DDL dump as it is, so this script:
  1. creates a virtual environment outside OneDrive from the files in ../../vendor,
     so no internet connection is needed,
  2. flattens the DDL to one statement per line and simplifies the syntax
     that DbDeo's parser misreads (see flatten_statement and normalize_mysql),
  3. runs DbDeo with the import path and encoding it needs,
  4. writes an Excel report and stores everything from the run in one folder,
  5. measures the effect of each input change (see ablation_dbdeo.py).

The source file is never modified. The folder of its results holds only the latest
run, which replaces the previous one once it has finished successfully. It holds:
  README.md                  when the run took place, stage durations, versions, results
  report_<file_name>.xlsx    Excel report
  flatten_<file_name>.sql    flattened DDL, i.e. what DbDeo actually read
  ablation.xlsx              effect of each input change on the results
  dbSmellsData/              raw DbDeo output
"""
import argparse
import collections
import datetime
import hashlib
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import venv
from pathlib import Path, PureWindowsPath

# Keep the project and the vendored sources free of generated files.
sys.dont_write_bytecode = True

PROJECT_DIR = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_DIR.parent.parent
sys.path.insert(0, str(ROOT_DIR / "source"))

from study_ddl import prepare_data  # noqa: E402

DATA_DIR = prepare_data()
RESULTS_ROOT = ROOT_DIR / "results" / "dbdeo"
# The results were produced on this version of Python.
REQUIRED_PYTHON = (3, 13)

# A copy of DbDeo is part of this project. It comes from one commit, and its Python
# sources are checked against a hash, so that every run uses exactly the same tool.
DBDEO_COMMIT = "35381514eec29c2149c760b1cbce9323104c37e7"
DBDEO_SOURCES_SHA256 = "7f84d67782b87a12348bb1d36a936d9f419d874d724cc976bb969d1d08060b8e"
REPO_DIR = ROOT_DIR / "vendor" / "dbdeo"
WHEELS_DIR = ROOT_DIR / "vendor" / "python_libs"
REQUIREMENTS = PROJECT_DIR / "requirements.txt"

# The virtual environment lives outside the project folder, so that OneDrive does
# not have to sync thousands of library files. The user profile is used rather than
# AppData, because packaged Windows apps redirect writes to AppData into their own
# private folder, where the files are hard to find.
TOOL_HOME = Path(os.environ.get("DBDEO_RUNNER_HOME", str(Path.home() / "DbDeoRunner")))
VENV_DIR = TOOL_HOME / "venv"
VENV_PY = VENV_DIR / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS_STAMP = VENV_DIR / "requirements.installed"

# Statements DbDeo understands. It ignores everything else, so the others are
# left out of the flattened file and counted, to make the omission visible.
SUPPORTED = re.compile(
    r"^(CREATE\s+(?:(?:GLOBAL|LOCAL|TEMP|TEMPORARY|UNLOGGED|UNIQUE|FULLTEXT|SPATIAL|CLUSTERED|NONCLUSTERED)\s+)*"
    r"(?:TABLE|INDEX)\b|SELECT\b|INSERT\b|UPDATE\b)",
    re.IGNORECASE,
)
SMELLS = (
    "Compound Attribute", "Adjacency List", "God Table",
    "Values in Column Definition", "Metadata as Data", "Multicolumn Attribute",
    "Clone Tables", "Duplicate Column Names", "Index Shotgun",
    "Obsolete Column Types",
)
SMELL_LINE = re.compile(r"Detected: (" + "|".join(SMELLS) + r")(?: Variant: (\d))?")


def sources_hash(root):
    """Return one SHA-256 hash of all Python sources under root."""
    digest = hashlib.sha256()
    # The order must not depend on the system: Windows ignores case when it compares paths, other systems do not.
    paths = sorted(root.rglob("*.py"), key=lambda path: PureWindowsPath(path.relative_to(root)))
    for path in paths:
        if "__pycache__" not in path.parts:
            digest.update(path.relative_to(root).as_posix().encode("utf-8"))
            digest.update(path.read_bytes())
    return digest.hexdigest()


def ensure_environment():
    """Check the vendored DbDeo and install the pinned dependencies, if needed."""
    if sys.version_info[:2] != REQUIRED_PYTHON:
        sys.exit("Python {}.{} is required, found {}.".format(*REQUIRED_PYTHON, platform.python_version()))
    if sources_hash(REPO_DIR) != DBDEO_SOURCES_SHA256:
        sys.exit("The DbDeo sources in {} differ from the pinned version.".format(REPO_DIR))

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


def run_main(folder, quiet=False):
    """Run DbDeo on a folder with .sql files and return its exit code.

    Main.py sits in the DbDeo subfolder but imports the Model package from the
    repository root, so both must be on the import path. UTF-8 is forced because
    DbDeo opens files in the system's default encoding. The hash seed is fixed
    because DbDeo collects results in a set, whose order would otherwise differ
    between runs.
    """
    env = dict(os.environ, PYTHONUTF8="1", PYTHONHASHSEED="0", PYTHONWARNINGS="ignore", PYTHONDONTWRITEBYTECODE="1",
               PYTHONPATH=os.pathsep.join([str(REPO_DIR), str(REPO_DIR / "DbDeo")]))
    output = subprocess.DEVNULL if quiet else None
    return subprocess.run([sys.executable, "Main.py", str(folder)], cwd=str(REPO_DIR / "DbDeo"),
                          env=env, stdout=output, stderr=output).returncode


def write_lines(path, lines):
    """Write text with Unix line endings, so that the file is the same on every system."""
    path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def sanitize_log(log_file, folder):
    """Remove from DbDeo's log what differs between runs or reveals the user's name.

    That is the absolute path and the time. README.md records when the run took place.
    """
    if log_file.exists():
        text = log_file.read_text(encoding="utf-8", errors="ignore").replace(str(folder) + os.sep, "")
        write_lines(log_file, re.sub(r"(?m)^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ", "", text).splitlines())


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


def read_text(path):
    """Read the DDL in whichever encoding it was exported."""
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):  # SSMS exports are often UTF-16
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1250")


def clean_name(value):
    """Remove quoting from an identifier: "name", [name] or `name` becomes name."""
    if len(value) >= 2 and value[0] + value[-1] in ('""', "[]", "``"):
        return re.sub(r"\W+", "_", value[1:-1])
    return value


def flatten_statement(sql):
    """Return one SQL statement as a single line.

    Why flattening is needed: DbDeo reads its input file line by line and passes
    each physical line to the parser as a separate statement. A CREATE TABLE
    spread over many lines, which is how dump tools write it, would reach the
    parser in fragments: the first line alone is a table with no columns and the
    remaining lines are not recognized as statements at all. Every table would
    look empty and most smells could not be detected. With one statement per
    line, DbDeo sees each complete table definition.

    The same pass also removes what would otherwise disturb the parser:
      * comments, which could end up among column names or types,
      * quoting around identifiers, which would become part of the name,
      * schema prefixes, because for schema.table DbDeo returns the schema name,
        which would give every table in that schema the same name.

    The lexer is used directly, because sqlparse.parse() refuses statements above
    10,000 tokens, and a long generated column expression can exceed that.
    """
    from sqlparse import lexer, tokens as T

    parts = []
    for token_type, value in lexer.tokenize(sql):
        # Comments and all whitespace, line breaks included, become a single space.
        if token_type in T.Comment or token_type in T.Whitespace:
            if parts and parts[-1] != " ":
                parts.append(" ")
        # A dot after a word marks a prefix: drop both, so schema.table -> table.
        elif token_type is T.Punctuation and value == ".":
            if parts and re.fullmatch(r"\w+", parts[-1]):
                parts.pop()
            else:
                parts.append(".")
        elif token_type in T.Name or token_type in T.String.Symbol:
            parts.append(clean_name(value))
        # Anything else stays, except line breaks inside string literals.
        else:
            parts.append(re.sub(r"\s*[\r\n]+\s*", " ", value))
    text = "".join(parts).strip().rstrip("; ")
    return text + ";" if text else ""


# MySQL syntax that DbDeo's parser misreads, as (name, pattern, replacement).
# DbDeo's TableColumn class takes the first word of a definition as the column
# name and looks for the type as a substring of the rest of the definition.
# Each fix prevents one wrong result that this causes. They are separate so that
# ablation_dbdeo.py can measure the effect of each one.
MYSQL_FIXES = (
    # UNIQUE constraints: DbDeo has no use for them, and it counts one as a column
    # whenever its name happens to contain a type name such as "date" or "int".
    ("unique_constraints",
     r",\s*(?:constraint\s+\S+\s+)?unique(?:\s+(?:key|index))?(?:\s+\w+)?\s*\((?:[^()]|\([^()]*\))*\)", ""),

    # "constraint x foreign key ...": the word "constraint" is taken as a column
    # name, so the key is not recognized as a constraint and is counted as a column.
    ("constraint_names", r"\bconstraint\s+\S+\s+(?=(?:foreign|primary)\s+key\b)", ""),

    # Table-level PRIMARY KEY (a, b): sqlparse reads PRIMARY KEY as one token, which DbDeo
    # does not recognize, so it counts as a column whenever a key column has a type name
    # in its name, such as "int" in point_id. No rule of DbDeo uses primary keys.
    ("table_primary_keys", r",\s*primary\s+key\s*\((?:[^()]|\([^()]*\))*\)", ""),

    # Referential actions: these words would be added to the key's column list.
    # "on update current_timestamp" goes too: the word UPDATE contains DATE, so the
    # column would be detected as DATE.
    ("referential_actions",
     r"\s+on\s+(?:update|delete)\s+"
     r"(?:cascade|restrict|no\s+action|set\s+null|set\s+default|current_timestamp(?:\(\d*\))?)", ""),

    # Character sets: "text charset utf8" is detected as CHAR, because the word
    # CHARSET contains CHAR and DbDeo checks for CHAR before TEXT.
    ("charsets", r"\s+(?:charset|character\s+set|collate)\s+\w+", ""),

    # JSON: DbDeo drops columns of unknown types. CLOB is a type it knows and does
    # not report as obsolete, so the column is kept without adding a false smell.
    ("json_type", r"(?<=\w )json\b", "clob"),
)


def normalize_mysql(line, skip=()):
    """Apply MYSQL_FIXES to a CREATE TABLE line, leaving out the fixes named in skip."""
    for name, pattern, replacement in MYSQL_FIXES:
        if name not in skip:
            line = re.sub(pattern, replacement, line, flags=re.IGNORECASE)
    return line


CREATE_TABLE = r"create\s+(?:\w+\s+)*?table\b"
# "key name (columns)" inside CREATE TABLE. The lookahead rejects a column that is
# itself called key or index, as in "key varchar(10)", whose parentheses hold a number.
INLINE_INDEX = re.compile(r",\s*(?:(fulltext|spatial)\s+)?(?:key|index)\s+(\w+)\s*"
                          r"(\((?![\d,\s]*\))(?:[^()]|\([^()]*\))*\))", re.IGNORECASE)


def hoist_inline_indexes(line):
    """Move indexes defined inside CREATE TABLE to separate CREATE INDEX statements.

    mysqldump writes indexes this way, while DbDeo reads only CREATE INDEX. Returns
    (the CREATE TABLE line, the list of CREATE INDEX statements).
    """
    table = re.match(CREATE_TABLE + r"\s+(\S+)", line, re.IGNORECASE).group(1)
    indexes = []

    def move(match):
        kind = match.group(1) + " " if match.group(1) else ""
        indexes.append("create {}index {} on {} {};".format(kind, match.group(2), table, match.group(3)))
        return ""

    return INLINE_INDEX.sub(move, line), indexes


def rename_keyword_tables(lines):
    """Add the suffix _tbl to tables whose names are SQL keywords, e.g. session.

    DbDeo's parser skips keywords when looking for the table name, so it would
    take the opening parenthesis as the name and lose the table's columns.
    Foreign keys pointing to such a table are renamed too.
    """
    import sqlparse

    renamed = []
    for line in lines:
        match = re.match(CREATE_TABLE + r"\s+(\w+)", line, re.IGNORECASE)
        if match:
            tokens = [t for t in sqlparse.parse("create table {} (a int);".format(match.group(1)))[0].flatten()
                      if not t.is_whitespace]
            if tokens[2].is_keyword:
                renamed.append(match.group(1))
    for name in renamed:
        pattern = r"\b({}|references|on)\s+{}\b".format(CREATE_TABLE, re.escape(name))
        lines = [re.sub(pattern, lambda m: "{} {}_tbl".format(m.group(1), name), line, flags=re.IGNORECASE)
                 for line in lines]
    return lines, renamed


def split_statements(text):
    """Split SQL text at every semicolon that is outside strings and comments.

    sqlparse's own splitter is not used, because it tracks BEGIN/END-like blocks
    and can glue many statements into one. On a real dump it merged 320 statements
    into 90, and the largest then exceeded sqlparse's token limit.
    """
    from sqlparse import lexer, tokens as T

    statements, current = [], []
    for token_type, value in lexer.tokenize(text):
        current.append(value)
        if token_type is T.Punctuation and value == ";":
            statements.append("".join(current))
            current = []
    statements.append("".join(current))
    return [statement for statement in statements if statement.strip()]


def prepare_ddl(text, skip=()):
    """Turn the DDL text into the list of lines DbDeo will read.

    Fixes named in skip are left out (a MYSQL_FIXES name or "keyword_tables").
    Returns (lines, counts of kept statements, counts of skipped statements,
    names of renamed tables).
    """
    import sqlparse

    # GO is the SQL Server batch separator. Treat it like a semicolon.
    text = re.sub(r"(?im)^\s*GO\s*;?\s*$", ";", text)

    # An escaped backslash, as in the string '\\', makes sqlparse's lexer read the
    # closing quote as escaped. The string then swallows all statements up to the
    # next quote. DbDeo does not use string contents, so the pair is simply dropped.
    text = text.replace("\\\\", "")

    kept, kept_counts, skipped_counts = [], collections.Counter(), collections.Counter()
    for sql in split_statements(text):
        # Step 1: flatten the statement to one line.
        line = flatten_statement(sql)
        if not line or line == ";":
            continue

        # Step 2: keep statements DbDeo understands and count the rest.
        words = line.rstrip(";").split()
        label = " ".join(words[:2]).upper()
        if not SUPPORTED.match(line):
            skipped_counts[label] += 1
            continue
        kept_counts[label] += 1
        if re.match(CREATE_TABLE, line, re.IGNORECASE):
            # IF NOT EXISTS is not part of the table name, and DbDeo does not expect it.
            line = re.sub(r"(?<=table)\s+if\s+not\s+exists\b", "", line, count=1, flags=re.IGNORECASE)
            line, indexes = hoist_inline_indexes(line)
            kept.append(normalize_mysql(line, skip))
            kept += indexes
            if indexes:
                kept_counts["CREATE INDEX"] += len(indexes)
        else:
            kept.append(line)

    # Step 3: rename tables only now, because foreign keys in any line may point to them.
    renamed = []
    if "keyword_tables" not in skip:
        kept, renamed = rename_keyword_tables(kept)
    return kept, kept_counts, skipped_counts, renamed


def print_counts(title, counts):
    print(title)
    for label, count in counts.most_common():
        print("  {:<28}{}".format(label, count))


def count_smells(result_file):
    """Return how many smells of each type DbDeo reported."""
    counts = collections.Counter()
    # DbDeo may not create the file when it finds nothing.
    text = result_file.read_text(encoding="utf-8", errors="ignore") if result_file.exists() else ""
    for line in text.splitlines():
        match = SMELL_LINE.search(line)
        if match:
            name, variant = match.groups()
            counts[name + (" (variant {})".format(variant) if variant else "")] += 1
    return counts


def write_readme(folder, ddl, started, finished, stages, kept_counts, skipped_counts, renamed, smells):
    """Write README.md with the statistics of this run."""
    import openpyxl
    import sqlparse

    def table(header, rows):
        lines = ["| {} | {} |".format(*header), "| --- | ---: |"]
        return lines + ["| {} | {} |".format(label, value) for label, value in rows]

    lines = ["# DbDeo run: {}".format(ddl.name), ""]
    lines += ["This file records the latest run of DbDeo on this DDL: when it took place, how long each stage took, "
              "the results and the versions used.", ""]
    lines += ["## Run", ""]
    lines += ["- Started: {}".format(started.isoformat(timespec="seconds"))]
    lines += ["- Finished: {}".format(finished.isoformat(timespec="seconds"))]
    lines += ["- Total time: {:.1f} s".format((finished - started).total_seconds()), ""]
    lines += ["## Stages", ""]
    lines += table(("Stage", "Seconds"), [(name, "{:.1f}".format(seconds)) for name, seconds in stages])
    lines += ["", "## Input", ""]
    lines += ["- File: data/{}".format(ddl.name)]
    lines += ["- Size: {} bytes".format(ddl.stat().st_size)]
    lines += ["- SHA-256: {}".format(hashlib.sha256(ddl.read_bytes()).hexdigest())]
    if renamed:
        lines += ["- Renamed tables (SQL keywords, suffix _tbl added): {}".format(", ".join(renamed))]
    lines += [""]
    lines += table(("Passed to DbDeo", "Statements"), kept_counts.most_common())
    if skipped_counts:
        lines += [""] + table(("Skipped (not supported by DbDeo)", "Statements"), skipped_counts.most_common())
    lines += ["", "## Results", ""]
    lines += table(("Smell", "Detections"), smells.most_common() + [("Total", sum(smells.values()))])
    lines += ["", "## Environment", ""]
    lines += ["- Tool: DbDeo, commit {}".format(DBDEO_COMMIT)]
    lines += ["- DbDeo sources SHA-256: {}".format(DBDEO_SOURCES_SHA256)]
    lines += ["- Python: {}".format(platform.python_version())]
    lines += ["- sqlparse: {}".format(sqlparse.__version__)]
    lines += ["- openpyxl: {}".format(openpyxl.__version__)]
    lines += ["- System: {} {}".format(platform.system(), platform.release()), ""]
    lines += ["## Files", ""]
    lines += ["- `report_{}.xlsx`: Excel report".format(ddl.stem)]
    lines += ["- `flatten_{}`: flattened DDL, i.e. what DbDeo actually read".format(ddl.name)]
    lines += ["- `ablation.xlsx`: effect of each input change on the results"]
    lines += ["- `dbSmellsData/`: raw DbDeo output", ""]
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


def main():
    parser = argparse.ArgumentParser(description="Analyze a DDL file with DbDeo.")
    parser.add_argument("ddl", help="path to the .sql file with the DDL")
    args = parser.parse_args()

    started = datetime.datetime.now().astimezone()
    stages = []

    # Step 1: find the DDL and flatten it.
    mark = time.perf_counter()
    ddl = find_ddl(args.ddl)
    ddl_text = read_text(ddl)
    kept, kept_counts, skipped_counts, renamed = prepare_ddl(ddl_text)
    stages.append(("Flatten the DDL", time.perf_counter() - mark))

    # Step 2: report what will and will not be analyzed.
    print("File: {}".format(ddl.name))
    if renamed:
        print("Renamed tables (SQL keywords, suffix _tbl added): {}".format(", ".join(renamed)))
    print_counts("Passed to DbDeo:", kept_counts)
    if skipped_counts:
        print_counts("Skipped (not supported by DbDeo):", skipped_counts)
    if not any(label.startswith("CREATE") for label in kept_counts):
        sys.exit("The file contains no CREATE TABLE or CREATE INDEX statements.")
    altered = sum(n for label, n in skipped_counts.items() if label.startswith("ALTER"))
    if altered:
        print("WARNING: keys added with ALTER TABLE ({} statements) are invisible "
              "to DbDeo.".format(altered))

    # Step 3: put the flattened DDL in a working folder, as DbDeo takes a folder as
    # input, not a file. It is a temporary folder, so that OneDrive does not interfere,
    # and the previous results stay in place until this run finishes.
    final_dir = results_dir(ddl)
    work_dir = Path(tempfile.mkdtemp(prefix="dbdeo_"))
    write_lines(work_dir / "ddl.sql", kept)

    # Step 4: run DbDeo.
    mark = time.perf_counter()
    exit_code = run_main(work_dir)
    stages.append(("Run DbDeo", time.perf_counter() - mark))
    if exit_code != 0:
        sys.exit("DbDeo failed (exit code {}).".format(exit_code))

    # Step 5: show the results and build the Excel report.
    output_dir = work_dir / "dbSmellsData"
    sanitize_log(output_dir / "dbdeo_log.txt", work_dir)
    # DbDeo writes the line endings of the system, so they are unified to get the same bytes everywhere.
    for name in ("ddl.txt", "aggregated_results.csv"):
        path = output_dir / name
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
    smells = count_smells(output_dir / "ddl.txt")
    print()
    if smells:
        print_counts("Detected smells:", smells)
    else:
        print("DbDeo did not detect any smells.")

    import sqlparse
    from report_xlsx import build_report

    mark = time.perf_counter()
    build_report(work_dir / "report_{}.xlsx".format(ddl.stem), ddl.name, ddl_text, work_dir / "ddl.sql",
                 output_dir / "ddl.txt", renamed, kept_counts, skipped_counts, sqlparse.__version__, DBDEO_COMMIT)
    stages.append(("Build the Excel report", time.perf_counter() - mark))

    # Step 6: give the flattened DDL its final name.
    (work_dir / "ddl.sql").replace(work_dir / "flatten_{}".format(ddl.name))

    # Step 7: measure the effect of each input change. It runs in temporary folders
    # and only adds ablation.xlsx to this run's folder.
    from ablation_dbdeo import run_ablation

    print()
    mark = time.perf_counter()
    run_ablation(ddl, ddl_text, work_dir)
    stages.append(("Ablation", time.perf_counter() - mark))

    # Step 8: write the run statistics and replace the previous results.
    write_readme(work_dir, ddl, started, datetime.datetime.now().astimezone(), stages,
                 kept_counts, skipped_counts, renamed, smells)
    publish_results(work_dir, final_dir)
    shutil.rmtree(str(work_dir), ignore_errors=True)
    print("\nResults: {}".format(final_dir))


if __name__ == "__main__":
    if sys.version_info < (3, 8):
        sys.exit("Python 3.8 or newer is required.")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    # When started with the system Python, set up the environment and restart this
    # script inside the virtual environment, where sqlparse and openpyxl are installed.
    if Path(sys.prefix).resolve() != VENV_DIR.resolve():
        ensure_environment()
        sys.exit(subprocess.call([str(VENV_PY), str(Path(__file__).resolve())] + sys.argv[1:]))
    main()
