#!/usr/bin/env python3
"""Measure how each input change in run_dbdeo.py affects DbDeo's results.

run_dbdeo.py calls this at the end of every run. It can also be used on its own:
    python ablation_dbdeo.py ../../data/<file>.sql

DbDeo is run on these variants of the DDL:
  raw             the original file, unchanged
  flatten_only    one statement per line, no MySQL fixes
  all_fixes       the input used by run_dbdeo.py
  only:<fix>      flattening plus this one fix
  without:<fix>   all fixes except this one

Besides the smell counts, each variant reports how well DbDeo understood the
schema, compared with the definitions in the all_fixes file:
  tables_named    tables whose name was read correctly
  tables_exact    tables whose set of columns was read exactly
  fks_read        foreign keys recognized as constraints
  fks_clean       recognized foreign keys with no stray words in their column list

The results are saved as ablation.xlsx next to the DDL.
"""
import csv
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import run_dbdeo as rd

FIXES = [fix[0] for fix in rd.MYSQL_FIXES] + ["keyword_tables"]
SMELL_COLUMNS = (
    "GodTable", "ObsoleteColumnTypes", "DuplicateColumnNames", "MulticolumnAttribute",
    "AdjacencyList", "MetadataAsData", "CloneTables", "ValuesInColDef",
    "IndexShotgun1", "IndexShotgun2", "IndexShotgun3",
)
FIDELITY_COLUMNS = ("tables_named", "tables_exact", "fks_read", "fks_clean")
STRAY_WORDS = {"ON", "UPDATE", "DELETE", "CASCADE", "RESTRICT", "NO", "ACTION", "SET", "NULL", "DEFAULT"}


def run_dbdeo(folder):
    """Run DbDeo on a folder with ddl.sql and return its smell counts, or None if it crashes."""
    if rd.run_main(folder, quiet=True) != 0:
        return None
    with open(str(folder / "dbSmellsData" / "aggregated_results.csv"), encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["Repo"] == "ddl.txt":
                return {name: int(row[name]) for name in SMELL_COLUMNS}
    return {name: 0 for name in SMELL_COLUMNS}


def measure_fidelity(sql_path, truth, log_path):
    """Compare what DbDeo's parser read from sql_path with the reference definitions."""
    from Model.MetaModel import MetaModel

    model = MetaModel()
    try:
        model.prepareMetaModel(str(sql_path), str(log_path))
    except Exception:
        return None

    scores = dict.fromkeys(FIDELITY_COLUMNS, 0)
    for statement in model.createStmtList:
        # A table renamed with the suffix _tbl in the reference keeps its plain name elsewhere.
        name = statement.tableName if statement.tableName in truth else statement.tableName + "_tbl"
        if name not in truth:
            continue
        scores["tables_named"] += 1
        columns = {c.columnName for c in statement.columnList if not c.isConstraint}
        scores["tables_exact"] += columns == set(truth[name][0])
        for column in statement.columnList:
            if column.isForeignKey and column.isConstraint:
                scores["fks_read"] += 1
                words = {str(word).upper() for word in column.referencedColumnList}
                scores["fks_clean"] += not words & STRAY_WORDS
    return scores


def run_ablation(ddl, text, out_dir):
    """Run DbDeo on all variants of the DDL and save ablation.xlsx in out_dir."""
    # Reference definitions come from the fully prepared file.
    from report_xlsx import build_ablation_report, load_tables

    sys.path[:0] = [str(rd.REPO_DIR), str(rd.REPO_DIR / "DbDeo")]
    variants = [("raw", None), ("flatten_only", FIXES), ("all_fixes", [])]
    variants += [("only:" + fix, [f for f in FIXES if f != fix]) for fix in FIXES]
    variants += [("without:" + fix, [fix]) for fix in FIXES]

    rows = []
    with tempfile.TemporaryDirectory() as temp:
        reference = Path(temp) / "reference.sql"
        reference.write_text("\n".join(rd.prepare_ddl(text)[0]) + "\n", encoding="utf-8")
        truth = load_tables(reference)

        for name, skip in variants:
            folder = Path(temp) / str(len(rows))
            folder.mkdir()
            sql_path = folder / "ddl.sql"
            if skip is None:
                shutil.copy2(str(ddl), str(sql_path))
            else:
                sql_path.write_text("\n".join(rd.prepare_ddl(text, skip)[0]) + "\n", encoding="utf-8")

            fidelity = measure_fidelity(sql_path, truth, Path(temp) / "log.txt")
            smells = run_dbdeo(folder)
            row = {"variant": name, "status": "ok" if smells is not None else "crash"}
            row.update(fidelity or dict.fromkeys(FIDELITY_COLUMNS, ""))
            row.update(smells or dict.fromkeys(SMELL_COLUMNS, ""))
            rows.append(row)

    key_count = sum(len(t[1]) for t in truth.values())
    build_ablation_report(out_dir / "ablation.xlsx", ddl.name, rows, len(truth), key_count)
    print("Ablation: {} variants, reference {} tables and {} foreign keys".format(len(rows), len(truth), key_count))


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python ablation_dbdeo.py ../../data/<file>.sql")
    ddl = rd.find_ddl(sys.argv[1])
    out_dir = rd.results_dir(ddl)
    out_dir.mkdir(parents=True, exist_ok=True)
    run_ablation(ddl, rd.read_text(ddl), out_dir)
    print("Results: {}".format(out_dir / "ablation.xlsx"))


if __name__ == "__main__":
    # Same as run_dbdeo.py: restart inside the virtual environment if needed.
    if Path(sys.prefix).resolve() != rd.VENV_DIR.resolve():
        rd.ensure_environment()
        sys.exit(subprocess.call([str(rd.VENV_PY), str(Path(__file__).resolve())] + sys.argv[1:]))
    main()
