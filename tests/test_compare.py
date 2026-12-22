import json
from decimal import Decimal

import pytest

from sqlstudy.compare import compare, load_expected


def gold(tmp_path, text):
    path = tmp_path / "gold.csv"
    path.write_text(text, encoding="utf-8")
    return path


def result(tmp_path, columns, rows):
    path = tmp_path / "result.jsonl"
    lines = [json.dumps({"columns": columns})] + [json.dumps(r) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


GOLD = "topic_name,COUNT(*)\nEdukacja,3662\nEkologia,1719\nKultura,1038\n"


def test_match_ignores_row_order_column_order_and_names(tmp_path):
    res = result(tmp_path, ["liczba", "temat"], [[1038, "Kultura"], [3662, "Edukacja"], [1719, "Ekologia"]])
    c = compare(res, gold(tmp_path, GOLD))
    assert c.match
    assert c.column_mapping == {"topic_name": "temat", "COUNT(*)": "liczba"}


def test_extra_columns_are_allowed(tmp_path):
    res = result(tmp_path, ["topic_id", "topic_name", "cnt"],
                 [[1, "Edukacja", 3662], [2, "Ekologia", 1719], [3, "Kultura", 1038]])
    assert compare(res, gold(tmp_path, GOLD)).match


def test_extra_column_that_splits_groups_is_a_mismatch(tmp_path):
    res = result(tmp_path, ["school", "topic_name", "cnt"],
                 [[1, "Edukacja", 3000], [2, "Edukacja", 662], [1, "Ekologia", 1719], [1, "Kultura", 1038]])
    c = compare(res, gold(tmp_path, GOLD))
    assert not c.match and "number of rows" in c.reason


def test_wrong_value_reports_missing_and_extra_rows(tmp_path):
    res = result(tmp_path, ["t", "c"], [["Edukacja", 3662], ["Ekologia", 1720], ["Kultura", 1038]])
    c = compare(res, gold(tmp_path, GOLD))
    assert not c.match
    assert c.missing_rows == [["Ekologia", "1719"]]
    assert c.extra_rows == [["Ekologia", "1720"]]


def test_values_paired_differently_are_a_mismatch(tmp_path):
    res = result(tmp_path, ["t", "c"], [["Edukacja", 1719], ["Ekologia", 3662], ["Kultura", 1038]])
    c = compare(res, gold(tmp_path, GOLD))
    assert not c.match and "rows do not" in c.reason


def test_fewer_columns_than_expected(tmp_path):
    res = result(tmp_path, ["c"], [[3662], [1719], [1038]])
    c = compare(res, gold(tmp_path, GOLD))
    assert not c.match and "returned 1 columns" in c.reason


def test_duplicate_rows_are_counted(tmp_path):
    g = gold(tmp_path, "x\n1\n1\n2\n")
    assert compare(result(tmp_path, ["x"], [[1], [2], [1]]), g).match
    assert not compare(result(tmp_path, ["x"], [[1], [2], [2]]), g).match


@pytest.mark.parametrize("gold_value,model_value,expected", [
    ("12.3457", {"type": "decimal", "value": "12.345678"}, True),   # rounded to gold precision
    ("12.3457", 12.3456, False),
    ("1.20", 1.2, True),
    ("3", {"type": "decimal", "value": "3.0000"}, True),            # same value
    ("3", 3.4, False),                                                # integer gold: exact
    ("0.25", "0.25", True),                                           # number as text
    ("0.25", 25, False),                                              # percent vs fraction
])
def test_numeric_precision_follows_expected_column(tmp_path, gold_value, model_value, expected):
    assert compare(result(tmp_path, ["v"], [[model_value]]), gold(tmp_path, f"v\n{gold_value}\n")).match is expected


def test_null_dates_and_booleans(tmp_path):
    g = gold(tmp_path, "d,flag,n\n2024-01-02 10:00:00,1,NULL\n")
    res = result(tmp_path, ["d", "flag", "n"], [[{"type": "datetime", "value": "2024-01-02T10:00:00"}, True, None]])
    assert compare(res, g).match


def test_real_gold_file_with_aliases(tmp_path):
    from pathlib import Path
    path = Path(__file__).resolve().parent.parent / "harness" / "tasks_results" / "1.csv"
    columns, rows = load_expected(path)
    model_rows = [[int(r[1]), r[0]] for r in rows][::-1]
    assert compare(result(tmp_path, ["ongoing_projects", "topic"], model_rows), path).match
    assert isinstance(rows[0][1], Decimal)
