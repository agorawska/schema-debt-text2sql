"""Tests of the Excel reports and of the assessment."""
import collections
import tempfile
import unittest
import zipfile
from pathlib import Path

from openpyxl import load_workbook

import assessment
import report_xlsx as report
import run_dbdeo as rd

DETECTIONS = """Detected: God Table Found in following statement: create table big (a int);
Detected: Obsolete Column TypesFound in following statement: create table big (a text);
 in following column a of table big
Detected: Duplicate Column Names Found in following statement: create table big (a text);
 in following column a and in column a of table small
Detected: Index Shotgun Variant: 1
Detected: Index Shotgun Variant: 2 Missing index for the primary/foreign key : ['small', 'id']
"""


def write_tables(folder, *statements):
    path = Path(folder) / "ddl.sql"
    path.write_text("\n".join(statements) + "\n", encoding="utf-8")
    return path


class Definitions(unittest.TestCase):
    def test_splits_at_top_level_commas(self):
        self.assertEqual(report.split_definitions("a int, b decimal(10, 2)"), ["a int", "b decimal(10, 2)"])

    def test_ignores_comma_in_string(self):
        self.assertEqual(report.split_definitions("a varchar(9) default 'x, y', b int"),
                         ["a varchar(9) default 'x, y'", "b int"])

    def test_ignores_parenthesis_in_string(self):
        self.assertEqual(len(report.split_definitions("a varchar(9) default '(', b int")), 2)


class LoadTables(unittest.TestCase):
    def test_reads_columns_and_foreign_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_tables(folder, "create table a (b int primary key, c clob, foreign key (b) references d (e));")
            columns, keys = report.load_tables(path)["a"]
        self.assertEqual(columns, {"b": "int", "c": "json"})
        self.assertEqual(keys, [("b", "d")])


class ParseEntries(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.result = Path(self.temp.name) / "ddl.txt"
        self.result.write_text(DETECTIONS, encoding="utf-8")
        sql = write_tables(self.temp.name, "create table big (a text);", "create table small (id int, a int);")
        self.rows = report.read_entries(self.result, report.load_tables(sql), [])

    def row(self, name, variant=report.NO_VARIANT):
        return next(r for r in self.rows if r[0] == name and r[1] == variant)

    def test_reads_all_entries_spanning_several_lines(self):
        self.assertEqual(len(self.rows), 5)

    def test_duplicate_keeps_both_tables(self):
        row = self.row("Duplicate Column Names")
        self.assertEqual((row[2], row[3], row[5]), ("big", "a", "small"))
        self.assertIn("int", row[4])

    def test_obsolete_reads_type(self):
        self.assertEqual(self.row("Obsolete Column Types")[4], "type: text")

    def test_index_shotgun_reads_table_and_column(self):
        row = self.row("Index Shotgun", 2)
        self.assertEqual((row[2], row[3]), ("small", "id"))

    def test_whole_schema_entry(self):
        self.assertEqual(self.row("Index Shotgun", 1)[2], report.WHOLE_SCHEMA)

    def test_restores_renamed_tables(self):
        self.result.write_text("Detected: God Table Found in following statement: create table session_tbl (a int);\n",
                               encoding="utf-8")
        sql = write_tables(self.temp.name, "create table session_tbl (a int);")
        rows = report.read_entries(self.result, report.load_tables(sql), ["session"])
        self.assertEqual(rows[0][2], "session")

    def test_missing_result_file_gives_no_rows(self):
        self.assertEqual(report.read_entries(Path(self.temp.name) / "none.txt", {}, []), [])


class TableLinks(unittest.TestCase):
    def test_counts_keys_from_alter_table(self):
        tables = {"a": ({}, [("x", "b")]), "b": ({}, []), "c": ({}, [])}
        links, linked = report.table_links(tables, "alter table s.c add constraint f foreign key (y) references s.b (z);", [])
        self.assertEqual(links["b"], [0, 2])
        self.assertEqual(linked, {"a", "b", "c"})

    def test_self_reference_is_not_a_link(self):
        links, linked = report.table_links({"a": ({}, [("x", "a")])}, "", [])
        self.assertEqual(linked, set())
        self.assertEqual(links["a"], [1, 0])


class Assessment(unittest.TestCase):
    def setUp(self):
        wide = {"c{}".format(number): "int" for number in range(11)}
        self.tables = {"wide": (wide, []), "narrow": ({"a": "int"}, []),
                       "tree": ({"parent": "int"}, [("parent", "tree")]),
                       "numbered": ({"agree1": "int", "agree2": "int"}, []),
                       "payments": ({"p24_order": "int", "p24_method": "int"}, []),
                       "meta": ({"a": "varchar(9)", "b": "varchar(9)", "c": "int"}, []),
                       "pairs": ({"a": "varchar(9)", "a_value": "varchar(9)", "c": "int"}, []),
                       "one": ({"x": "int(10)", "y": "int(10)"}, []), "two": ({"x": "varchar(9)", "y": "int(11)"}, [])}

    def verdict(self, name, table, column="", other="", variant=report.NO_VARIANT):
        return assessment.assess([(name, variant, table, column, "", other)], self.tables, [])[0][0]

    def test_god_table_counts_columns(self):
        self.assertEqual(self.verdict("God Table", "wide"), "Confirmed")
        self.assertEqual(self.verdict("God Table", "narrow"), "False alarm")

    def test_duplicate_compares_base_types(self):
        self.assertEqual(self.verdict("Duplicate Column Names", "one", "x", "two"), "Confirmed")
        self.assertEqual(self.verdict("Duplicate Column Names", "one", "y", "two"), "False alarm")
        self.assertEqual(self.verdict("Duplicate Column Names", "one", "z", "two"), "Not assessed")

    def test_multicolumn_needs_names_differing_only_by_a_number(self):
        self.assertEqual(self.verdict("Multicolumn Attribute", "numbered"), "Confirmed")
        self.assertEqual(self.verdict("Multicolumn Attribute", "payments"), "False alarm")

    def test_adjacency_needs_a_key_to_the_same_table(self):
        self.assertEqual(self.verdict("Adjacency List", "tree"), "Confirmed")
        self.assertEqual(self.verdict("Adjacency List", "narrow"), "False alarm")

    def test_metadata_needs_a_column_for_values(self):
        self.assertEqual(self.verdict("Metadata as Data", "meta"), "False alarm")
        self.assertEqual(self.verdict("Metadata as Data", "pairs"), "Unclear")

    def test_rules_judged_as_a_whole(self):
        self.assertEqual(self.verdict("Obsolete Column Types", "narrow"), "False alarm")
        self.assertEqual(self.verdict("Index Shotgun", report.WHOLE_SCHEMA, variant=1), "Unclear")
        self.assertEqual(self.verdict("Index Shotgun", "narrow", variant=2), "False alarm")
        self.assertEqual(self.verdict("Index Shotgun", "narrow", variant=3), "False alarm")

    def test_rule_without_a_check_is_not_assessed(self):
        self.assertEqual(self.verdict("Clone Tables", "narrow"), "Not assessed")

    def test_finds_renamed_tables(self):
        tables = {"session_tbl": ({"parent": "int"}, [("parent", "session_tbl")])}
        row = ("Adjacency List", report.NO_VARIANT, "session", "parent", "", "")
        self.assertEqual(assessment.assess([row], tables, ["session"])[0][0], "Confirmed")

    def test_every_smell_has_a_description(self):
        for name, variant, _ in report.RULES:
            self.assertTrue(assessment.describe(name, variant))


class Workbooks(unittest.TestCase):
    def test_build_report_has_all_sheets(self):
        with tempfile.TemporaryDirectory() as folder:
            sql = write_tables(folder, "create table big (a text);", "create table small (id int, a int);")
            result = Path(folder) / "ddl.txt"
            result.write_text(DETECTIONS, encoding="utf-8")
            path = Path(folder) / "report.xlsx"
            count = report.build_report(path, "ddl.sql", "", sql, result, [], collections.Counter({"CREATE TABLE": 2}),
                                        collections.Counter(), "0.0", "abc")
            book = load_workbook(path)
        self.assertEqual(count, 5)
        self.assertEqual(book.sheetnames, ["Summary", "Table coverage", "Detections", "By table", "Assessment", "Method"])
        self.assertEqual(book["Detections"].max_row, 6)

    def build(self, folder, name="report.xlsx"):
        sql = write_tables(folder, "create table big (a text);", "create table small (id int, a int);")
        result = Path(folder) / "ddl.txt"
        result.write_text(DETECTIONS, encoding="utf-8")
        path = Path(folder) / name
        report.build_report(path, "ddl.sql", "", sql, result, [], collections.Counter({"CREATE TABLE": 2}),
                            collections.Counter(), "0.0", "abc")
        return path

    def test_assessment_sheet_counts_each_smell(self):
        with tempfile.TemporaryDirectory() as folder:
            book = load_workbook(self.build(folder), data_only=True)
        rows = {(r[0], r[1]): r[2:7] for r in book["Assessment"].iter_rows(values_only=True)}
        self.assertEqual(rows[("God Table", report.NO_VARIANT)], (1, 0, 1, 0, 0))
        self.assertEqual(rows[("Index Shotgun", 1)], (1, 0, 0, 1, 0))
        self.assertEqual(rows[("Total", None)], (5, 1, 3, 1, 0))
        self.assertEqual(rows[("Share of all detections", None)], (1, 0.2, 0.6, 0.2, 0))
        self.assertEqual(book["Detections"]["G1"].value, "Assessment")
        self.assertEqual(book["Detections"]["H1"].value, "Why")

    def test_every_formula_has_a_stored_value(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.build(folder)
            formulas, values = load_workbook(path), load_workbook(path, data_only=True)
        checked = 0
        for sheet in formulas.worksheets:
            for row in sheet.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        checked += 1
                        self.assertIsNotNone(values[sheet.title][cell.coordinate].value, cell.coordinate)
        self.assertGreater(checked, 10)

    def test_stored_values_are_correct(self):
        with tempfile.TemporaryDirectory() as folder:
            book = load_workbook(self.build(folder), data_only=True)
        summary, coverage = book["Summary"], book["Table coverage"]
        self.assertEqual(summary["C19"].value, 5)
        self.assertEqual(summary["C5"].value, 1)
        self.assertEqual(coverage["B5"].value, 2)
        self.assertEqual(coverage["B6"].value, 2)
        self.assertEqual(coverage["B7"].value, 2)
        self.assertEqual(coverage["C6"].value, 1)
        statuses = {coverage.cell(row=r, column=1).value: coverage.cell(row=r, column=10).value for r in (16, 17)}
        self.assertEqual(statuses, {"big": "Other smells", "small": "Other smells"})

    def test_same_input_gives_identical_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            first = self.build(folder, "a.xlsx").read_bytes()
            second = self.build(folder, "b.xlsx").read_bytes()
        self.assertEqual(first, second)

    def test_archive_does_not_depend_on_the_system(self):
        with tempfile.TemporaryDirectory() as folder:
            with zipfile.ZipFile(self.build(folder)) as archive:
                entries = archive.infolist()
        self.assertTrue(entries)
        for entry in entries:
            self.assertEqual(entry.compress_type, zipfile.ZIP_STORED)
            self.assertEqual(entry.create_system, 0)
            self.assertEqual(entry.date_time, (2000, 1, 1, 0, 0, 0))

    def test_ablation_labels_cover_all_fixes(self):
        self.assertEqual({fix[0] for fix in report.ABLATION_FIXES},
                         {fix[0] for fix in rd.MYSQL_FIXES} | {"keyword_tables"})

    def test_build_ablation_report(self):
        keys = [fix[0] for fix in report.ABLATION_FIXES]
        names = ["raw", "flatten_only", "all_fixes"] + ["only:" + k for k in keys] + ["without:" + k for k in keys]
        rows = [{"variant": name, "status": "ok", "GodTable": 1, "CloneTables": 0} for name in names]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ablation.xlsx"
            report.build_ablation_report(path, "ddl.sql", rows, 2, 1)
            book = load_workbook(path)
        self.assertEqual(book.sheetnames, ["Overview", "Without one fix", "Only one fix", "Legend"])
        headers = [cell.value for cell in book["Overview"][4]]
        self.assertIn("God Table", headers)
        self.assertNotIn("Clone Tables", headers)


if __name__ == "__main__":
    unittest.main()
