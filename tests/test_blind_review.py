"""The published items are the drawn sample, reveal no model, and give the numbers of the paper."""
import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("blind_review/contexts", "blind_review/accepted_results", "analysis/scripts",
                                       "analysis/scripts/feedback", "analysis/scripts/robustness")]

import blind_review  # noqa: E402
import blind_check  # noqa: E402
import draw_sample  # noqa: E402
import list_items  # noqa: E402
from common.names import MODELS  # noqa: E402

ITEMS = (REPO / "blind_review/contexts/items.md").read_text(encoding="utf-8")
ACCEPTED = (REPO / "blind_review/accepted_results/items.md").read_text(encoding="utf-8")


def test_items_are_the_drawn_sample():
    assert len(draw_sample.population()) == 307
    assert draw_sample.items() == ITEMS


def test_items_do_not_reveal_the_model_or_the_choice():
    text = (ITEMS + ACCEPTED).lower()
    assert not [x for x in [*MODELS, *MODELS.values(), "badanie_", "ctx-"] if x.lower() in text]


def test_numbers_of_the_paper():
    rows = dict(blind_review.groups(blind_review.items()))
    found = {g: blind_review.agreement(v) for g, v in rows.items()}
    assert [(a["common"], a["evaluator"]) for a in found.values()] == [(231, 248), (100, 106), (131, 142)]
    assert found["all models"]["same"] == 70
    assert blind_review.agreement(rows["all models"], blind_review.business)["same"] == 81


def test_accepted_results():
    assert list_items.items() == ACCEPTED
    rows = blind_check.judgments()
    assert len(rows) == 89 and all(r["agree"] == "yes" for r in rows)
    assert len(blind_check.queries()) == 12 and all(r["correct"] == "yes" for r in blind_check.queries())
    with open(REPO / "analysis/results/robustness/accepted_results.csv", encoding="utf-8", newline="") as fh:
        category = {r["log"]: r["category"] for r in csv.DictReader(fh)}
    assert all(blind_check.CATEGORY[r["reason"]] == category[r["trial"].name] for r in rows)
