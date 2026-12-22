import json

import pytest

import logs_rewind as lr
from sqlstudy import cli
from sqlstudy.demo import DemoAdapter, DemoDatabase
from sqlstudy.feedback_ctx import check_ready, compose, contexts_in, prior_uses
from tests.test_logs_verify import make_trial, problems, verify

REPO = {
    "CTX-A": {"id": "CTX-A", "annotations": {"annotation_1": "Count only active projects.",
                                             "annotation_2": "Only active projects count.",
                                             "annotation_3": "Active projects only."}},
    "CTX-B": {"id": "CTX-B", "annotations": {"annotation_1": "B one.", "annotation_2": "B two.",
                                             "annotation_3": "B three."}},
}


def write_repo(tmp_path):
    path = tmp_path / "repo.json"
    path.write_text(json.dumps({"contexts": list(REPO.values())}), encoding="utf-8")
    return path


def state(rep, feedbacks=()):
    turns = [{"number": i + 1, "feedback": f, "feedback_source": "operator"} for i, f in enumerate(feedbacks)]
    return {"repetition": rep, "turns": turns}


@pytest.mark.parametrize("rep, history, expected", [
    (1, [], [("CTX-A", 1), ("CTX-B", 1)]),
    (2, [], [("CTX-A", 2), ("CTX-B", 2)]),
    (3, [], [("CTX-A", 3), ("CTX-B", 3)]),
    (2, ["Only active projects count."], [("CTX-A", 3), ("CTX-B", 2)]),             # reuse: next variant
    (3, ["Active projects only.", "Count only active projects. B three."], [("CTX-A", 2), ("CTX-B", 1)]),  # wrap-around
])
def test_rotation(rep, history, expected):
    text, chosen = compose(state(rep, history), ["CTX-A", "CTX-B"], REPO)
    assert chosen == expected
    assert text == " ".join(REPO[c]["annotations"][f"annotation_{v}"] for c, v in expected)


def test_engine_messages_do_not_count():
    s = state(1, ["Count only active projects."])
    s["turns"][0]["feedback_source"] = "engine"
    assert prior_uses(s, REPO) == {}
    assert contexts_in("x  count ONLY active\nprojects. y", REPO) == ["CTX-A"]


def test_compose_refuses_bad_input():
    for ids, msg in [([], "at least one"), (["CTX-X"], "Unknown"), (["CTX-A", "CTX-A"], "more than once")]:
        with pytest.raises(ValueError, match=msg):
            compose(state(1), ids, REPO)


def test_compose_refuses_withdrawn_context():
    repo = dict(REPO, **{"CTX-W": {"id": "CTX-W", "annotations": {}, "previous_annotations": {"annotation_1": "x"}}})
    with pytest.raises(ValueError, match="Withdrawn"):
        compose(state(1), ["CTX-A", "CTX-W"], repo)
    assert contexts_in("x", repo) == []


def test_check_ready():
    with pytest.raises(ValueError, match="not waiting"):
        check_ready({"status": "success", "phase": "FINISHED", "turns": [{}]})
    with pytest.raises(ValueError, match="engine message"):
        check_ready({"status": "running", "phase": "FEEDBACK", "turns": [{"pending_feedback": "x"}]})


@pytest.fixture
def demo_backend(monkeypatch):
    monkeypatch.setattr(cli, "LazyAdapter", lambda config: DemoAdapter())
    monkeypatch.setattr(cli, "DatabaseRunner", lambda config: DemoDatabase())
    monkeypatch.setattr("builtins.input", lambda *a: pytest.fail("the operator should not be asked"))


def test_cli_resume_sends_feedback(tmp_path, demo_backend):
    folder = make_trial(tmp_path)
    lr.rewind(folder, 2, apply=True, backup_dir=tmp_path / "excluded", out=lambda _: None)
    repo = write_repo(tmp_path)
    assert cli.main(["--resume", str(folder), "--feedback-ctx", "CTX-B, CTX-A", "--feedback-repo", str(repo),
                     "--env-file", str(tmp_path / "none")]) == 0
    s = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    # t1 is an engine message (not counted for rotation), so both contexts are used for the first time: variant 1 (repetition 1)
    assert s["turns"][1]["feedback"] == "B one. Count only active projects."
    assert s["turns"][1]["feedback_source"] == "operator"
    assert s["messages"][4] == {"role": "user", "content": "B one. Count only active projects."}
    assert s["status"] == "success"
    codes, _ = verify(folder)
    assert not problems(codes)


def test_cli_feedback_ctx_requires_resume_and_feedback_phase(tmp_path, capsys):
    assert cli.main(["--feedback-ctx", "CTX-A", "--env-file", str(tmp_path / "none")]) == 1
    folder = make_trial(tmp_path)  # finished trial
    assert cli.main(["--resume", str(folder), "--feedback-ctx", "CTX-A", "--feedback-repo", str(write_repo(tmp_path)),
                     "--env-file", str(tmp_path / "none")]) == 1
    assert "not waiting" in capsys.readouterr().err


def test_cli_rotation_counts_kept_operator_feedback(tmp_path, demo_backend):
    folder = make_trial(tmp_path)
    lr.rewind(folder, 2, apply=True, backup_dir=tmp_path / "excluded", out=lambda _: None)
    st = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    st["turns"][0].update(feedback="Count only active projects.", feedback_source="operator")
    st["turns"][0].pop("pending_feedback", None)
    st["messages"][2]["content"] = "Count only active projects."
    (folder / "state.json").write_text(json.dumps(st), encoding="utf-8")
    cli.main(["--resume", str(folder), "--feedback-ctx", "CTX-A", "--feedback-repo", str(write_repo(tmp_path)),
              "--env-file", str(tmp_path / "none")])
    s = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    assert s["turns"][1]["feedback"] == "Only active projects count."  # second use of CTX-A: variant 2


