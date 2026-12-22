import json

import logs_add_comparison as ac
from sqlstudy.store import Store
from tests.test_logs_verify import make_trial, problems, verify


def strip_comparisons(folder, tmp_path):
    """Make the trial look like one judged by the operator before automatic comparison existed."""
    p = folder / "state.json"
    state = json.loads(p.read_text(encoding="utf-8"))
    state.pop("expected_results", None)
    for t in state["turns"]:
        t.pop("comparison", None)
        t.pop("comparisons", None)
        if t.get("result_matches") is not None:
            t["result_evaluation_source"] = "operator"
    p.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    Store(folder).summary(state)  # summary as it was then: no automatic comparison
    tasks = tmp_path / "tasks.json"
    tasks.write_text(json.dumps({"E1_low": {"expected_result_files": ["gold.csv"]}}), encoding="utf-8")
    return state, tasks


def test_adds_comparison_with_date_and_keeps_the_verdict(tmp_path):
    folder = make_trial(tmp_path)
    before, tasks = strip_comparisons(folder, tmp_path)
    mtime = (folder / "state.json").stat().st_mtime
    assert ac.main([str(folder.parent), "--tasks-file", str(tasks), "--apply"]) == 0
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    judged = [t for t in state["turns"] if t.get("result_matches") is not None]
    assert judged and all(t["comparison"]["compared_at"] and t["comparisons"] for t in judged)
    assert all(t["result_evaluation_source"] == "operator" for t in judged)
    assert [t["result_matches"] for t in state["turns"]] == [t["result_matches"] for t in before["turns"]]
    assert state["expected_results"][0]["path"].endswith("gold.csv")
    assert (folder / "state.json").stat().st_mtime == mtime
    codes, _ = verify(folder)
    assert not problems(codes)
    assert ac.plan([folder.parent], tasks, "x") == ([], [])  # nothing left to add


def test_skips_a_trial_where_the_comparison_contradicts_the_operator(tmp_path):
    folder = make_trial(tmp_path)
    state, tasks = strip_comparisons(folder, tmp_path)
    last = [t for t in state["turns"] if t.get("result_matches")][-1]
    last["result_matches"] = False  # operator rejected a result that matches the expected one
    (folder / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    todo, skipped = ac.plan([folder.parent], tasks, "x")
    assert todo == [] and "disagrees" in skipped[0][1]
