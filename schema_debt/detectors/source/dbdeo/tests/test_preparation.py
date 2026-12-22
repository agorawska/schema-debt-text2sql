"""Tests of how run_dbdeo.py prepares a DDL for DbDeo."""
import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import run_dbdeo as rd


def prepare(sql, skip=()):
    return rd.prepare_ddl(sql, skip)[0]


class SplitStatements(unittest.TestCase):
    def test_splits_at_semicolons(self):
        self.assertEqual(len(rd.split_statements("create table a (b int); create table c (d int);")), 2)

    def test_ignores_semicolon_in_string(self):
        self.assertEqual(len(rd.split_statements("create table a (b varchar(9) default 'x;y');")), 1)

    def test_ignores_semicolon_in_comment(self):
        self.assertEqual(len(rd.split_statements("-- a;b\ncreate table a (b int);")), 1)

    def test_keeps_statement_without_semicolon(self):
        self.assertEqual(len(rd.split_statements("create table a (b int)")), 1)

    def test_does_not_glue_statements_with_block_keywords(self):
        sql = "create table a (begin_at int, end_at int);\ncreate table b (c int);"
        self.assertEqual(len(rd.split_statements(sql)), 2)


class FlattenStatement(unittest.TestCase):
    def test_makes_one_line(self):
        self.assertEqual(rd.flatten_statement("create table a\n(\n  b int\n);"), "create table a ( b int );")

    def test_removes_comments(self):
        self.assertNotIn("note", rd.flatten_statement("create table a ( -- note\n b int);"))

    def test_removes_schema_prefix(self):
        self.assertEqual(rd.flatten_statement("create table s.a (b int);"), "create table a (b int);")

    def test_removes_two_part_prefix(self):
        self.assertEqual(rd.flatten_statement("create table d.s.a (b int);"), "create table a (b int);")

    def test_removes_backticks(self):
        self.assertEqual(rd.flatten_statement("create table `a` (`b` int);"), "create table a (b int);")

    def test_removes_square_brackets(self):
        self.assertEqual(rd.flatten_statement("create table [a] ([b] int);"), "create table a (b int);")

    def test_replaces_spaces_in_quoted_names(self):
        self.assertEqual(rd.clean_name('"my table"'), "my_table")

    def test_keeps_decimal_numbers(self):
        self.assertIn("1.5", rd.flatten_statement("create table a (b float default 1.5);"))

    def test_removes_line_break_in_string(self):
        self.assertNotIn("\n", rd.flatten_statement("create table a (b varchar(9) default 'x\ny');"))


class PrepareDdl(unittest.TestCase):
    def test_treats_go_as_separator(self):
        self.assertEqual(len(prepare("create table a (b int)\nGO\ncreate table c (d int)\nGO\n")), 2)

    def test_escaped_backslash_does_not_swallow_statements(self):
        sql = "create table a (b varchar(9) default '\\\\');\ncreate table c (d int);\ncreate table e (f int);"
        self.assertEqual(len(prepare(sql)), 3)

    def test_counts_kept_and_skipped_statements(self):
        _, kept, skipped, _ = rd.prepare_ddl("create table a (b int); create view v as select 1; alter table a add c int;")
        self.assertEqual(kept["CREATE TABLE"], 1)
        self.assertEqual(skipped["ALTER TABLE"], 1)
        self.assertEqual(skipped["CREATE VIEW"], 1)

    def test_keeps_fulltext_index(self):
        self.assertEqual(len(prepare("create fulltext index i on a (b);")), 1)

    def test_no_index_count_without_indexes(self):
        self.assertNotIn("CREATE INDEX", rd.prepare_ddl("create table a (b int);")[1])

    def test_removes_if_not_exists(self):
        self.assertEqual(prepare("create table if not exists foo (a int);"), ["create table foo (a int);"])

    def test_normalizes_temporary_tables(self):
        self.assertEqual(prepare("create temporary table foo (a text charset utf8);"),
                         ["create temporary table foo (a text);"])


class InlineIndexes(unittest.TestCase):
    def test_moves_key_to_create_index(self):
        lines = prepare("create table foo (a int, b int, key k_b (b));")
        self.assertEqual(lines, ["create table foo (a int, b int);", "create index k_b on foo (b);"])

    def test_counts_moved_index(self):
        self.assertEqual(rd.prepare_ddl("create table foo (a int, key k (a));")[1]["CREATE INDEX"], 1)

    def test_keeps_fulltext_kind(self):
        self.assertEqual(prepare("create table foo (a text, fulltext key f (a));")[1],
                         "create fulltext index f on foo (a);")

    def test_handles_prefix_length(self):
        self.assertEqual(prepare("create table foo (a text, key k (a(10)));")[1], "create index k on foo (a(10));")

    def test_keeps_column_called_key(self):
        self.assertEqual(prepare("create table foo (a int, key varchar(10));"),
                         ["create table foo (a int, key varchar(10));"])

    def test_keeps_inline_index_after_primary_key(self):
        lines = prepare("create table foo (a int, primary key (a), key k (a));")
        self.assertEqual(lines, ["create table foo (a int);", "create index k on foo (a);"])


class MysqlFixes(unittest.TestCase):
    def test_removes_named_unique_constraint(self):
        self.assertEqual(rd.normalize_mysql("create table a (b int, constraint u unique (b));"), "create table a (b int);")

    def test_removes_unnamed_unique_constraint(self):
        self.assertEqual(rd.normalize_mysql("create table a (b int, unique (b));"), "create table a (b int);")

    def test_removes_unique_key(self):
        self.assertEqual(rd.normalize_mysql("create table a (b int, unique key u (b));"), "create table a (b int);")

    def test_removes_table_level_primary_key(self):
        self.assertEqual(rd.normalize_mysql("create table a (b int, c int, primary key (b, c));"),
                         "create table a (b int, c int);")

    def test_keeps_inline_primary_key(self):
        self.assertEqual(rd.normalize_mysql("create table a (b int primary key);"), "create table a (b int primary key);")

    def test_removes_constraint_name_from_foreign_key(self):
        result = rd.normalize_mysql("create table a (b int, constraint f foreign key (b) references c (d));")
        self.assertEqual(result, "create table a (b int, foreign key (b) references c (d));")

    def test_removes_referential_actions(self):
        result = rd.normalize_mysql("create table a (foreign key (b) references c (d) on update cascade on delete set null);")
        self.assertEqual(result, "create table a (foreign key (b) references c (d));")

    def test_removes_on_update_current_timestamp(self):
        result = rd.normalize_mysql("create table a (t timestamp default current_timestamp on update current_timestamp);")
        self.assertEqual(result, "create table a (t timestamp default current_timestamp);")

    def test_removes_charset_and_collate(self):
        result = rd.normalize_mysql("create table a (b text charset utf8 collate utf8_bin);")
        self.assertEqual(result, "create table a (b text);")

    def test_replaces_json_type(self):
        self.assertEqual(rd.normalize_mysql("create table a (b json);"), "create table a (b clob);")

    def test_keeps_column_called_json(self):
        self.assertEqual(rd.normalize_mysql("create table a (json int);"), "create table a (json int);")

    def test_skip_leaves_fix_out(self):
        self.assertEqual(rd.normalize_mysql("create table a (b json);", skip=("json_type",)), "create table a (b json);")


class KeywordTables(unittest.TestCase):
    SQL = "create table session (a int); create table b (c int, foreign key (c) references session (a));" \
          "create index i on session (a);"

    def test_renames_table_foreign_key_and_index(self):
        lines, _, _, renamed = rd.prepare_ddl(self.SQL)
        self.assertEqual(renamed, ["session"])
        self.assertTrue(all("session_tbl" in line for line in lines))

    def test_leaves_ordinary_names(self):
        self.assertEqual(rd.prepare_ddl("create table orders_x (a int);")[3], [])

    def test_skip_leaves_names(self):
        self.assertEqual(rd.prepare_ddl(self.SQL, ("keyword_tables",))[3], [])


class ReadText(unittest.TestCase):
    def read(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.sql"
            path.write_bytes(data)
            return rd.read_text(path)

    def test_reads_utf8_with_bom(self):
        self.assertEqual(self.read("ą".encode("utf-8-sig")), "ą")

    def test_reads_utf16(self):
        self.assertEqual(self.read("ą".encode("utf-16")), "ą")

    def test_falls_back_to_cp1250(self):
        self.assertEqual(self.read("ą".encode("cp1250")), "ą")


class FindDdl(unittest.TestCase):
    def test_rejects_missing_file(self):
        with self.assertRaises(SystemExit):
            rd.find_ddl("does_not_exist.sql")

    def test_rejects_file_next_to_scripts(self):
        with self.assertRaises(SystemExit):
            rd.find_ddl(str(rd.PROJECT_DIR / "run_dbdeo.py"))


class DiscoverSchemas(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        patcher = mock.patch.object(rd, "DATA_DIR", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def add(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    def test_finds_all_ddl_files(self):
        self.add("two.sql")
        self.add("one.sql")
        self.assertEqual([p.name for p in rd.discover_schemas()], ["one.sql", "two.sql"])

    def test_ignores_nested_and_other_files(self):
        self.add("a/nested.sql")
        self.add("notes.txt")
        self.assertEqual(rd.discover_schemas(), [])

    def test_missing_data_folder_gives_no_schemas(self):
        with mock.patch.object(rd, "DATA_DIR", self.root / "missing"):
            self.assertEqual(rd.discover_schemas(), [])

    def test_accepts_a_ddl_in_the_data_folder(self):
        self.add("one.sql")
        self.assertEqual(rd.find_ddl(str(self.root / "one.sql")), (self.root / "one.sql").resolve())

    def test_results_go_to_a_folder_named_after_the_ddl(self):
        self.assertEqual(rd.results_dir(Path("x/one.sql")), rd.RESULTS_ROOT / "one")


class Reproducibility(unittest.TestCase):
    def test_sanitize_log_removes_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            log = folder / "log.txt"
            log.write_text("2026-11-05 18:01:23 Processing {}{}ddl.sql\n".format(folder, os.sep), encoding="utf-8")
            rd.sanitize_log(log, folder)
            self.assertEqual(log.read_bytes(), b"Processing ddl.sql\n")

    def test_sources_hash_depends_on_content(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "a.py"
            path.write_text("a = 1", encoding="utf-8")
            first = rd.sources_hash(Path(temp))
            path.write_text("a = 2", encoding="utf-8")
            self.assertNotEqual(first, rd.sources_hash(Path(temp)))

    def test_write_lines_uses_unix_line_endings(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "a.sql"
            rd.write_lines(path, ["a", "b"])
            self.assertEqual(path.read_bytes(), b"a\nb\n")

    def test_dbdeo_is_part_of_the_project(self):
        self.assertTrue((rd.REPO_DIR / "DbDeo" / "Main.py").exists())
        self.assertTrue((rd.REPO_DIR / "LICENSE").exists())
        self.assertEqual(rd.sources_hash(rd.REPO_DIR), rd.DBDEO_SOURCES_SHA256)

    def test_requirements_are_pinned_with_hashes(self):
        lines = [line for line in rd.REQUIREMENTS.read_text(encoding="utf-8").splitlines()
                 if line and not line.startswith("#")]
        self.assertTrue(lines)
        self.assertTrue(all("==" in line and "--hash=sha256:" in line for line in lines))

    def test_every_requirement_has_a_wheel(self):
        requirements = rd.REQUIREMENTS.read_text(encoding="utf-8")
        digests = {hashlib.sha256(wheel.read_bytes()).hexdigest() for wheel in rd.WHEELS_DIR.glob("*.whl")}
        pinned = [part.split()[0] for part in requirements.split("--hash=sha256:")[1:]]
        self.assertTrue(pinned)
        # The folder of Python libraries is shared by both tools, so it may hold more than this tool needs.
        self.assertTrue(set(pinned) <= digests)

    def test_nothing_is_downloaded(self):
        source = (rd.PROJECT_DIR / "run_dbdeo.py").read_text(encoding="utf-8")
        self.assertNotIn("urllib", source)
        self.assertIn('"--no-index"', source)

    def test_wrong_python_is_refused(self):
        with mock.patch.object(rd, "REQUIRED_PYTHON", (2, 7)):
            with self.assertRaises(SystemExit):
                rd.ensure_environment()


class PublishResults(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.staging, self.final = root / "staging", root / "results"
        (self.staging / "raw").mkdir(parents=True)
        (self.staging / "report.txt").write_text("new", encoding="utf-8")
        (self.staging / "raw" / "data.txt").write_text("new", encoding="utf-8")

    def make_final(self):
        self.final.mkdir()
        (self.final / "report.txt").write_text("old", encoding="utf-8")
        (self.final / "stale.txt").write_text("old", encoding="utf-8")

    def test_first_run_creates_the_folder(self):
        rd.publish_results(self.staging, self.final)
        self.assertEqual((self.final / "raw" / "data.txt").read_text(encoding="utf-8"), "new")

    def test_overwrites_old_results(self):
        self.make_final()
        rd.publish_results(self.staging, self.final)
        self.assertEqual((self.final / "report.txt").read_text(encoding="utf-8"), "new")

    def test_keeps_other_files_such_as_the_input(self):
        self.make_final()
        rd.publish_results(self.staging, self.final)
        self.assertTrue((self.final / "stale.txt").exists())

    def test_does_not_rename_or_delete_the_results_folder(self):
        self.make_final()
        with mock.patch.object(Path, "rename", side_effect=PermissionError), \
                mock.patch.object(rd.shutil, "rmtree", side_effect=PermissionError):
            rd.publish_results(self.staging, self.final)
        self.assertEqual((self.final / "report.txt").read_text(encoding="utf-8"), "new")

    def test_old_results_stay_when_a_file_is_locked(self):
        self.make_final()
        with mock.patch("builtins.open", side_effect=PermissionError):
            with self.assertRaises(SystemExit):
                rd.publish_results(self.staging, self.final)
        self.assertEqual((self.final / "report.txt").read_text(encoding="utf-8"), "old")
        self.assertTrue((self.staging / "report.txt").exists())


if __name__ == "__main__":
    unittest.main()
