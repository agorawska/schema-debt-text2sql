"""Conservative SELECT gate. This is not a substitute for DB privileges.

The ORIGINAL SQL is executed; the parser never repairs or transpiles it.
Unparseable/ambiguous answers are rejected, not labelled as engine errors.
"""
from dataclasses import dataclass
import re

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError


@dataclass
class GateResult:
    ok: bool
    sql: str | None
    code: str
    feedback: str | None = None


# These are SQLGlot-normalized function names, not an arbitrary UDF allowlist.
SAFE_FUNCTIONS = frozenset("""
ABS AVG COUNT SUM MIN MAX COALESCE NULLIF IF CASE CAST TRY_CAST AND OR XOR EXISTS
LOWER UPPER LENGTH CHAR_LENGTH CHARACTER_LENGTH TRIM LTRIM RTRIM
SUBSTRING LEFT RIGHT CONCAT CONCAT_WS REPLACE REPEAT REVERSE
ROUND FLOOR CEIL CEILING MOD POWER SQRT SIGN EXP LN LOG LOG10
DATE DATETIME TIMESTAMP CURRENT_DATE CURRENT_TIMESTAMP CURRENT_TIME
EXTRACT YEAR MONTH DAY DAY_OF_MONTH DAY_OF_WEEK DAY_OF_YEAR WEEK
DATE_TRUNC TIMESTAMP_TRUNC TIMESTAMPDIFF TIMESTAMP_DIFF
DATE_ADD DATE_SUB DATE_DIFF DATEDIFF TIME_TO_STR STR_TO_TIME TS_OR_DS_TO_DATE
TO_CHAR TO_DATE TO_TIMESTAMP STRFTIME TIME_TO_UNIX UNIX_TO_TIME
ROW_NUMBER RANK DENSE_RANK LAG LEAD FIRST_VALUE LAST_VALUE NTH_VALUE
NTILE CUME_DIST PERCENT_RANK BOOL_AND BOOL_OR ARRAY_AGG STRING_AGG
GROUP_CONCAT ARRAY_SIZE ARRAY_LENGTH GREATEST LEAST
STDDEV STDDEV_POP STDDEV_SAMP VARIANCE VAR_POP VAR_SAMP
JSON_EXTRACT JSON_EXTRACT_SCALAR JSONB_EXTRACT JSON_ARRAY_LENGTH
JSON_CONTAINS JSON_TABLE NOW JSON_UNQUOTE JSON_QUOTE STR_POSITION
TO_LOWER FIND_IN_SET JULIANDAY UNIX_TIMESTAMP
""".split())

FENCE = re.compile(r"^[ \t]*```([^\n`]*)\n(.*?)^[ \t]*```[ \t]*$", re.M | re.S)
THINK_BEFORE_FENCE = re.compile(r"</think>[ \t]*(?=```)")
# Match complete Markdown code spans. A closing backtick followed by the
# English word "with" is not the beginning of another SQL statement.
INLINE_CODE = re.compile(r"(?<!`)(`{1,2})(?!`)(.+?)(?<!`)\1(?!`)", re.S)
INLINE_QUERY = re.compile(r"^\s*(?:SELECT|WITH)\s+\S", re.I)
SQL_START = re.compile(
    r"(?im)^\s*(?:SELECT|WITH|INSERT|UPDATE|DELETE|CREATE|DROP|ALTER|"
    r"TRUNCATE|MERGE|CALL|COPY|DO|SET|EXPLAIN|GRANT|REVOKE|EXECUTE)\b"
)


def reject(code: str, message: str, sql: str | None = None) -> GateResult:
    return GateResult(False, sql, code, "[SQL validation] " + message)


def extract_sql(answer: str) -> GateResult:
    # A chat template may leak the end of a reasoning trace ("</think>") on the same line
    # as the opening fence. Move the fence to its own line so the line-anchored FENCE rule
    # sees it; nothing else in the answer changes.
    answer = THINK_BEFORE_FENCE.sub("</think>\n", answer)
    fences = list(FENCE.finditer(answer))
    if "```" in FENCE.sub("", answer):
        return reject("unclosed_fence", "Close the SQL markdown block and return exactly one SELECT query.")
    if fences:
        # Never silently pick one of several code blocks/alternatives.
        if len(fences) != 1:
            return reject("multiple_blocks", "Return exactly one SQL block containing one SELECT query.")
        block = fences[0]
        if block.group(1).strip().lower() not in {"", "sql", "mysql"}:
            return reject("wrong_block_type", "Return one query in a markdown block labelled sql.")
        outside = answer[:block.start()] + answer[block.end():]
        extra_inline_query = any(INLINE_QUERY.search(span.group(2))
            for span in INLINE_CODE.finditer(outside))
        if SQL_START.search(INLINE_CODE.sub("", outside)) or extra_inline_query:
            return reject("ambiguous_answer", "Keep SQL only in one sql block; do not include alternative queries.")
        sql = block.group(2).strip()
    else:
        sql = answer.strip()
    if not sql:
        return reject("no_sql", "Return exactly one SELECT query in a sql markdown block.")
    return GateResult(True, sql, "extracted")


def validate(answer: str, dialect: str) -> GateResult:
    extracted = extract_sql(answer)
    if not extracted.ok:
        return extracted
    sql = extracted.sql
    # MySQL executable comments and hints must not hide executable instructions.
    if re.search(r"/\*\s*[!+]", sql):
        return reject("executable_comment", "Executable comments and SQL hints are not allowed.", sql)
    try:
        statements = [s for s in sqlglot.parse(sql, read=dialect)
                      if s is not None and not isinstance(s, exp.Semicolon)]
    except SqlglotError:
        return reject("parser_error", "The local parser could not validate this as one SELECT query. Return a corrected query.", sql)
    if len(statements) != 1:
        return reject("statement_count", "Return exactly one SELECT statement, not multiple statements.", sql)
    tree = statements[0]
    roots = (exp.Select, exp.Union, exp.Intersect, exp.Except)
    while isinstance(tree, exp.Subquery):
        tree = tree.this
    if not isinstance(tree, roots):
        return reject("not_select", "Only SELECT queries are allowed.", sql)
    forbidden = {
        "Insert", "Update", "Delete", "Merge", "Create", "Drop", "Alter",
        "TruncateTable", "Command", "Copy", "Execute", "Transaction",
        "Commit", "Rollback", "Grant", "Revoke", "Set", "Use", "Into",
        "Lock", "LoadData", "Export", "Pragma", "Attach", "Detach",
        "PropertyEQ", "Parameter", "SessionParameter", "UserDefinedFunction",
    }
    for node in tree.walk():
        if type(node).__name__ in forbidden or isinstance(node, (exp.DDL, exp.DML)):
            return reject("side_effect", "Only read-only SELECT is allowed (including all subqueries and CTEs); no INTO, writes, variables or locks.", sql)
        if isinstance(node, exp.CTE):
            body = node.this
            while isinstance(body, exp.Subquery):
                body = body.this
            if not isinstance(body, roots):
                return reject("cte_not_select", "Each CTE must contain a SELECT query.", sql)
        if isinstance(node, exp.Func):
            # A schema-qualified function can be a user-defined function even
            # when its final name resembles a safe built-in.
            if isinstance(node.parent, exp.Dot):
                return reject("qualified_function", "Schema-qualified function calls are not allowed by the execution policy.", sql)
            name = node.name.upper() if isinstance(node, exp.Anonymous) else node.sql_name().upper()
            if name not in SAFE_FUNCTIONS:
                return reject("function_not_allowed", f"Function {name} is not allowed by the execution policy.", sql)
    return GateResult(True, sql, "select")


def canonical_sql(sql: str, dialect: str) -> str | None:
    """SQL without formatting differences (whitespace, keyword case, comments, final semicolon)."""
    try:
        statements = [s for s in sqlglot.parse(sql, read=dialect)
                      if s is not None and not isinstance(s, exp.Semicolon)]
    except SqlglotError:
        return None
    if len(statements) != 1:
        return None
    return statements[0].sql(dialect=dialect, comments=False)


def find_repeated_sql(sql: str | None, previous_turns: list[dict], dialect: str) -> dict | None:
    """Most recent earlier turn with the same SQL: kind 'exact' or 'formatting'."""
    if not sql:
        return None
    canonical = canonical_sql(sql, dialect)
    for turn in reversed(previous_turns):
        earlier = turn.get("sql")
        if not earlier:
            continue
        if earlier.strip() == sql.strip():
            return {"turn": turn["number"], "kind": "exact"}
        if canonical is not None and canonical == canonical_sql(earlier, dialect):
            return {"turn": turn["number"], "kind": "formatting"}
    return None
