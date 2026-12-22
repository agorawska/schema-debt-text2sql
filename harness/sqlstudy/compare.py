"""Compare a model's full query result with an expected (gold) result file.

Rules agreed for the study:
- column names and column order are ignored; columns are matched by values;
- the model may return extra columns, as long as every expected column is present;
- row order is ignored, duplicate rows are counted;
- numbers are compared to the precision of the expected column: an integer column
  must match exactly, a column with N decimal places is compared after rounding
  the model's values to N places (1.20 == 1.2).
"""
from collections import Counter
import csv
from dataclasses import asdict, dataclass, field
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re

NUMBER = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")
ISO_DATETIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")
MAX_EXAMPLES = 10
MAX_ASSIGNMENTS = 10000


@dataclass
class Comparison:
    match: bool
    reason: str
    expected_rows: int = 0
    actual_rows: int = 0
    expected_columns: list = field(default_factory=list)
    actual_columns: list = field(default_factory=list)
    column_mapping: dict = field(default_factory=dict)  # expected column -> model column
    missing_rows: list = field(default_factory=list)    # expected, not returned by the model
    extra_rows: list = field(default_factory=list)      # returned by the model, not expected
    missing_count: int = 0                              # full counts (the lists above are samples)
    extra_count: int = 0

    def to_dict(self):
        return asdict(self)


def file_sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalize_text(text):
    if text == "" or text.upper() == "NULL":
        return None
    if NUMBER.match(text.strip()):
        try:
            return Decimal(text.strip())
        except InvalidOperation:
            pass
    if ISO_DATETIME.match(text):
        return text.replace("T", " ", 1)
    return text


def normalize_cell(value):
    """Normalize a cell as stored by database.encode_cell in result-NN.jsonl."""
    if value is None:
        return None
    if isinstance(value, bool):
        return Decimal(int(value))
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, float):
        return Decimal(repr(value))
    if isinstance(value, str):
        return normalize_text(value)
    if isinstance(value, dict) and value.get("type") == "decimal":
        return Decimal(value["value"])
    if isinstance(value, dict) and value.get("type") in {"datetime", "date", "time"}:
        return value["value"].replace("T", " ", 1)
    if isinstance(value, dict) and value.get("type") == "bytes":
        return value["base64"]
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def load_expected(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        raise ValueError(f"Empty expected result file: {path}")
    columns, data = rows[0], rows[1:]
    for number, row in enumerate(data, 2):
        if len(row) != len(columns):
            raise ValueError(f"{path}: row {number} has {len(row)} columns, the header has {len(columns)}.")
    return columns, [tuple(normalize_text(cell) for cell in row) for row in data]


def load_actual(result_file):
    with Path(result_file).open(encoding="utf-8") as f:
        columns = json.loads(f.readline())["columns"]
        rows = [tuple(normalize_cell(cell) for cell in json.loads(line)) for line in f if line.strip()]
    return columns, rows


def decimals(column_values):
    places = [-v.as_tuple().exponent for v in column_values
              if isinstance(v, Decimal) and v.is_finite() and v.as_tuple().exponent < 0]
    return max(places, default=0)


def rounded(value, places):
    if places and isinstance(value, Decimal) and value.is_finite():
        return value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return value


def printable(row):
    return [None if v is None else str(v) for v in row]


def compare(result_file, expected_path):
    expected_columns, expected = load_expected(expected_path)
    actual_columns, actual = load_actual(result_file)
    k, m = len(expected_columns), len(actual_columns)
    base = dict(expected_rows=len(expected), actual_rows=len(actual),
                expected_columns=expected_columns, actual_columns=actual_columns)
    if m < k:
        return Comparison(False, f"The model returned {m} columns; the expected result has {k}.",
                          missing_count=len(expected), extra_count=len(actual), **base)

    places = [decimals(row[g] for row in expected) for g in range(k)]
    expected_rows = Counter(tuple(rounded(v, places[g]) for g, v in enumerate(row)) for row in expected)
    expected_cols = [Counter(row[g] for row in expected_rows.elements()) for g in range(k)]

    def model_column(c, g):
        return Counter(rounded(row[c], places[g]) for row in actual)

    def project(mapping):
        return Counter(tuple(rounded(row[c], places[g]) for g, c in enumerate(mapping)) for row in actual)

    candidates = [[c for c in range(m) if model_column(c, g) == expected_cols[g]] for g in range(k)]
    tried = 0

    def search(g, used, mapping):
        nonlocal tried
        if g == k:
            tried += 1
            return list(mapping) if project(mapping) == expected_rows else None
        for c in candidates[g]:
            if c not in used and tried < MAX_ASSIGNMENTS:
                found = search(g + 1, used | {c}, mapping + [c])
                if found:
                    return found
        return None

    found = search(0, frozenset(), []) if all(candidates) else None
    if found:
        mapping = {expected_columns[g]: actual_columns[c] for g, c in enumerate(found)}
        return Comparison(True, "The result matches the expected result.", column_mapping=mapping, **base)

    # Best-effort mapping for the operator: per expected column, the model column
    # with the largest value overlap (each model column used once).
    best, used = [], set()
    for g in range(k):
        scores = [(sum((model_column(c, g) & expected_cols[g]).values()), -c) for c in range(m) if c not in used]
        c = -max(scores)[1]
        used.add(c)
        best.append(c)
    projected = project(best)
    missing_all, extra_all = expected_rows - projected, projected - expected_rows
    missing = list(missing_all.elements())[:MAX_EXAMPLES]
    extra = list(extra_all.elements())[:MAX_EXAMPLES]
    if len(actual) != len(expected):
        reason = f"Different number of rows: model {len(actual)}, expected {len(expected)}."
    elif not all(candidates):
        names = [expected_columns[g] for g in range(k) if not candidates[g]]
        reason = "No model column has values matching the expected column: " + ", ".join(names) + "."
    else:
        reason = "Columns match individually, but rows do not (values are paired differently)."
    mapping = {expected_columns[g]: actual_columns[c] for g, c in enumerate(best)}
    return Comparison(False, reason, column_mapping=mapping,
                      missing_rows=[printable(r) for r in missing],
                      extra_rows=[printable(r) for r in extra],
                      missing_count=sum(missing_all.values()), extra_count=sum(extra_all.values()), **base)
