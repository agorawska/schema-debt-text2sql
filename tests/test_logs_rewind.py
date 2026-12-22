import json

import pytest

import logs_rewind as lr
from sqlstudy.demo import DemoAdapter, DemoDatabase
from sqlstudy.runner import TrialRunner
from sqlstudy.store import Store
from tests.test_logs_verify import make_trial, problems, verify


class Operator:
    def __init__(self, verdict=False, feedback="Count only active projects."):
        self.verdict, self.text, self.asked = verdict, feedback, []

    def show_reply(self, text):
        pass

    def matches(self, turn):
        self.asked.append(("matches", turn["number"]))
        return self.verdict

    def feedback(self, kind):
        self.asked.append(("feedback", kind))
        return self.text

    def retry(self, reason):
        return False


def lr_known_events():
    from logs_verify import TRIAL_EVENTS, TURN_EVENTS
    return TRIAL_EVENTS | set(TURN_EVENTS)


def load(folder):
    return json.loads((folder / "state.json").read_text(encoding="utf-8"))


def events(folder):
    return [json.loads(line) for line in (folder / "events.jsonl").read_text(encoding="utf-8").splitlines()]


def resume(folder, operator):
    store = Store(folder)
    return TrialRunner(store.load(), store, DemoAdapter(), DemoDatabase(), operator).run()


def test_preview_changes_nothing(tmp_path):
    folder = make_trial(tmp_path)
    snapshot = lambda: {p.name: p.read_bytes() for p in folder.iterdir() if p.name != "run.lock"}
    before = snapshot()
    lines = []
    assert lr.rewind(folder, 2, backup_dir=tmp_path / "excluded", out=lines.append) is None
    assert snapshot() == before
    assert not (tmp_path / "excluded").exists()
    assert "Preview mode" in lines[-1]


def test_rewind_to_feedback_then_resume(tmp_path):
    folder = make_trial(tmp_path)
    original_codes, _ = verify(folder)
    backup = lr.rewind(folder, 2, apply=True, backup_dir=tmp_path / "excluded", out=lambda _: None)

    s = load(folder)
    assert (s["status"], s["phase"], len(s["turns"])) == ("running", "FEEDBACK", 2)
    assert s["errors"] == {"syntactic": 1, "semantic": 1}
    assert "feedback" not in s["turns"][1] and s["turns"][1]["counted"] is True
    assert len(s["messages"]) == 4  # prompt, response 1, feedback 1, response 2
    assert "rewinds" not in s  # the rewind leaves no trace in the trial
    assert not (folder / "result-03.jsonl").exists() and (backup / "result-03.jsonl").exists()
    ev = events(folder)
    assert not [e for e in ev if e.get("turn") == 3]
    assert not [e for e in ev if e.get("turn") == 2 and e["event"] == "feedback"]
    assert not [e for e in ev if e["event"] not in lr_known_events()]
    assert load(backup)["status"] == "success"
    codes, _ = verify(folder)
    assert not problems(codes)

    op = Operator(feedback="Only active projects should be counted.")
    final = resume(folder, op)
    assert op.asked[0] == ("feedback", "semantic")
    assert final["status"] == "success" and len(final["turns"]) == 3
    assert final["turns"][1]["feedback"] == "Only active projects should be counted."
    codes, _ = verify(folder)
    assert codes == original_codes  # after resuming the verifier sees the same as for an ordinary trial


def test_rewind_to_review_then_resume_with_new_verdict(tmp_path):
    folder = make_trial(tmp_path)
    lr.rewind(folder, 2, mode="review", apply=True,
              backup_dir=tmp_path / "excluded", out=lambda _: None)

    s = load(folder)
    last = s["turns"][-1]
    assert (s["phase"], len(s["turns"])) == ("REVIEW", 2)
    assert last["result_matches"] is None and last["counted"] is False and "comparison" in last
    assert s["errors"] == {"syntactic": 1, "semantic": 0}
    assert len(s["messages"]) == 4
    assert not [e for e in events(folder) if e.get("turn") == 2 and e["event"] in {"evaluation", "feedback"}]
    codes, _ = verify(folder)
    assert not problems(codes)

    op = Operator(verdict=True)
    final = resume(folder, op)
    assert op.asked == [("matches", 2)]
    assert final["status"] == "success" and len(final["turns"]) == 2
    assert final["turns"][1]["result_evaluation_source"] == "operator_after_mismatch"
    codes, _ = verify(folder)
    assert not problems(codes)


@pytest.mark.parametrize("turn, mode, message", [
    (1, "feedback", "automatic message"),        # engine error
    (3, "feedback", "has no evaluated error"),    # success
    (1, "review", "has no successful SQL execution"),
    (3, "review", "matched the gold file"),
    (4, "feedback", "does not exist"),
])
def test_refuses_meaningless_rewinds(tmp_path, turn, mode, message):
    folder = make_trial(tmp_path)
    with pytest.raises(lr.RewindError, match=message):
        lr.rewind(folder, turn, mode=mode, apply=True, backup_dir=tmp_path / "excluded")
    assert load(folder)["status"] == "success"


def test_keeps_existing_backup(tmp_path):
    folder = make_trial(tmp_path)
    (tmp_path / "excluded" / folder.name).mkdir(parents=True)
    backup = lr.rewind(folder, 2, apply=True, backup_dir=tmp_path / "excluded", out=lambda _: None)
    assert backup.name == folder.name + "__kopia2"


def test_refuses_when_budget_exhausted(tmp_path):
    folder = make_trial(tmp_path)
    s = load(folder)
    s["max_corrections"] = 0  # turn 1 (engine error) would exhaust the syntactic budget
    s["turns"][1]["error_type"] = "syntactic"
    state = dict(s)
    with pytest.raises(lr.RewindError, match="exhausted the syntactic error budget"):
        lr.plan_rewind(state, 2, "feedback")


def test_pretty_printed_events_are_read(tmp_path):
    folder = make_trial(tmp_path)
    path = folder / "events.jsonl"
    path.write_text("\n".join(json.dumps(e, indent=2) for e in events(folder)) + "\n", encoding="utf-8")
    lr.rewind(folder, 2, apply=True, backup_dir=tmp_path / "excluded", out=lambda _: None)
    assert [e["event"] for e in events(folder)][0] == "trial_started"  # written back as JSONL


def test_rewind_to_validate_then_resume(tmp_path):
    folder = make_trial(tmp_path)
    original_codes, _ = verify(folder)
    backup = lr.rewind(folder, 2, mode="validate", apply=True,
                       backup_dir=tmp_path / "excluded", out=lambda _: None)

    s = load(folder)
    last = s["turns"][-1]
    assert (s["status"], s["phase"], len(s["turns"])) == ("running", "VALIDATE", 2)
    assert set(last) <= set(lr.RESPONSE_FIELDS) | {"sql", "executed", "compiled", "result_matches",
                                                     "error_type", "counted"}
    assert last["response"] == load(backup)["turns"][1]["response"] and last["counted"] is False
    assert s["errors"] == {"syntactic": 1, "semantic": 0}
    assert len(s["messages"]) == 4  # prompt, response 1, feedback 1, response 2
    assert not (folder / "result-02.jsonl").exists() and (backup / "result-02.jsonl").exists()
    assert [e["event"] for e in events(folder) if e.get("turn") == 2] == ["response"]

    op = Operator(feedback="Only active projects should be counted.")
    final = resume(folder, op)
    assert final["status"] == "success" and len(final["turns"]) == 3
    assert final["turns"][1]["validation"]["ok"] is True
    codes, _ = verify(folder)
    assert codes == original_codes
