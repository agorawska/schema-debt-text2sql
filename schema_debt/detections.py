"""List every detection of DbDeo and SQLCheck with its assessment in one CSV file, and count the affected tables.

Reads the sheet "Detections" of the Excel reports in detectors/results/. For SQLCheck, this is the run on the DDL without
backticks, on which the numbers in the paper are based.

Usage: uv run python schema_debt/detections.py
"""
import csv
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "detectors" / "results"
REPORTS = {"DbDeo": RESULTS / "dbdeo/compact_schema/report_compact_schema.xlsx",
           "SQLCheck": RESULTS / "sqlcheck/compact_schema/no_backticks/report_compact_schema_no_backticks.xlsx"}
HEAD = ["tool", "rule", "table", "other_table", "column_or_match", "assessment", "reason"]
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def read_sheet(path, name):
    """Rows of a sheet as dictionaries, keyed by the header row."""
    with zipfile.ZipFile(path) as z:
        text = lambda node: "".join(t.text or "" for t in node.iter(NS + "t"))  # noqa: E731
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            shared = [text(x) for x in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))]
        names = [s.get("name") for s in ElementTree.fromstring(z.read("xl/workbook.xml")).find(NS + "sheets")]
        sheet = ElementTree.fromstring(z.read(f"xl/worksheets/sheet{names.index(name) + 1}.xml"))
    rows = []
    for row in sheet.iter(NS + "row"):
        cells = {}
        for c in row:
            value = c.find(NS + "v")
            cells[re.match("[A-Z]+", c.get("r"))[0]] = (
                shared[int(value.text)] if c.get("t") == "s" else text(c) if value is None else value.text or "")
        rows.append(cells)
    return [{title: row.get(col, "") for col, title in rows[0].items()} for row in rows[1:]]


def detections():
    out = []
    for tool, path in REPORTS.items():
        for x in read_sheet(path, "Detections"):
            out.append([tool, x.get("Smell") or x["Rule"], x["Table"], x.get("Other table", ""),
                        x.get("Column", x.get("Matched text", "")), x["Assessment"], x["Why"]])
    return out


def affected_tables(rows, without=()):
    """Tables with a confirmed detection; for a duplicate column, both tables count."""
    return {t for _, rule, table, other, _, assessment, _ in rows if assessment == "Confirmed" and rule not in without
            for t in (table, other) if t}


def main():
    rows = detections()
    with open(HERE / "detections.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerows([HEAD] + rows)
    print(f"{len(rows)} detections, {sum(x[5] == 'Confirmed' for x in rows)} confirmed; affected tables: "
          f"{len(affected_tables(rows))}, without Generic Primary Key: {len(affected_tables(rows, ['Generic Primary Key']))}")


if __name__ == "__main__":
    main()
