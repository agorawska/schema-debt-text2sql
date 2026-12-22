import pytest
from sqlstudy.sqlgate import validate


@pytest.mark.parametrize("query", [
    "SELECT 1", "SELECT ';' AS separator;", "SELECT 1; -- comment",
    "/* initial */ SELECT 1; /* tail */", 'SELECT "a;b" FROM t',
    "SELECT 1 UNION ALL SELECT 2", "WITH x AS (SELECT 1 AS a) SELECT a FROM x",
    "SELECT * FROM t WHERE EXISTS (SELECT 1 FROM u WHERE u.id=t.id)",
    "SELECT COUNT(DISTINCT id), COALESCE(SUM(x),0) FROM t WHERE a=1 AND b=2",
    "SELECT CASE WHEN a IS NULL THEN 0 ELSE a END FROM t",
    "SELECT x FROM a INNER JOIN b ON a.id=b.id WHERE x=1 OR y=2",
    "SELECT ROW_NUMBER() OVER (ORDER BY id) FROM t",
    "SELECT missing_column FROM missing_table",  # belongs to the engine
    "```sql\nSELECT 1;\n```", "Krótka analiza schematu.\n```sql\nSELECT 1;\n```",
])
def test_accepts_one_select(query):
    assert validate(query, "mysql").ok


@pytest.mark.parametrize("query", [
    "", "Nie potrafię wygenerować SQL.", "SELECT 1; SELECT 2;", "DELETE FROM t",
    "SELECT 1; DROP TABLE t", "WITH x AS (DELETE FROM t RETURNING *) SELECT * FROM x",
    "WITH x AS (INSERT INTO t VALUES (1) RETURNING *) SELECT * FROM x",
    "SELECT * INTO backup FROM t", "SELECT * FROM t FOR UPDATE",
    "SELECT BENCHMARK(1000000, MD5('x'))", "SELECT sys.ps_thread_id(1)", "SELECT UUID()",
    "SELECT mysql.count(*) FROM t",
    "SELECT dangerous_udf(id) FROM t", "SELECT 1 /* ! DROP TABLE t */",
    "```sql\nSELECT 1;\n```\n```sql\nSELECT 2;\n```",
    "```sql\nSELECT 1;\n```\nSELECT 2;", "```sql\nSELECT 1;",
    "```python\nprint('SELECT 1')\n```", "SELECT FROM", "EXPLAIN SELECT 1",
])
def test_rejects_ambiguous_or_unsafe_sql(query):
    assert not validate(query, "mysql").ok


@pytest.mark.parametrize("query", [
    "SELECT 1 INTO OUTFILE '/tmp/a'", "SELECT 1 INTO DUMPFILE '/tmp/a'",
    "SELECT SLEEP(1)", "SELECT LOAD_FILE('/etc/passwd')", "SELECT GET_LOCK('x',1)",
    "SELECT @x := 1", "SELECT 1 /*!50000 INTO OUTFILE '/tmp/a' */",
    "SELECT * FROM t LOCK IN SHARE MODE",
])
def test_mysql_side_effects(query):
    assert not validate(query, "mysql").ok


def test_sql_is_preserved_not_rewritten():
    sql = "SELECT  id /* comment */ FROM things;"
    assert validate("```sql\n" + sql + "\n```", "mysql").sql == sql


from sqlstudy.sqlgate import find_repeated_sql


def turns(*sqls):
    return [{"number": i, "sql": sql} for i, sql in enumerate(sqls, 1)]


def test_repeated_sql_exact_and_formatting_only():
    previous = turns("SELECT a FROM t WHERE x = 1", None, "SELECT b FROM t")
    assert find_repeated_sql("SELECT b FROM t", previous, "mysql") == {"turn": 3, "kind": "exact"}
    assert find_repeated_sql("select a\n  from t  where x=1; -- again", previous, "mysql") == {"turn": 1, "kind": "formatting"}


def test_changed_sql_is_not_repeated():
    previous = turns("SELECT a FROM t WHERE x = 1")
    assert find_repeated_sql("SELECT a FROM t WHERE x = 2", previous, "mysql") is None
    assert find_repeated_sql("SELECT A FROM t WHERE x = 1", previous, "mysql") is None  # identifier case kept
    assert find_repeated_sql(None, previous, "mysql") is None


def test_unparseable_sql_is_compared_exactly():
    previous = turns("SELECT FROM")
    assert find_repeated_sql("SELECT FROM", previous, "mysql") == {"turn": 1, "kind": "exact"}
    assert find_repeated_sql("SELECT  FROM", previous, "mysql") is None


def test_fence_after_leaked_think_tag():
    # Bielik's chat template leaked "</think>" on the same line as the opening fence.
    answer = "reasoning...</think>```sql\nSELECT 1;\n```"
    result = validate(answer, "mysql")
    assert result.ok and result.sql == "SELECT 1;"
    # Several blocks are still rejected after the fix.
    two = "x</think>```sql\nSELECT 1;\n```\n```sql\nSELECT 2;\n```"
    assert validate(two, "mysql").code == "multiple_blocks"
    # A genuinely unclosed fence is still unclosed.
    assert validate("x</think>```sql\nSELECT 1;", "mysql").code == "unclosed_fence"
