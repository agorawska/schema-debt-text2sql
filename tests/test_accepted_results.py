"""The accepted results by reason, as in the paper."""
import csv
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def test_accepted_results_by_reason():
    with open(REPO / "analysis/results/robustness/accepted_results.csv", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert Counter(r["category"] for r in rows) == {"encoding": 51, "empty_groups": 24, "layout": 7, "null_group": 4, "numeric": 3}
    for r in rows:
        more = int(r["rows"]) - int(r["reference_rows"])
        assert {"encoding": more == 0, "numeric": more == 0, "empty_groups": more > 0, "null_group": more == 1,
                "layout": r["rows"] == "1"}[r["category"]], r["log"]
