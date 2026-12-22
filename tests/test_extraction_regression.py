import hashlib
import json
from pathlib import Path

import pytest

from sqlstudy.database import Execution
from sqlstudy.providers import Reply
from sqlstudy.runner import TrialRunner, initial_state
from sqlstudy.sqlgate import extract_sql, validate
from sqlstudy.store import Store


RESPONSE = (Path(__file__).parent / "fixtures" / "response_with_prose.md").read_text(encoding="utf-8")
ORIGINAL_SQL = RESPONSE.split("```sql\n", 1)[1].split("```", 1)[0].strip()


def test_reported_response_is_one_select():
    assert extract_sql(RESPONSE).ok
    gate = validate(RESPONSE, "mysql")
    assert gate.ok
    assert gate.sql == ORIGINAL_SQL
    assert "pt.topic_active" not in gate.sql


@pytest.mark.parametrize("prose", [
    "Join `projects` with `project_topic`.",
    "Join ``projects`` with ``project_topic``.",
    "Use `SELECT` with the given tables.",
    "Use `projects` with `SELECT` and `COUNT`.",
])
def test_closing_backticks_and_sql_keywords_in_prose_are_not_queries(prose):
    assert validate(prose + "\n```sql\nSELECT 1;\n```", "mysql").ok


@pytest.mark.parametrize("extra", [
    "Alternatively: `SELECT 2;`", "Alternatively: ``SELECT 2;``",
    "Alternatively: `WITH x AS (SELECT 2) SELECT * FROM x;`",
    "SELECT 2;", "```sql\nSELECT 2;\n```",
])
def test_actual_alternative_queries_are_still_rejected(extra):
    assert not validate("```sql\nSELECT 1;\n```\n" + extra, "mysql").ok


def test_reported_sql_reaches_database_unchanged_and_is_auditable(tmp_path):
    class Model:
        def generate(self, system, messages):
            return Reply(RESPONSE)

    class Database:
        calls = []
        def execute(self, sql, result_path):
            self.calls.append(sql)
            return Execution("ok")

    class Operator:
        def show_reply(self, text):
            pass
        def matches(self, turn):
            return None  # Pause after execution, before semantic evaluation.

    state = initial_state("test", {}, "E1_low", {
        "system_prompt": "system", "prompt": "task", "dialect": "mysql",
    }, {})
    database = Database()
    store = Store(tmp_path)
    TrialRunner(state, store, Model(), database, Operator()).run()
    assert database.calls == [ORIGINAL_SQL]
    assert state["errors"] == {"syntactic": 0, "semantic": 0}
    events = [json.loads(line) for line in (tmp_path / "events.jsonl").read_text().splitlines()]
    validation = next(e for e in events if e["event"] == "sql_validation")
    started = next(e for e in events if e["event"] == "sql_execution_started")
    finished = next(e for e in events if e["event"] == "sql_execution_finished")
    assert validation["sql"] == started["sql"] == ORIGINAL_SQL
    assert validation["sql_sha256"] == started["sql_sha256"] == finished["sql_sha256"] == hashlib.sha256(ORIGINAL_SQL.encode()).hexdigest()
    assert finished["execution_status"] == "ok"
