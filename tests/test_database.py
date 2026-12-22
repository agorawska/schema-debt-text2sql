import decimal
import json
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from sqlstudy.database import DatabaseRunner, ResultLimit, capture_rows


def test_full_result_keeps_duplicates_nulls_and_decimals(tmp_path):
    rows = [(None, decimal.Decimal("1.20")), (None, decimal.Decimal("1.20"))]
    result = capture_rows(["x", "x"], rows, tmp_path / "result.jsonl", preview_rows=1)
    assert result.row_count == 2
    assert len(result.preview) == 1
    lines = (tmp_path / "result.jsonl").read_text().splitlines()
    assert len(lines) == 3
    assert json.loads(lines[1]) == [None, {"type": "decimal", "value": "1.20"}]


def test_incomplete_result_is_never_published(tmp_path):
    path = tmp_path / "result.jsonl"
    with pytest.raises(ResultLimit):
        capture_rows(["x"], [(1,), (2,)], path, max_rows=1)
    assert not path.exists()
    assert not path.with_suffix(".partial").exists()


class Cursor:
    description = [NS(name="count")]
    def __init__(self, rows=()):
        self.rows = rows
        self.calls = []
    def execute(self, *args):
        self.calls.append(args)
    def __iter__(self):
        return iter(self.rows)
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass


def test_mysql_readonly_original_sql_and_no_commit(monkeypatch, tmp_path):
    import pymysql
    cur = Cursor([(2,)])
    cur.description = [("count",)]
    conn = NS(cursor=lambda: cur, close=Mock())
    monkeypatch.setattr(pymysql, "connect", Mock(return_value=conn))
    for key in ["MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]:
        monkeypatch.setenv(key, "test")
    result = DatabaseRunner({"dialect": "mysql"}).execute("SELECT 1", tmp_path / "r.jsonl")
    assert result.status == "ok"
    assert cur.calls[-2:] == [("START TRANSACTION READ ONLY",), ("SELECT 1",)]
    conn.close.assert_called_once()


def test_non_mysql_dialect_is_rejected_as_config_error(tmp_path):
    result = DatabaseRunner({"dialect": "postgres"}).execute("SELECT 1", tmp_path / "r.jsonl")
    assert result.status == "infra_error"


@pytest.mark.parametrize("code, message", [
    (1247, "Reference 'total' not supported (reference to group function)"),
    (1056, "Can't group on 'total'"),
    (1066, "Not unique table/alias: 'p'"),
    (1221, "Incorrect usage of UNION and ORDER BY"),
    (3141, 'Invalid JSON text in argument 2 to function json_contains: "Invalid value." at position 0.'),
    (3024, "Query execution was interrupted, maximum statement execution time exceeded"),
])
def test_query_error_codes_go_to_model(monkeypatch, tmp_path, code, message):
    import pymysql

    class FailingCursor(Cursor):
        def execute(self, *args):
            super().execute(*args)
            if args[0] == "SELECT bad":
                raise pymysql.err.OperationalError(code, message)

    cur = FailingCursor()
    conn = NS(cursor=lambda: cur, close=Mock())
    monkeypatch.setattr(pymysql, "connect", Mock(return_value=conn))
    for key in ["MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]:
        monkeypatch.setenv(key, "test")
    result = DatabaseRunner({"dialect": "mysql"}).execute("SELECT bad", tmp_path / "r.jsonl")
    assert result.status == "db_error"
    assert result.error_code == str(code)
    assert result.error == message


@pytest.mark.parametrize("timeout_ms, expected", [(None, 120), (30000, 120), (100000, 130), (300000, 330), (100500, 131)])
def test_read_timeout_outlasts_statement_timeout(monkeypatch, tmp_path, timeout_ms, expected):
    import pymysql
    cur = Cursor([(2,)])
    cur.description = [("count",)]
    connect = Mock(return_value=NS(cursor=lambda: cur, close=Mock()))
    monkeypatch.setattr(pymysql, "connect", connect)
    for key in ["MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]:
        monkeypatch.setenv(key, "test")
    config = {"dialect": "mysql"} | ({"statement_timeout_ms": timeout_ms} if timeout_ms else {})
    assert DatabaseRunner(config).execute("SELECT 1", tmp_path / "r.jsonl").status == "ok"
    assert connect.call_args.kwargs["read_timeout"] == expected
    assert ("SET SESSION max_execution_time = %s", (timeout_ms or 30000,)) in cur.calls


def test_client_read_timeout_stays_infrastructure(monkeypatch, tmp_path):
    import pymysql

    class DroppedCursor(Cursor):
        def execute(self, *args):
            super().execute(*args)
            if args[0] == "SELECT slow":
                raise pymysql.err.OperationalError(2013, "Lost connection to MySQL server during query")

    monkeypatch.setattr(pymysql, "connect", Mock(return_value=NS(cursor=lambda: DroppedCursor(), close=Mock())))
    for key in ["MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]:
        monkeypatch.setenv(key, "test")
    result = DatabaseRunner({"dialect": "mysql"}).execute("SELECT slow", tmp_path / "r.jsonl")
    assert (result.status, result.error_code) == ("infra_error", "2013")
