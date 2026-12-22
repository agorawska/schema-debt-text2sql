import json
import os
from types import SimpleNamespace

import pytest

import logs_verify as lv
from sqlstudy.compare import file_sha256
from sqlstudy.demo import DemoAdapter, DemoDatabase
from sqlstudy.runner import TrialRunner, initial_state
from sqlstudy.store import Store


class Operator:
    """Demo: turn 1 has a column error, turn 2 returns 3 (mismatch with the expected result), turn 3 returns 2 (match)."""

    def show_reply(self, text):
        pass

    def matches(self, turn):
        return False

    def feedback(self, kind):
        return "Count only active projects."

    def retry(self, reason):
        return False


def make_trial(tmp_path):
    gold = tmp_path / "gold.csv"
    gold.write_text("active_count\n2\n", encoding="utf-8")
    task = {"system_prompt": "SYSTEM", "prompt": "How many active projects?", "dialect": "mysql",
            "expected_results": [{"path": str(gold), "sha256": file_sha256(gold)}]}
    folder = tmp_path / "logs" / "badanie_E1_low_demo_r1_20261201T120000Z_0123abcd"
    state = initial_state("demo", {}, "E1_low", task, {}, repetition=1)
    state["created_at"] = "2026-12-01T12:00:00+00:00"
    store = Store(folder)
    store.save(state)
    store.event("trial_started", trial_id=state["trial_id"], model="demo", task="E1_low", repetition=1,
                seed=state["seed"], sampling=state["sampling"])
    TrialRunner(state, store, DemoAdapter(), DemoDatabase(), Operator()).run()
    assert state["status"] == "success" and len(state["turns"]) == 3
    return folder


def verify(folder):
    args = SimpleNamespace(revalidate=True)
    trial = lv.verify_trial(folder, args, lv.GoldCache(), lv.SummaryStore(), None)
    return {(lv.LEVEL_NAMES[i.level], i.code) for i in trial.issues}, trial


def problems(codes):
    return {c for c in codes if c[0] != "INFO"}


def edit_json(path, change):
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def events(folder):
    return [json.loads(line) for line in (folder / "events.jsonl").read_text(encoding="utf-8").splitlines()]


def write_events(folder, evs, sep="\n"):
    (folder / "events.jsonl").write_text(sep.join(json.dumps(e, ensure_ascii=False) for e in evs) + "\n",
                                         encoding="utf-8")


def test_genuine_trial_is_clean(tmp_path):
    folder = make_trial(tmp_path)
    codes, _ = verify(folder)
    assert problems(codes) == set()


def test_result_file_differs_from_state(tmp_path):
    folder = make_trial(tmp_path)
    path = folder / "result-03.jsonl"
    stat = path.stat()
    path.write_text('{"columns": ["active_count"]}\n[5]\n[6]\n', encoding="utf-8")
    os.utime(path, (stat.st_atime, stat.st_mtime))
    codes, _ = verify(folder)
    assert ("ERROR", "result_file") in codes  # row count and preview
    assert ("ERROR", "recompare") in codes   # the recorded comparison outcome no longer holds


def test_result_file_from_another_execution(tmp_path):
    folder = make_trial(tmp_path)
    os.utime(folder / "result-03.jsonl", (0, 0))
    codes, _ = verify(folder)
    assert ("WARN", "result_mtime") in codes


def test_missing_result_and_orphan(tmp_path):
    folder = make_trial(tmp_path)
    (folder / "result-03.jsonl").rename(folder / "result-07.jsonl")
    codes, _ = verify(folder)
    assert ("ERROR", "result_file") in codes
    assert ("WARN", "orphan_result") in codes


def test_rolled_back_turn_left_in_messages_and_events(tmp_path):
    folder = make_trial(tmp_path)

    def drop_last_turn(s):
        s["turns"].pop()
        s["turns"][-1]["feedback"] = "different feedback"

    edit_json(folder / "state.json", drop_last_turn)
    codes, _ = verify(folder)
    assert ("ERROR", "messages") in codes
    assert ("ERROR", "status_phase") in codes or ("ERROR", "budget") in codes
    assert ("WARN", "events_stale_turn") in codes
    assert ("ERROR", "event_mismatch") in codes  # turn 2 feedback differs from events
    assert ("ERROR", "summary") in codes


def test_error_counter_out_of_sync(tmp_path):
    folder = make_trial(tmp_path)
    edit_json(folder / "state.json", lambda s: s["errors"].update(semantic=2))
    codes, _ = verify(folder)
    assert ("ERROR", "errors") in codes
    assert ("ERROR", "summary") in codes


def test_missing_and_duplicated_events(tmp_path):
    folder = make_trial(tmp_path)
    evs = events(folder)
    evaluation = next(i for i, e in enumerate(evs) if e["event"] == "evaluation" and e["turn"] == 2)
    feedback = next(i for i, e in enumerate(evs) if e["event"] == "feedback" and e["turn"] == 2)
    evs.insert(feedback, dict(evs[evaluation]))
    del evs[next(i for i, e in enumerate(evs) if e["event"] == "result_comparison" and e["turn"] == 3)]
    write_events(folder, evs)
    codes, _ = verify(folder)
    assert ("WARN", "event_duplicate") in codes
    assert ("ERROR", "event_missing") in codes


def test_event_contradicts_state(tmp_path):
    folder = make_trial(tmp_path)
    evs = events(folder)
    for e in evs:
        if e["event"] == "sql_execution_finished" and e["turn"] == 3:
            e["row_count"] = 99
    write_events(folder, evs)
    codes, _ = verify(folder)
    assert ("ERROR", "event_mismatch") in codes


def test_pretty_printed_and_glued_events(tmp_path):
    folder = make_trial(tmp_path)
    evs = events(folder)
    (folder / "events.jsonl").write_text("\n".join(json.dumps(e, indent=2) for e in evs[:3])
                                         + "\n" + json.dumps(evs[3]) + json.dumps(evs[4]) + "\n"
                                         + "\n".join(json.dumps(e) for e in evs[5:]) + "\n", encoding="utf-8")
    codes, trial = verify(folder)
    assert ("WARN", "events_not_jsonl") in codes
    assert ("WARN", "events_glued") in codes
    assert len(trial.events) == len(evs)  # all events are still read
    assert {c for c in problems(codes) if c[0] == "ERROR"} == set()


def test_gold_changed_since_trial(tmp_path):
    folder = make_trial(tmp_path)
    (tmp_path / "gold.csv").write_text("active_count\n3\n", encoding="utf-8")
    codes, _ = verify(folder)
    assert ("WARN", "gold_changed") in codes
    assert ("WARN", "recompare") in codes
    assert not any(level == "ERROR" for level, _ in codes)


def test_summary_edited(tmp_path):
    folder = make_trial(tmp_path)
    edit_json(folder / "summary.json", lambda s: s.update(status="failed_budget"))
    codes, _ = verify(folder)
    assert ("ERROR", "summary") in codes


def test_dir_name_mismatch(tmp_path):
    folder = make_trial(tmp_path)
    renamed = folder.with_name("badanie_E2_low_demo_r1_20261201T120000Z_0123abcd")
    folder.rename(renamed)
    codes, _ = verify(renamed)
    assert ("ERROR", "dir_name") in codes


def test_cross_trial_duplicates(tmp_path):
    folder = make_trial(tmp_path)
    copy = folder.with_name("badanie_E1_low_demo_r1_20261201T120001Z_89abcdef")
    copy.mkdir()
    for f in folder.iterdir():
        (copy / f.name).write_bytes(f.read_bytes())
    trials = [verify(folder)[1], verify(copy)[1]]
    codes = {i.code for i in lv.cross_checks(trials)}
    assert {"duplicate_trial_id", "duplicate_repetition"} <= codes


@pytest.mark.parametrize("name", ["state.json", "summary.json", "events.jsonl"])
def test_missing_file(tmp_path, name):
    folder = make_trial(tmp_path)
    (folder / name).unlink()
    codes, _ = verify(folder)
    assert ("ERROR", "missing_file") in codes
