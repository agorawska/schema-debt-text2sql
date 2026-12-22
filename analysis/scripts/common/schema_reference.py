"""Invalid table and column references named by the database engine."""
import re

from common.names import HARNESS

DDL_COLUMNS = {c.lower() for c in re.findall(r"(?m)^\s+`([^`]+)` ",
                                            (HARNESS / "simplified_ddl.sql").read_text(encoding="utf-8"))}
KINDS = ["existing column, wrong table or alias", "non-existent column", "non-existent table"]


def invalid_reference(turn):
    """(name, kind) of the reference named by an unknown-column or unknown-table error, or (None, None)."""
    ex = turn.get("execution") or {}
    code, msg = str(ex.get("error_code")), str(ex.get("error"))
    if code == "1054":
        name = re.search(r"Unknown column '([^']*)'", msg)[1]
        return name, KINDS[0] if name.split(".")[-1].lower() in DDL_COLUMNS else KINDS[1]
    if code == "1146":
        return re.search(r"Table '([^']*)'", msg)[1], KINDS[2]
    return None, None
