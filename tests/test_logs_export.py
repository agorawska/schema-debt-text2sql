import json

import pytest

import logs_export as le
from tests.test_logs_verify import make_trial


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_export_removes_results_and_keeps_the_rest(tmp_path):
    folder = make_trial(tmp_path)
    (folder / "comment.txt").write_text("operator note", encoding="utf-8")
    src_state = load(folder / "state.json")
    assert any(t.get("execution", {}).get("preview") for t in src_state["turns"])
    assert list(folder.glob("result-*.jsonl"))

    out, stats = le.export([folder.parent], tmp_path / "export", out_print=lambda _: None)
    target = out / "logs" / folder.name
    assert sorted(p.name for p in target.iterdir()) == ["comment.txt", "events.jsonl", "state.json", "summary.json"]
    state = load(target / "state.json")
    for src_turn, turn in zip(src_state["turns"], state["turns"]):
        ex = turn.get("execution") or {}
        assert ex.get("preview", []) == []
        assert ex.get("row_count") == (src_turn.get("execution") or {}).get("row_count")
        for key in ("missing_rows", "extra_rows"):
            assert (turn.get("comparison") or {}).get(key, []) == []
        assert turn["sql"] == src_turn["sql"] and turn.get("feedback") == src_turn.get("feedback")
    assert state["messages"] == src_state["messages"]
    assert (target / "events.jsonl").read_bytes() == (folder / "events.jsonl").read_bytes()
    assert stats["result_files_skipped"] == len(list(folder.glob("result-*.jsonl")))
    assert le.scan(out) == []
    assert "Final check: passed" in (out / "EXPORT.md").read_text(encoding="utf-8")
    assert load(folder / "state.json") == src_state  # source untouched


def test_comparison_rows_are_emptied():
    state = {"turns": [{"execution": {"preview": [[1, "x"]], "row_count": 5},
                        "comparison": {"missing_rows": [["a"]], "extra_rows": [["b"]], "missing_count": 3}}]}
    redacted, emptied = le.redact_state(state)
    assert emptied == 3
    assert redacted["turns"][0] == {"execution": {"preview": [], "row_count": 5},
                                    "comparison": {"missing_rows": [], "extra_rows": [], "missing_count": 3}}


def test_scan_catches_rows_left_anywhere(tmp_path):
    (tmp_path / "t").mkdir()
    (tmp_path / "t" / "summary.json").write_text(json.dumps({"x": {"rows": [[1, 2]]}}), encoding="utf-8")
    (tmp_path / "t" / "result-01.jsonl").write_text("{}\n", encoding="utf-8")
    problems = le.scan(tmp_path)
    assert len(problems) == 2 and "result file" in problems[0] + problems[1]


def test_refuses_unsafe_targets(tmp_path):
    folder = make_trial(tmp_path)
    with pytest.raises(le.ExportError, match="inside"):
        le.export([folder.parent], folder.parent / "export", out_print=lambda _: None)
    (tmp_path / "busy").mkdir()
    (tmp_path / "busy" / "x").write_text("x")
    with pytest.raises(le.ExportError, match="not empty"):
        le.export([folder.parent], tmp_path / "busy", out_print=lambda _: None)


def test_cli_archive(tmp_path):
    folder = make_trial(tmp_path)
    assert le.main([str(folder.parent), "--out", str(tmp_path / "exp"), "--archive"]) == 0
    assert (tmp_path / "exp.tar.gz").is_file()
    assert le.main([str(tmp_path / "nope"), "--out", str(tmp_path / "exp2")]) == 1
