from copy import deepcopy
from dataclasses import dataclass
import json

import pytest

from sqlstudy.database import Execution
from sqlstudy.demo import DemoAdapter, DemoDatabase
from sqlstudy.providers import Reply
from sqlstudy.runner import TrialRunner, initial_state
from sqlstudy.store import Store


class FakeModel:
    def __init__(self, answers=None, error=None):
        self.answers = iter(answers or ["SELECT 1"] * 10)
        self.calls = []
        self.error = error

    def generate(self, system, messages):
        self.calls.append(deepcopy(messages))
        if self.error:
            raise self.error
        return Reply(next(self.answers))


class FakeDB:
    def __init__(self, statuses=None):
        self.statuses = iter(statuses or ["ok"] * 10)
        self.queries = []

    def execute(self, sql, path):
        self.queries.append(sql)
        status = next(self.statuses)
        return Execution(status, columns=["secret"], preview=[["LOCAL_ONLY_SENTINEL"]],
                         error="RAW DATABASE ERROR\nLINE 1" if status != "ok" else None)


class Operator:
    def __init__(self, matches=(), feedback=(), compiled=(), retry=False):
        self.answers, self.feedbacks, self.compilation = iter(matches), iter(feedback), iter(compiled)
        self.retry_value = retry
        self.reviews = 0

    def show_reply(self, text):
        pass

    def matches(self, turn):
        self.reviews += 1
        return next(self.answers)

    def feedback(self, kind):
        return next(self.feedbacks)

    def compiled(self, turn):
        return next(self.compilation)

    def retry(self, reason):
        return self.retry_value


def setup(tmp_path, manual=False, budget=3):
    s = initial_state("test", {}, "T1", {"system_prompt": "SYSTEM", "prompt": "INITIAL TASK",
                      "dialect": "mysql"}, {}, manual_db=manual, max_corrections=budget)
    return s, Store(tmp_path)


def test_engine_error_is_verbatim_and_result_stays_local(tmp_path):
    s, store = setup(tmp_path)
    model, db = FakeModel(), FakeDB(["db_error", "ok"])
    TrialRunner(s, store, model, db, Operator(matches=[True])).run()
    assert s["status"] == "success"
    assert s["errors"] == {"syntactic": 1, "semantic": 0}
    assert model.calls[0] == [{"role": "user", "content": "INITIAL TASK"}]
    assert model.calls[1][-1]["content"] == "RAW DATABASE ERROR\nLINE 1"
    assert "LOCAL_ONLY_SENTINEL" not in json.dumps(model.calls)
    assert s["turns"][0]["compiled"] is False
    assert s["turns"][1]["compiled"] is True


def test_fourth_syntax_error_stops_without_another_feedback(tmp_path):
    s, store = setup(tmp_path)
    model = FakeModel(["DELETE FROM projects"] * 10)
    db = FakeDB()
    TrialRunner(s, store, model, db, Operator()).run()
    assert s["status"] == "failed_budget"
    assert len(model.calls) == 4
    assert s["errors"]["syntactic"] == 4
    assert db.queries == []
    assert s["messages"][-1]["role"] == "assistant"
    assert all(t["compiled"] is None for t in s["turns"])


def test_fourth_semantic_error_stops_before_feedback_prompt(tmp_path):
    s, store = setup(tmp_path)
    model = FakeModel()
    op = Operator(matches=[False]*4, feedback=["manual correction"]*3)
    TrialRunner(s, store, model, FakeDB(), op).run()
    assert s["status"] == "failed_budget"
    assert len(model.calls) == 4
    assert s["errors"]["semantic"] == 4
    assert all(t["compiled"] for t in s["turns"])


@pytest.mark.parametrize("final_matches", [True, False])
def test_separate_budgets_allow_seven_turns(tmp_path, final_matches):
    s, store = setup(tmp_path)
    db = FakeDB(["db_error", "ok", "db_error", "ok", "db_error", "ok", "ok"])
    op = Operator(matches=[False,False,False,final_matches], feedback=["fix"]*3)
    model = FakeModel()
    TrialRunner(s, store, model, db, op).run()
    assert len(model.calls) == 7
    assert s["status"] == ("success" if final_matches else "failed_budget")
    assert s["errors"] == {"syntactic": 3, "semantic": 3 if final_matches else 4}


def test_feedback_pause_and_resume_does_not_recount(tmp_path):
    s, store = setup(tmp_path)
    first_model = FakeModel()
    TrialRunner(s, store, first_model, FakeDB(), Operator(matches=[False], feedback=[None])).run()
    assert s["phase"] == "FEEDBACK"
    assert s["errors"]["semantic"] == 1
    s2 = store.load()
    model = FakeModel()
    TrialRunner(s2, store, model, FakeDB(), Operator(matches=[True], feedback=["Fix filter"])).run()
    assert s2["errors"]["semantic"] == 1
    assert s2["status"] == "success"
    assert len(model.calls) == 1
    assert model.calls[0][-1]["content"] == "Fix filter"


def test_review_pause_does_not_repeat_sql_or_api(tmp_path):
    s, store = setup(tmp_path)
    TrialRunner(s, store, FakeModel(), FakeDB(), Operator(matches=[None])).run()
    model, db = FakeModel(), FakeDB()
    s2 = store.load()
    TrialRunner(s2, store, model, db, Operator(matches=[True])).run()
    assert s2["status"] == "success"
    assert model.calls == db.queries == []


@pytest.mark.parametrize("status", ["infra_error", "resource_limit"])
def test_db_infrastructure_errors_do_not_spend_budget(tmp_path, status):
    s, store = setup(tmp_path)
    model = FakeModel()
    TrialRunner(s, store, model, FakeDB([status]), Operator()).run()
    assert s["errors"] == {"syntactic": 0, "semantic": 0}
    assert s["phase"] == "DB_PAUSED"
    assert s["turns"][0]["compiled"] is None
    s = store.load()
    TrialRunner(s, store, model, FakeDB(), Operator(matches=[True], retry=True)).run()
    assert len(model.calls) == 1
    assert s["status"] == "success"


def test_api_errors_do_not_spend_budget(tmp_path):
    s, store = setup(tmp_path)
    TrialRunner(s, store, FakeModel(error=RuntimeError("secret api key")), FakeDB(), Operator()).run()
    assert s["errors"] == {"syntactic": 0, "semantic": 0}
    assert s["phase"] == "API_PAUSED"
    assert not s["turns"]
    assert "secret api key" not in store.path.read_text()


def test_manual_compilation_and_manual_result(tmp_path):
    s, store = setup(tmp_path, manual=True)
    db, model = FakeDB(), FakeModel()
    TrialRunner(s, store, model, db, Operator(compiled=[False, True], matches=[True], feedback=["engine error"])).run()
    assert db.queries == []
    assert s["errors"]["syntactic"] == 1
    assert model.calls[1][-1]["content"] == "engine error"


def test_offline_integration_with_real_sqlite_engine(tmp_path):
    s, store = setup(tmp_path)
    TrialRunner(s, store, DemoAdapter(), DemoDatabase(),
                Operator(matches=[False, True], feedback=["Count only active projects."])).run()
    assert s["status"] == "success"
    assert s["errors"] == {"syntactic": 1, "semantic": 1}
    assert s["turns"][-1]["execution"]["preview"] == [[2]]
    assert (tmp_path / "result-03.jsonl").exists()


MISTRAL = {"provider": "mistral", "model_id": "mistral", "api_key_env": "K", "generation": {"max_tokens": 10}}
TASK = {"system_prompt": "SYSTEM", "prompt": "TASK", "dialect": "mysql"}


def test_seed_is_random_per_trial_and_fixed_on_resume(tmp_path):
    from unittest.mock import Mock
    from types import SimpleNamespace as NS
    from sqlstudy.providers import Mistral
    seeds = {initial_state("m", MISTRAL, "T1", TASK, {})["seed"] for _ in range(5)}
    assert len(seeds) > 1
    state = initial_state("m", MISTRAL, "T1", TASK, {})
    store = Store(tmp_path)
    store.save(state)
    loaded = store.load()
    assert loaded["seed"] == state["seed"]
    complete = Mock(return_value=NS(id="x", usage={}, choices=[
        NS(message=NS(content="SELECT 1"), finish_reason="stop")]))
    Mistral(loaded["model_config"], NS(chat=NS(complete=complete))).generate("SYSTEM", loaded["messages"])
    assert complete.call_args.kwargs["random_seed"] == state["seed"]
    assert complete.call_args.kwargs["temperature"] == 0.05


def test_explicit_seed_and_sampling_and_summary(tmp_path):
    claude = {"provider": "anthropic", "model_id": "claude", "api_key_env": "K"}
    state = initial_state("c", claude, "T1", TASK, {}, sampling={"temperature": 0.2, "top_p": 0.5}, seed=11)
    assert state["seed"] == 11 and state["sampling"] == {"temperature": 0.2, "top_p": 0.5}
    store = Store(tmp_path)
    store.summary(state)
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["seed"] == 11
    assert summary["generation_warnings"] and "seed" in summary["generation_warnings"][0]


class ResultDB:
    """Writes a real result file, like DatabaseRunner does."""
    def __init__(self, results):
        self.results = iter(results)
        self.queries = []

    def execute(self, sql, path):
        from sqlstudy.database import capture_rows
        self.queries.append(sql)
        columns, rows = next(self.results)
        return capture_rows(columns, rows, path)


def gold_state(tmp_path):
    from sqlstudy.compare import file_sha256
    gold = tmp_path / "gold.csv"
    gold.write_text("topic_name,COUNT(*)\nEdukacja,3662\nEkologia,1719\n", encoding="utf-8")
    s = initial_state("test", {}, "E1_low", {"system_prompt": "S", "prompt": "TASK", "dialect": "mysql",
                      "expected_results": [{"path": str(gold), "sha256": file_sha256(gold)}]}, {})
    return s, gold, Store(tmp_path / "trial")


GOOD = (["temat", "liczba"], [("Ekologia", 1719), ("Edukacja", 3662)])
BAD = (["temat", "liczba"], [("Ekologia", 1700), ("Edukacja", 3662)])


def test_matching_result_succeeds_without_operator(tmp_path):
    s, _, store = gold_state(tmp_path)
    op = Operator()
    TrialRunner(s, store, FakeModel(), ResultDB([GOOD]), op).run()
    assert s["status"] == "success" and op.reviews == 0
    turn = s["turns"][0]
    assert turn["result_matches"] is True and turn["result_evaluation_source"] == "expected_result"
    assert turn["comparison"]["column_mapping"] == {"topic_name": "temat", "COUNT(*)": "liczba"}
    events = [json.loads(l)["event"] for l in (store.folder / "events.jsonl").read_text().splitlines()]
    assert "result_comparison" in events
    summary = json.loads((store.folder / "summary.json").read_text())
    assert summary["final_auto_match"] is True and summary["final_result_evaluation_source"] == "expected_result"


def test_mismatch_asks_operator_who_decides(tmp_path):
    s, _, store = gold_state(tmp_path)
    op = Operator(matches=[False, True], feedback=["Policz wszystkie projekty."])
    TrialRunner(s, store, FakeModel(), ResultDB([BAD, BAD]), op).run()
    first, second = s["turns"]
    assert op.reviews == 2
    assert first["comparison"]["match"] is False and first["comparison"]["missing_rows"] == [["Ekologia", "1719"]]
    assert first["result_evaluation_source"] == "operator_after_mismatch" and first["error_type"] == "semantic"
    assert second["result_matches"] is True  # operator accepted despite the mismatch
    assert s["status"] == "success" and s["errors"]["semantic"] == 1


def test_comparison_is_not_recomputed_on_resume(tmp_path, monkeypatch):
    s, _, store = gold_state(tmp_path)
    TrialRunner(s, store, FakeModel(), ResultDB([BAD]), Operator(matches=[None])).run()  # pause in REVIEW
    assert s["phase"] == "REVIEW" and "comparison" in s["turns"][0]
    import sqlstudy.runner as runner
    monkeypatch.setattr(runner, "compare", lambda *a: pytest.fail("compared twice"))
    s2 = store.load()
    TrialRunner(s2, store, FakeModel(), ResultDB([]), Operator(matches=[True])).run()
    assert s2["status"] == "success"


def test_changed_gold_file_stops_the_trial(tmp_path):
    s, gold, store = gold_state(tmp_path)
    gold.write_text("topic_name,COUNT(*)\nEdukacja,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="changed during the trial"):
        TrialRunner(s, store, FakeModel(), ResultDB([GOOD]), Operator()).run()
    assert store.load()["phase"] == "REVIEW"


def test_without_gold_file_operator_reviews_as_before(tmp_path):
    s, store = setup(tmp_path)
    op = Operator(matches=[True])
    TrialRunner(s, store, FakeModel(), ResultDB([GOOD]), op).run()
    assert op.reviews == 1 and s["turns"][0]["result_evaluation_source"] == "operator"
    assert "comparison" not in s["turns"][0]


def test_repeated_sql_after_feedback_warns_operator(tmp_path):
    class WarningOperator(Operator):
        warnings = []
        def warn_repeated_sql(self, number, repeated):
            self.warnings.append((number, repeated))

    s, store = setup(tmp_path)
    model = FakeModel(["SELECT COUNT(*) FROM projects", "select count(*)\nfrom projects;", "SELECT 2"])
    op = WarningOperator(matches=[False, False, True], feedback=["Policz tylko aktywne.", "Nadal źle."])
    TrialRunner(s, store, model, FakeDB(), op).run()
    assert op.warnings == [(2, {"turn": 1, "kind": "formatting"})]
    assert s["turns"][1]["repeated_sql"] == {"turn": 1, "kind": "formatting"}
    assert "repeated_sql" not in s["turns"][2]
    events = [json.loads(l) for l in (tmp_path / "events.jsonl").read_text().splitlines()]
    assert [e["same_as_turn"] for e in events if e["event"] == "sql_repeated"] == [1]
    assert json.loads((tmp_path / "summary.json").read_text())["repeated_sql_turns"] == [2]


def alt_gold_state(tmp_path):
    from sqlstudy.compare import file_sha256
    main = tmp_path / "1.csv"
    alt = tmp_path / "1_alt_1.csv"
    main.write_text("topic_name,COUNT(*)\nEdukacja,3662\nEkologia,1719\n", encoding="utf-8")
    alt.write_text("topic_name,COUNT(*)\nEdukacja,3662\nEkologia,1719\nInny,0\n", encoding="utf-8")
    golds = [{"path": str(p), "sha256": file_sha256(p)} for p in (main, alt)]
    s = initial_state("test", {}, "E1_low", {"system_prompt": "S", "prompt": "TASK", "dialect": "mysql",
                      "expected_results": golds}, {})
    return s, Store(tmp_path / "trial")


def test_alternative_gold_file_counts_as_match(tmp_path):
    s, store = alt_gold_state(tmp_path)
    op = Operator()
    with_zero_row = (["t", "n"], [("Inny", 0), ("Ekologia", 1719), ("Edukacja", 3662)])
    TrialRunner(s, store, FakeModel(), ResultDB([with_zero_row]), op).run()
    turn = s["turns"][0]
    assert s["status"] == "success" and op.reviews == 0
    assert turn["comparison"]["expected_file"] == "1_alt_1.csv"
    assert [c["match"] for c in turn["comparisons"]] == [False, True]
    summary = json.loads((store.folder / "summary.json").read_text())
    assert summary["expected_results"] == ["1.csv", "1_alt_1.csv"]
    assert summary["final_matched_expected"] == "1_alt_1.csv"


def test_first_matching_gold_file_stops_the_search(tmp_path):
    s, store = alt_gold_state(tmp_path)
    TrialRunner(s, store, FakeModel(), ResultDB([GOOD]), Operator()).run()
    assert s["turns"][0]["comparison"]["expected_file"] == "1.csv"
    assert len(s["turns"][0]["comparisons"]) == 1


def test_no_gold_file_matches_operator_sees_closest(tmp_path):
    s, store = alt_gold_state(tmp_path)
    near_alt = (["t", "n"], [("Inny", 1), ("Ekologia", 1719), ("Edukacja", 3662)])
    op = Operator(matches=[None])
    TrialRunner(s, store, FakeModel(), ResultDB([near_alt]), op).run()
    turn = s["turns"][0]
    assert op.reviews == 1
    # vs 1.csv: one extra row; vs 1_alt_1.csv: one missing + one extra -> 1.csv is closer
    assert turn["comparison"]["match"] is False and turn["comparison"]["expected_file"] == "1.csv"
    assert turn["comparison"]["missing_count"] == 0 and turn["comparison"]["extra_count"] == 1
    assert [c["expected_file"] for c in turn["comparisons"]] == ["1.csv", "1_alt_1.csv"]


def test_trial_started_with_single_gold_file_still_resumes(tmp_path):
    from sqlstudy.compare import file_sha256
    gold = tmp_path / "gold.csv"
    gold.write_text("topic_name,COUNT(*)\nEdukacja,3662\nEkologia,1719\n", encoding="utf-8")
    s, store = setup(tmp_path)
    s.pop("expected_results")
    s.update(expected_result=str(gold), expected_result_sha256=file_sha256(gold))  # older state.json
    TrialRunner(s, store, FakeModel(), ResultDB([GOOD]), Operator()).run()
    assert s["status"] == "success" and s["turns"][0]["comparison"]["expected_file"] == "gold.csv"
