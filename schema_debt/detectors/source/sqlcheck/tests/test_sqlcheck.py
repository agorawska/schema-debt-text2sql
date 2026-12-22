"""Tests of the SQLCheck runner and its report."""
import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from openpyxl import load_workbook

import assessment
import report_xlsx as report
import run_sqlcheck as rs
from tests import update_expected

EXPECTED = rs.PROJECT_DIR / "tests" / "expected_results.json"
OUTPUT = """==================== Results ===================

-------------------------------------------------
SQL Statement at line 7: create table article_partners ( id int(11) primary key, name varchar(255),
img_id varchar(255) );
[a.sql]: (HIGH RISK) (LOGICAL_DATABASE_DESIGN ANTI-PATTERN) Generic Primary Key
[Matching Expression: id at line 8]

[a.sql]: (HIGH RISK) (LOGICAL_DATABASE_DESIGN ANTI-PATTERN) Multi-Valued Attribute
[Matching Expression: id varchar at lines 9, 10]


-------------------------------------------------
SQL Statement at line 20: create table shop.other ( a float null );
[a.sql]: (MEDIUM RISK) (PHYSICAL_DATABASE_DESIGN ANTI-PATTERN) Imprecise Data Type
[Matching Expression: float at line 20]

[a.sql]: (HINTS) (QUERY ANTI-PATTERN) NULL Usage
[Matching Expression: null at line 20]


==================== Summary ===================
All Anti-Patterns and Hints  :: 4
>  High Risk   :: 2
>  Medium Risk :: 1
>  Low Risk    :: 0
>  Hints       :: 1
"""
DDL = "create table article_partners (id int);\ncreate table shop.other (a float);\ncreate table clean (a int);\n"


def run_on(sql):
    """Run the real SQLCheck on a temporary file and return its parsed rows."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "a.sql"
        path.write_text(sql, encoding="utf-8")
        return report.parse_output(rs.run_sqlcheck(path))


class ParseOutput(unittest.TestCase):
    def setUp(self):
        self.rows = report.parse_output(OUTPUT)

    def test_reads_all_findings(self):
        self.assertEqual(len(self.rows), 4)

    def test_reads_rule_category_and_risk(self):
        self.assertEqual(self.rows[0][:3], ("Generic Primary Key", report.LOGICAL, "High"))
        self.assertEqual(self.rows[3][:3], ("NULL Usage", report.QUERY, "Hint"))

    def test_second_finding_keeps_the_statement(self):
        self.assertEqual(self.rows[1][3], "article_partners")
        self.assertEqual(self.rows[1][6], 7)

    def test_reads_match_and_lines(self):
        self.assertEqual(self.rows[1][4:6], ("id varchar", "9, 10"))

    def test_reads_match_wrapped_over_lines(self):
        text = ("SQL Statement at line 1: create table a ( b int );\n"
                "[a.sql]: (HIGH RISK) (QUERY ANTI-PATTERN) JOIN Without Equality Check\n"
                "[Matching Expression: join_a int,\nb_join at line 3]\n")
        self.assertEqual(report.parse_output(text)[0][4:6], ("join_a int, b_join", "3"))

    def test_removes_schema_prefix(self):
        self.assertEqual(self.rows[2][3], "other")

    def test_reads_summary(self):
        summary = report.parse_summary(OUTPUT)
        self.assertEqual(summary["All Anti-Patterns and Hints"], 4)
        self.assertEqual(summary["Hints"], 1)


class TableNames(unittest.TestCase):
    def test_reads_quoted_and_prefixed_names(self):
        self.assertEqual(report.table_name("create table `s`.`a` (b int)"), "a")

    def test_reads_alter_table_and_index(self):
        self.assertEqual(report.table_name("alter table files add x int"), "files")
        self.assertEqual(report.table_name("create index i on orders (a)"), "orders")

    def test_statement_without_table(self):
        self.assertEqual(report.table_name("select 1"), report.NO_TABLE)

    def test_lists_tables_in_order(self):
        self.assertEqual(report.list_tables(DDL), ["article_partners", "other", "clean"])

    def test_lists_multi_line_tables(self):
        self.assertEqual(report.list_tables("create table a\n(\n b int\n);\n CREATE TABLE IF NOT EXISTS b (c int);"), ["a", "b"])


class Workbook(unittest.TestCase):
    def build(self, folder, name="report.xlsx"):
        path = Path(folder) / name
        self.assertEqual(report.build_report(path, "a.sql", DDL, OUTPUT, "abc"), 4)
        return path

    def test_has_all_sheets(self):
        with tempfile.TemporaryDirectory() as folder:
            book = load_workbook(self.build(folder))
        self.assertEqual(book.sheetnames, ["Summary", "Table coverage", "Detections", "By table", "Assessment", "Method"])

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

    def test_coverage_values(self):
        with tempfile.TemporaryDirectory() as folder:
            coverage = load_workbook(self.build(folder), data_only=True)["Table coverage"]
        self.assertEqual([coverage.cell(row=r, column=2).value for r in range(5, 11)], [3, 2, 2, 2, 1, 1])
        statuses = {coverage.cell(row=r, column=1).value: coverage.cell(row=r, column=5).value for r in (13, 14, 15)}
        self.assertEqual(statuses["clean"], "No detections")
        self.assertEqual(statuses["other"], "High or medium risk")

    def test_comparison_sheet_shows_both_counts(self):
        variant = OUTPUT.replace("NULL Usage", "Spaghetti Query Alert")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.xlsx"
            report.build_report(path, "a.sql", DDL, OUTPUT, "abc", variant_output=variant)
            book = load_workbook(path, data_only=True)
        self.assertIn("Without backticks", book.sheetnames)
        rows = {r[0]: r[2:5] for r in book["Without backticks"].iter_rows(min_row=5, values_only=True)}
        self.assertEqual(rows["NULL Usage"], (1, 0, -1))
        self.assertEqual(rows["Spaghetti Query Alert"], (0, 1, 1))
        self.assertEqual(rows["Total"], (4, 4, 0))

    def test_report_for_the_copy_has_no_comparison_and_names_the_change(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.xlsx"
            report.build_report(path, "a.sql", DDL, OUTPUT, "abc", input_changes="Backticks removed.")
            book = load_workbook(path)
        self.assertNotIn("Without backticks", book.sheetnames)
        text = [row[1] for row in book["Method"].iter_rows(values_only=True) if row[0] == "Input changes"]
        self.assertEqual(text, ["Backticks removed."])

    def test_same_input_gives_identical_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(self.build(folder, "a.xlsx").read_bytes(), self.build(folder, "b.xlsx").read_bytes())

    def test_archive_does_not_depend_on_the_system(self):
        with tempfile.TemporaryDirectory() as folder:
            with zipfile.ZipFile(self.build(folder)) as archive:
                entries = archive.infolist()
        for entry in entries:
            self.assertEqual((entry.compress_type, entry.create_system), (zipfile.ZIP_STORED, 0))


class Binaries(unittest.TestCase):
    def test_all_programs_match_their_hashes(self):
        for name, digest in rs.BINARIES.items():
            self.assertEqual(rs.file_hash(rs.BIN_DIR / name), digest, name)

    def test_picks_the_program_for_each_system(self):
        self.assertEqual(rs.binary_name("Windows", "AMD64"), "sqlcheck-windows-x86_64.exe")
        self.assertEqual(rs.binary_name("Linux", "x86_64"), "sqlcheck-linux-x86_64")
        self.assertEqual(rs.binary_name("Linux", "aarch64"), "sqlcheck-linux-aarch64")
        self.assertEqual(rs.binary_name("Darwin", "arm64"), "sqlcheck-macos-aarch64")
        self.assertEqual(rs.binary_name("Darwin", "x86_64"), "sqlcheck-macos-x86_64")

    def test_refuses_a_changed_program(self):
        with mock.patch.dict(rs.BINARIES, {rs.binary_name(): "0"}):
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "a.sql"
                path.write_text("select 1;", encoding="utf-8")
                with self.assertRaises(SystemExit):
                    rs.run_sqlcheck(path)

    def test_wrong_python_is_refused(self):
        with mock.patch.object(rs, "REQUIRED_PYTHON", (2, 7)):
            with self.assertRaises(SystemExit):
                rs.ensure_environment()

    def test_requirements_have_wheels(self):
        requirements = rs.REQUIREMENTS.read_text(encoding="utf-8")
        digests = {hashlib.sha256(wheel.read_bytes()).hexdigest() for wheel in rs.WHEELS_DIR.glob("*.whl")}
        pinned = [part.split()[0] for part in requirements.split("--hash=sha256:")[1:]]
        self.assertTrue(pinned)
        # The folder of Python libraries is shared by both tools, so it may hold more than this tool needs.
        self.assertTrue(set(pinned) <= digests)


class RealTool(unittest.TestCase):
    """Facts about SQLCheck that the report and the README rely on."""

    def rules(self, sql):
        return {row[0] for row in run_on(sql)}

    def test_output_does_not_depend_on_the_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.sql"
            path.write_text("create table a (id int primary key);", encoding="utf-8")
            output = rs.run_sqlcheck(path)
        self.assertNotIn(folder, output)
        self.assertNotIn("\r", output)

    def test_generic_primary_key(self):
        self.assertIn("Generic Primary Key", self.rules("create table a (id int primary key);"))

    def test_multi_valued_attribute(self):
        self.assertIn("Multi-Valued Attribute", self.rules("create table a (user_id varchar(9));"))

    def test_recursive_dependency_on_one_line(self):
        sql = "create table a (b int primary key, c int, foreign key (c) references a (b));"
        self.assertIn("Recursive Dependency", self.rules(sql))

    def test_recursive_dependency_misses_multi_line_table(self):
        sql = "create table a\n(\n b int primary key,\n c int,\n foreign key (c) references a (b)\n);"
        self.assertNotIn("Recursive Dependency", self.rules(sql))

    def test_backticks_stop_name_based_rules(self):
        rules = self.rules("create table `a` (`id` varchar(9) primary key, `agree1` int);")
        self.assertFalse({"Generic Primary Key", "Multi-Valued Attribute", "Metadata Tribbles"} & rules)

    def test_recursive_dependency_works_with_backticks(self):
        sql = "CREATE TABLE `a` (\n `b` int,\n FOREIGN KEY (`b`) REFERENCES `a` (`b`)\n);"
        self.assertIn("Recursive Dependency", self.rules(sql))

    def test_missing_keys_are_never_reported(self):
        rules = self.rules("create table a (b int);")
        self.assertNotIn("Primary Key Does Not Exist", rules)
        self.assertNotIn("Foreign Key Does Not Exist", rules)

    def test_all_reported_rules_are_described(self):
        known = {rule[0] for rule in report.RULES}
        sql = rs.PROJECT_DIR / "tests" / "sample_schema.sql"
        self.assertTrue({row[0] for row in run_on(sql.read_text(encoding="utf-8"))} <= known)


class ReadTables(unittest.TestCase):
    def test_reads_columns_and_keys(self):
        info = assessment.read_tables("CREATE TABLE `a` (`id` int NOT NULL, `b` varchar(9) DEFAULT 'x, (y', "
                                      "PRIMARY KEY (`id`), KEY `k` (`b`), "
                                      "CONSTRAINT `f` FOREIGN KEY (`b`) REFERENCES `c` (`d`));")["a"]
        self.assertEqual(info.columns, {"id": "int", "b": "varchar(9)"})
        self.assertEqual(info.primary_key, ["id"])
        self.assertEqual(info.foreign_keys, [("b", "c")])

    def test_reads_keys_written_in_a_column(self):
        info = assessment.read_tables("create table a (b int primary key, c int references d (e));")["a"]
        self.assertEqual(info.primary_key, ["b"])
        self.assertEqual(info.foreign_keys, [("c", "d")])

    def test_reads_keys_from_alter_table(self):
        info = assessment.read_tables("create table a (b int);\nalter table a add primary key (b), "
                                      "add constraint f foreign key (b) references c (d);")["a"]
        self.assertEqual(info.primary_key, ["b"])
        self.assertEqual(info.foreign_keys, [("b", "c")])

    def test_a_column_named_key_is_not_an_index(self):
        info = assessment.read_tables("create table a (key varchar(45), key k (b), b int);")["a"]
        self.assertEqual(list(info.columns), ["key", "b"])

    def test_removes_schema_and_index_length(self):
        info = assessment.read_tables("create table s.a (b text, primary key (b(10)));")["a"]
        self.assertEqual(info.primary_key, ["b"])


class Assessment(unittest.TestCase):
    def verdict(self, rule, sql, match="", category=report.LOGICAL, risk="High", table="a"):
        row = (rule, category, risk, table, match, "1", 1)
        return assessment.assess([row], sql)[0][0]

    def test_generic_key(self):
        self.assertEqual(self.verdict("Generic Primary Key", "create table a (id int primary key);"), "Confirmed")
        self.assertEqual(self.verdict("Generic Primary Key", "create table a (id int, b int primary key);"), "False alarm")

    def test_multi_valued(self):
        key = "create table a (x_id varchar(9), primary key (x_id));"
        self.assertEqual(self.verdict("Multi-Valued Attribute", key), "False alarm")
        foreign = "create table a (x_id varchar(9), foreign key (x_id) references b (c));"
        self.assertEqual(self.verdict("Multi-Valued Attribute", foreign), "False alarm")
        self.assertEqual(self.verdict("Multi-Valued Attribute", "create table a (x_id varchar(9));"), "Unclear")

    def test_recursive(self):
        self.assertEqual(self.verdict("Recursive Dependency", "create table a (b int references a (c));"), "Confirmed")
        result = assessment.assess([("Recursive Dependency", report.LOGICAL, "High", "a", "", "1", 1)],
                                   "create table a (b int references a_type (c));")
        self.assertEqual(result, [("False alarm", "The table has no foreign key to itself. The rule matched a_type.")])

    def test_tribbles_needs_a_name_the_rule_can_see(self):
        self.assertEqual(self.verdict("Metadata Tribbles", "create table a (agree1 int);"), "Confirmed")
        self.assertEqual(self.verdict("Metadata Tribbles", "create table a (`agree1` int);"), "False alarm")
        self.assertEqual(self.verdict("Metadata Tribbles", "create table a (b int) charset utf8 ;"), "False alarm")

    def test_files(self):
        self.assertEqual(self.verdict("Files Are Not SQL Data Types", "create table a (file_path varchar(9));"), "Confirmed")
        self.assertEqual(self.verdict("Files Are Not SQL Data Types", "create table a (b int);"), "False alarm")

    def test_attribute_value(self):
        self.assertEqual(self.verdict("Entity-Attribute-Value Pattern", "create table a (b int);"), "False alarm")
        self.assertEqual(self.verdict("Entity-Attribute-Value Pattern", "create table a (b_value int);"), "Unclear")

    def test_imprecise(self):
        self.assertEqual(self.verdict("Imprecise Data Type", "create table a (b float);"), "Confirmed")
        self.assertEqual(self.verdict("Imprecise Data Type", "create table a (real_name int);"), "False alarm")

    def test_query_rule_on_a_table_is_a_false_alarm(self):
        self.assertEqual(self.verdict("Spaghetti Query Alert", "create table a (b int);", category=report.QUERY), "False alarm")

    def test_hints_and_unknown_cases_are_not_assessed(self):
        sql = "create table a (b int);"
        self.assertEqual(self.verdict("NULL Usage", sql, category=report.QUERY, risk="Hint"), "Not assessed")
        self.assertEqual(self.verdict("Values In Definition", sql), "Not assessed")
        self.assertEqual(self.verdict("Generic Primary Key", sql, table=report.NO_TABLE), "Not assessed")

    def test_sheet_counts_each_rule_and_detections_show_the_reason(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.xlsx"
            report.build_report(path, "a.sql", DDL, OUTPUT, "abc")
            book = load_workbook(path, data_only=True)
        rows = {r[0]: r[2:7] for r in book["Assessment"].iter_rows(values_only=True)}
        self.assertEqual(rows["Imprecise Data Type"], (1, 1, 0, 0, 0))
        self.assertEqual(rows["NULL Usage"], (1, 0, 0, 0, 1))
        self.assertEqual(rows["Total"], (4, 1, 2, 0, 1))
        self.assertEqual(rows["Share of all detections"], (1, 0.25, 0.5, 0, 0.25))
        self.assertEqual(book["Detections"]["H1"].value, "Assessment")
        self.assertEqual(book["Detections"]["H4"].value, "Confirmed")
        self.assertEqual(book["Detections"]["I4"].value,
                         "The column has a floating point type, which stores approximate values. Column: a.")


class Variant(unittest.TestCase):
    def test_removes_only_backticks(self):
        self.assertEqual(rs.without_backticks(b"create table `a` (`b` int);"), b"create table a (b int);")

    def test_schemas_are_the_ddl_files_in_the_data_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.sql").write_text("", encoding="utf-8")
            (Path(folder) / "notes.txt").write_text("", encoding="utf-8")
            with mock.patch.object(rs, "DATA_DIR", Path(folder)):
                self.assertEqual([p.name for p in rs.discover_schemas()], ["a.sql"])
        self.assertEqual(rs.results_dir(Path("x/a.sql")), rs.RESULTS_ROOT / "a")

    def test_readme_of_the_subfolder_names_its_files(self):
        with tempfile.TemporaryDirectory() as folder:
            rs.write_variant_readme(Path(folder), Path("a.sql"))
            text = (Path(folder) / "README.md").read_text(encoding="utf-8")
        for name in ("no_backticks_a.sql", "sqlcheck_output_no_backticks.txt", "report_a_no_backticks.xlsx"):
            self.assertIn(name, text)

    def test_name_rules_fire_without_backticks(self):
        sql = rs.without_backticks(b"create table `a` (`id` varchar(9) primary key);").decode("utf-8")
        rules = {row[0] for row in run_on(sql)}
        self.assertIn("Generic Primary Key", rules)
        self.assertIn("Multi-Valued Attribute", rules)


class PublishResults(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.staging, self.final = root / "staging", root / "results"
        self.staging.mkdir()
        (self.staging / "report.txt").write_text("new", encoding="utf-8")

    def make_final(self):
        self.final.mkdir()
        (self.final / "report.txt").write_text("old", encoding="utf-8")
        (self.final / "stale.txt").write_text("old", encoding="utf-8")

    def test_first_run(self):
        rs.publish_results(self.staging, self.final)
        self.assertEqual((self.final / "report.txt").read_text(encoding="utf-8"), "new")

    def test_overwrites_results_and_keeps_other_files(self):
        self.make_final()
        rs.publish_results(self.staging, self.final)
        self.assertEqual((self.final / "report.txt").read_text(encoding="utf-8"), "new")
        self.assertTrue((self.final / "stale.txt").exists())

    def test_old_results_stay_when_a_file_is_locked(self):
        self.make_final()
        with mock.patch("builtins.open", side_effect=PermissionError):
            with self.assertRaises(SystemExit):
                rs.publish_results(self.staging, self.final)
        self.assertEqual((self.final / "report.txt").read_text(encoding="utf-8"), "old")


@unittest.skipUnless(EXPECTED.exists(), "The expected results are missing")
class PublishedResults(unittest.TestCase):
    """The recorded results. Skipped for DDL files that are not available."""

    def setUp(self):
        self.expected = json.loads(EXPECTED.read_text(encoding="utf-8"))

    def test_results_match(self):
        for name, values in self.expected["ddl"].items():
            path = rs.DATA_DIR / name
            with self.subTest(name):
                if not path.exists():
                    self.skipTest("{} is not available".format(name))
                self.assertEqual(rs.file_hash(path), values["sha256"])
                self.assertEqual(report.parse_summary(rs.run_sqlcheck(path)), values["summary"])

    def test_schema_folders_keep_the_two_runs_apart(self):
        for ddl in rs.discover_schemas():
            folder = rs.results_dir(ddl)
            if not (folder / rs.VARIANT_DIR).exists():
                self.skipTest("No outputs are available. Run reproduce.py first.")
            with self.subTest(ddl.name):
                self.assertEqual({path.name for path in folder.iterdir()},
                                 {"README.md", "sqlcheck_output.txt", "report_{}.xlsx".format(ddl.stem),
                                  rs.VARIANT_DIR})
                self.assertEqual({path.name for path in (folder / rs.VARIANT_DIR).iterdir()},
                                 {"README.md", "no_backticks_{}".format(ddl.name), "sqlcheck_output_no_backticks.txt",
                                  "report_{}_no_backticks.xlsx".format(ddl.stem)})

    def test_outputs_are_identical(self):
        outputs = self.expected["outputs"]
        if not all((rs.DATA_DIR / name).exists() for name in self.expected["ddl"]):
            self.skipTest("Not all DDL files are available.")
        if not any((rs.RESULTS_ROOT / name).exists() for name in outputs):
            self.skipTest("No outputs are available. Run reproduce.py first.")
        self.assertEqual(update_expected.output_files(), sorted(outputs))
        for name, digest in outputs.items():
            with self.subTest(name):
                self.assertEqual(rs.file_hash(rs.RESULTS_ROOT / name), digest)


if __name__ == "__main__":
    unittest.main()
