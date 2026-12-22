"""Tests that run the real, pinned DbDeo."""
import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import ablation_dbdeo
import run_dbdeo as rd
from tests import update_expected

SAMPLE = rd.PROJECT_DIR / "tests" / "sample_schema.sql"
EXPECTED = rd.PROJECT_DIR / "tests" / "expected_results.json"
SAMPLE_SMELLS = {
    "GodTable": 1, "ObsoleteColumnTypes": 4, "DuplicateColumnNames": 1, "MulticolumnAttribute": 1,
    "AdjacencyList": 1, "MetadataAsData": 1, "CloneTables": 2, "ValuesInColDef": 0,
    "IndexShotgun1": 0, "IndexShotgun2": 1, "IndexShotgun3": 1,
}
HAS_DBDEO = True  # DbDeo is part of the project, see ../../vendor


def analyze(text, folder):
    """Prepare a DDL, run DbDeo on it and return the smell counts."""
    folder = Path(folder)
    (folder / "ddl.sql").write_text("\n".join(rd.prepare_ddl(text)[0]) + "\n", encoding="utf-8")
    return ablation_dbdeo.run_dbdeo(folder)


def read_model(sql):
    from Model.MetaModel import MetaModel

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "ddl.sql"
        path.write_text("\n".join(rd.prepare_ddl(sql)[0]) + "\n", encoding="utf-8")
        model = MetaModel()
        model.prepareMetaModel(str(path), str(Path(folder) / "log.txt"))
    return model


@unittest.skipUnless(HAS_DBDEO, "DbDeo is not installed")
class Setup(unittest.TestCase):
    def test_installed_sources_match_the_pin(self):
        self.assertEqual(rd.sources_hash(rd.REPO_DIR), rd.DBDEO_SOURCES_SHA256)


@unittest.skipUnless(HAS_DBDEO, "DbDeo is not installed")
class SampleSchema(unittest.TestCase):
    def test_detects_known_smells(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(analyze(rd.read_text(SAMPLE), folder), SAMPLE_SMELLS)

    def test_two_runs_give_identical_output(self):
        outputs = []
        for _ in range(2):
            with tempfile.TemporaryDirectory() as folder:
                analyze(rd.read_text(SAMPLE), folder)
                outputs.append((Path(folder) / "dbSmellsData" / "ddl.txt").read_bytes())
        self.assertEqual(outputs[0], outputs[1])


@unittest.skipUnless(HAS_DBDEO, "DbDeo is not installed")
class ParserReadsPreparedInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path[:0] = [str(rd.REPO_DIR), str(rd.REPO_DIR / "DbDeo")]

    def columns(self, sql):
        statement = read_model(sql).createStmtList[0]
        return statement, {c.columnName: c.shortColumnType for c in statement.columnList if not c.isConstraint}

    def test_if_not_exists(self):
        statement, columns = self.columns("create table if not exists foo (id int, name varchar(10));")
        self.assertEqual(statement.tableName, "foo")
        self.assertEqual(set(columns), {"id", "name"})

    def test_mysqldump_keys_are_not_columns(self):
        _, columns = self.columns("CREATE TABLE `foo` (`id` int, `name` varchar(10), UNIQUE KEY `u_date` (`name`), "
                                  "KEY `k_int` (`name`)) ENGINE=InnoDB;")
        self.assertEqual(set(columns), {"id", "name"})

    def test_mysqldump_key_becomes_an_index(self):
        model = read_model("CREATE TABLE foo (id int, KEY k (id));")
        self.assertEqual(len(model.createIndexStmtList), 1)

    def test_on_update_keeps_timestamp_type(self):
        _, columns = self.columns("create table foo (t timestamp default current_timestamp on update current_timestamp);")
        self.assertEqual(columns["t"], "TIMESTAMP")

    def test_temporary_table_keeps_text_type(self):
        _, columns = self.columns("create temporary table foo (a text charset utf8);")
        self.assertEqual(columns["a"], "TEXT")

    def test_foreign_key_is_recognized(self):
        statement, _ = self.columns("create table a (b int, constraint f foreign key (b) references c (d) on delete cascade);")
        keys = [c for c in statement.columnList if c.isForeignKey and c.isConstraint]
        self.assertEqual(len(keys), 1)
        self.assertEqual(keys[0].referencedTable, "c")


@unittest.skipUnless(HAS_DBDEO and EXPECTED.exists(), "DbDeo or the expected results are missing")
class PublishedResults(unittest.TestCase):
    """The results reported in the paper. Skipped for DDL files that are not available."""

    def test_outputs_are_identical(self):
        recorded = json.loads(EXPECTED.read_text(encoding="utf-8"))
        expected = recorded["outputs"]
        if not all((rd.DATA_DIR / name).exists() for name in recorded["ddl"]):
            self.skipTest("Not all DDL files are available.")
        if not any((rd.RESULTS_ROOT / name).exists() for name in expected):
            self.skipTest("No outputs are available. Run reproduce.py first.")
        self.assertEqual(update_expected.output_files(), sorted(expected))
        for name, digest in expected.items():
            with self.subTest(name):
                self.assertEqual(update_expected.file_hash(rd.RESULTS_ROOT / name), digest)

    def test_results_match(self):
        expected = json.loads(EXPECTED.read_text(encoding="utf-8"))["ddl"]
        for name, values in expected.items():
            path = rd.DATA_DIR / name
            with self.subTest(name):
                if not path.exists():
                    self.skipTest("{} is not available".format(name))
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), values["sha256"])
                with tempfile.TemporaryDirectory() as folder:
                    self.assertEqual(analyze(rd.read_text(path), folder), values["smells"])


if __name__ == "__main__":
    unittest.main()
