"""Offline smoke test only, not an experimental provider/database."""
import sqlite3

from .database import Execution, capture_rows
from .providers import Reply


class DemoAdapter:
    def generate(self, system, messages):
        index = sum(m["role"] == "assistant" for m in messages)
        queries = ["SELECT missing_column FROM projects;",
                   "SELECT COUNT(*) AS active_count FROM projects;",
                   "SELECT COUNT(*) AS active_count FROM projects WHERE active = 1;"]
        return Reply("```sql\n" + queries[min(index, 2)] + "\n```", stop_reason="demo")


class DemoDatabase:
    def execute(self, sql, result_path):
        with sqlite3.connect(":memory:") as conn:
            conn.execute("CREATE TABLE projects (id INTEGER PRIMARY KEY, active INTEGER)")
            conn.executemany("INSERT INTO projects VALUES (?, ?)", [(1, 1), (2, 0), (3, 1)])
            conn.commit()
            conn.execute("PRAGMA query_only = ON")
            try:
                cur = conn.execute(sql)
                return capture_rows([col[0] for col in cur.description], cur, result_path)
            except sqlite3.Error as exc:
                return Execution("db_error", error=str(exc), error_code=str(exc.sqlite_errorcode))
