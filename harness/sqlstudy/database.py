"""Read-only execution with streamed, local full results and separate infra errors."""
from dataclasses import dataclass, field
from pathlib import Path
import base64
import datetime as dt
import decimal
import json
import os
import time


@dataclass
class Execution:
    status: str  # ok / db_error / infra_error / resource_limit
    columns: list[str] = field(default_factory=list)
    row_count: int = 0
    preview: list = field(default_factory=list)
    result_file: str | None = None
    error: str | None = None
    error_code: str | None = None
    duration_seconds: float = 0


def encode_cell(value):
    if isinstance(value, decimal.Decimal):
        return {"type": "decimal", "value": str(value)}
    if isinstance(value, (dt.datetime, dt.date, dt.time)):
        return {"type": type(value).__name__, "value": value.isoformat()}
    if isinstance(value, (bytes, bytearray, memoryview)):
        return {"type": "bytes", "base64": base64.b64encode(bytes(value)).decode()}
    if isinstance(value, (list, tuple)):
        return [encode_cell(x) for x in value]
    if isinstance(value, dict):
        return {str(k): encode_cell(v) for k, v in value.items()}
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return {"type": type(value).__name__, "value": str(value)}


class ResultLimit(Exception):
    pass


def capture_rows(columns, rows, path, max_rows=1000000, max_bytes=100000000,
                 preview_rows=20, wall_seconds=120):
    path = Path(path)
    temp = path.with_suffix(".partial")
    count, size, preview = 0, 0, []
    start = time.monotonic()
    try:
        with temp.open("w", encoding="utf-8") as f:
            header = json.dumps({"columns": columns}, ensure_ascii=False) + "\n"
            f.write(header)
            size += len(header.encode("utf-8"))
            for row in rows:
                count += 1
                values = [encode_cell(v) for v in row]
                line = json.dumps(values, ensure_ascii=False) + "\n"
                size += len(line.encode("utf-8"))
                if count > max_rows or size > max_bytes or time.monotonic() - start > wall_seconds:
                    raise ResultLimit("Result fetch limit exceeded; the result is incomplete and cannot be evaluated.")
                f.write(line)
                if len(preview) < preview_rows:
                    preview.append(values)
        temp.replace(path)
    except BaseException:
        temp.unlink(missing_ok=True)
        raise
    return Execution("ok", columns, count, preview, str(path.resolve()))


MYSQL_QUERY_ERRORS = {1052, 1054, 1055, 1056, 1060, 1064, 1066, 1109, 1111, 1146,
                      1166, 1221, 1222, 1235, 1241, 1242, 1247, 1248, 1250, 1264,
                      1271, 1292, 1305, 1365, 1582, 1583, 1792, 3141,
                      3024}  # 3024: the query exceeded max_execution_time; an outcome of the model's query, not an outage
DEFAULT_STATEMENT_TIMEOUT_MS = 30000
READ_TIMEOUT_MARGIN_SECONDS = 30  # the server must return 3024 before the client drops the connection (2013)


def read_timeout_seconds(statement_timeout_ms):
    return max(120, -(-int(statement_timeout_ms) // 1000) + READ_TIMEOUT_MARGIN_SECONDS)


class DatabaseRunner:
    def __init__(self, config):
        self.config = config

    def execute(self, sql, result_path):
        start = time.monotonic()
        try:
            if self.config.get("dialect") != "mysql":
                raise ValueError("Only the mysql dialect is supported.")
            result = self._mysql(sql, result_path)
        except ResultLimit as exc:
            result = Execution("resource_limit", error=str(exc))
        except (OSError, ValueError, KeyError) as exc:
            # Do not put a connection string/password into a model message.
            result = Execution("infra_error", error=f"Local configuration or file error: {type(exc).__name__}")
        result.duration_seconds = round(time.monotonic() - start, 3)
        return result

    def _capture(self, columns, rows, path):
        return capture_rows(columns, rows, path,
                            max_rows=self.config.get("max_result_rows", 1000000),
                            max_bytes=self.config.get("max_result_bytes", 100000000),
                            preview_rows=self.config.get("preview_rows", 20),
                            wall_seconds=self.config.get("fetch_wall_seconds", 120))

    def _mysql(self, sql, path):
        import pymysql
        conn = None
        query_started = False
        statement_timeout_ms = int(self.config.get("statement_timeout_ms", DEFAULT_STATEMENT_TIMEOUT_MS))
        try:
            # Separate variables avoid encoding passwords into a logged URL.
            conn = pymysql.connect(
                host=os.getenv("MYSQL_HOST", "localhost"), port=int(os.getenv("MYSQL_PORT", "3306")),
                user=os.environ["MYSQL_USER"], password=os.environ["MYSQL_PASSWORD"],
                database=os.environ["MYSQL_DATABASE"], charset="utf8mb4", autocommit=False,
                connect_timeout=10, read_timeout=read_timeout_seconds(statement_timeout_ms), write_timeout=10,
                cursorclass=pymysql.cursors.SSCursor,
            )
            # On an aborted fetch, close the connection without SSCursor.close(),
            # which would otherwise drain the remainder of a huge result.
            cur = conn.cursor()
            cur.execute("SET SESSION max_execution_time = %s", (statement_timeout_ms,))
            cur.execute("START TRANSACTION READ ONLY")
            query_started = True
            cur.execute(sql)
            columns = [col[0] for col in cur.description]
            return self._capture(columns, cur, path)
        except pymysql.Error as exc:
            code = exc.args[0] if exc.args else None
            if query_started and code in MYSQL_QUERY_ERRORS:
                # Use the server message verbatim, keep the numeric code separately.
                return Execution("db_error", error=str(exc.args[1]), error_code=str(code))
            return Execution("infra_error", error=f"MySQL: {type(exc).__name__}; code={code}. Check the connection, permissions and limits.", error_code=str(code))
        finally:
            if conn is not None:
                conn.close()
