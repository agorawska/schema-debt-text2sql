import json
from pathlib import Path

import pytest

from sqlstudy.config import load_task, resolve_generation, validate_model


ROOT = Path(__file__).resolve().parent.parent / "harness"


def test_all_migrated_models_validate():
    models = json.loads((ROOT / "models.json").read_text())
    assert len(models) == 8
    for name, model in models.items():
        if "REPLACE_ME" in model.get("base_url", ""):
            with pytest.raises(ValueError, match="fill in base_url"):
                validate_model(model)
        else:
            validate_model(model)


def test_task_lookup_and_prompt_files(tmp_path):
    (tmp_path / "ddl.sql").write_text("CREATE TABLE t(id INTEGER);")
    (tmp_path / "system.txt").write_text("SYSTEM {ddl}")
    (tmp_path / "prompt.txt").write_text("TASK")
    tasks = {"M4": {"prompt_file": "prompt.txt", "ddl_file": "ddl.sql", "system_prompt_file": "system.txt"}}
    (tmp_path / "tasks.json").write_text(json.dumps(tasks))
    result = load_task(tmp_path / "tasks.json", "M4")
    assert result["prompt"] == "TASK"
    assert "CREATE TABLE" in result["system_prompt"]
    with pytest.raises(ValueError):
        load_task(tmp_path / "tasks.json", "unknown")


def test_placeholder_task_fails_before_api_call(tmp_path):
    (tmp_path / "ddl.sql").write_text("CREATE TABLE t(id INTEGER);")
    (tmp_path / "system.txt").write_text("SYSTEM {ddl}")
    tasks = {"T": {"prompt": "REPLACE_ME", "ddl_file": "ddl.sql", "system_prompt_file": "system.txt"}}
    (tmp_path / "tasks.json").write_text(json.dumps(tasks))
    with pytest.raises(ValueError, match="Fill in"):
        load_task(tmp_path / "tasks.json", "T")


def test_study_tasks_have_low_and_high_variants(tmp_path):
    tasks = json.loads((ROOT / "tasks.json").read_text())
    assert len(tasks) == 32
    from sqlstudy.task_ids import ORDER
    assert [k.split("_")[0] for k in tasks][::2] == ORDER  # article order, low before high
    for base in ORDER:
        low, high = tasks[f"{base}_low"], tasks[f"{base}_high"]
        assert low["title_pl"] == high["title_pl"] and low["category"] == high["category"]
        assert low["prompt"] != high["prompt"]
    # Every task loads once a DDL is present (the real schema is not in the repo).
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts" / "mysql57.txt").write_text((ROOT / "prompts" / "mysql57.txt").read_text())
    (tmp_path / "simplified_ddl.sql").write_text("CREATE TABLE projects(id INTEGER);")
    import shutil
    shutil.copytree(ROOT / "tasks_results", tmp_path / "tasks_results")
    (tmp_path / "tasks.json").write_text(json.dumps(tasks))
    for name, task in tasks.items():
        loaded = load_task(tmp_path / "tasks.json", name)
        assert loaded["prompt"] == task["prompt"] and loaded["dialect"] == "mysql"
        assert "\u2018" not in task["prompt"] and "\u2019" not in task["prompt"]


def model(provider, model_id="m", **extra):
    return {"provider": provider, "model_id": model_id, "api_key_env": "K", **extra}


SAMPLING = {"temperature": 0.05, "top_p": 0.9}


def test_shared_sampling_and_seed_are_mapped_per_provider():
    hf, warnings = resolve_generation(model("openai_compatible", base_url="https://x"), SAMPLING, 7)
    assert hf["generation"] == {"temperature": 0.05, "top_p": 0.9, "seed": 7} and warnings == []
    mistral, _ = resolve_generation(model("mistral", generation={"max_tokens": 2048}), SAMPLING, 7)
    assert mistral["generation"] == {"max_tokens": 2048, "temperature": 0.05, "top_p": 0.9, "random_seed": 7}
    gemini, _ = resolve_generation(model("google", "gemini-2.5-flash"), SAMPLING, 7)
    assert gemini["generation"]["seed"] == 7


def test_unsupported_params_are_reported_for_claude():
    claude, warnings = resolve_generation(model("anthropic", "claude-opus-4-8", thinking="off",
                                                generation={"max_tokens": 4096}), SAMPLING, 7)
    assert claude["generation"] == {"max_tokens": 4096}
    assert claude["thinking_config"] == {"type": "disabled"}
    assert len(warnings) == 1 and "temperature, top_p, seed" in warnings[0]


def test_thinking_off_per_gemini_generation():
    flash, warnings = resolve_generation(model("google", "gemini-2.5-flash", thinking="off"), SAMPLING, 1)
    assert flash["thinking_config"] == {"thinking_budget": 0} and warnings == []
    pro, warnings = resolve_generation(model("google", "gemini-3.1-pro-preview", thinking="off"), SAMPLING, 1)
    assert pro["thinking_config"] == {"thinking_level": "low"}
    assert any("does not allow disabling" in w for w in warnings)


def test_gemini_3_drops_temperature_and_top_p_but_keeps_seed():
    flash, warnings = resolve_generation(model("google", "gemini-3.8-flash"), SAMPLING, 5)
    assert flash["generation"] == {"seed": 5}
    assert len(warnings) == 1 and "temperature, top_p" in warnings[0]


def test_opus_5_5_cannot_disable_thinking_uses_low_effort():
    opus, warnings = resolve_generation(model("anthropic", "claude-opus-5-5", thinking="off",
                                              generation={"max_tokens": 16000}), SAMPLING, 1)
    assert "thinking_config" not in opus
    assert opus["output_config"] == {"effort": "low"}
    assert len(warnings) == 2 and "effort=low" in warnings[1]


def test_placeholder_base_url_blocks_run():
    with pytest.raises(ValueError, match="fill in base_url"):
        validate_model(model("openai_compatible", base_url="https://REPLACE_ME.example/v1/"))


@pytest.mark.parametrize("key", ["temperature", "top_p", "seed", "random_seed"])
def test_per_model_shared_params_are_rejected(key):
    with pytest.raises(ValueError, match="jointly"):
        validate_model(model("mistral", generation={key: 1}))


def test_thinking_only_for_supported_providers():
    with pytest.raises(ValueError, match="thinking"):
        validate_model(model("mistral", thinking="off"))
    with pytest.raises(ValueError, match="thinking"):
        validate_model(model("google", thinking="on"))


def test_expected_result_file_is_resolved_and_hashed(tmp_path):
    (tmp_path / "ddl.sql").write_text("CREATE TABLE t(id INTEGER);")
    (tmp_path / "system.txt").write_text("SYSTEM {ddl}")
    (tmp_path / "gold.csv").write_text("a,b\n1,2\n")
    (tmp_path / "gold_alt_1.csv").write_text("a,b\n1,2\n3,0\n")
    common = {"prompt": "TASK", "ddl_file": "ddl.sql", "system_prompt_file": "system.txt"}
    tasks = {"T": {**common, "expected_result_files": ["gold.csv", "gold_alt_1.csv"]},
             "LEGACY": {**common, "expected_result_file": "gold.csv"},
             "MISSING": {**common, "expected_result_files": ["gold.csv", "nope.csv"]}}
    (tmp_path / "tasks.json").write_text(json.dumps(tasks))
    task = load_task(tmp_path / "tasks.json", "T")
    assert [g["path"] for g in task["expected_results"]] == [
        str((tmp_path / "gold.csv").resolve()), str((tmp_path / "gold_alt_1.csv").resolve())]
    assert all(len(g["sha256"]) == 64 for g in task["expected_results"])
    assert len(load_task(tmp_path / "tasks.json", "LEGACY")["expected_results"]) == 1
    with pytest.raises(ValueError, match="Missing expected result file: nope.csv"):
        load_task(tmp_path / "tasks.json", "MISSING")


def test_real_expected_results_load():
    from sqlstudy.compare import load_expected
    tasks = json.loads((ROOT / "tasks.json").read_text())
    files = {f for t in tasks.values() for f in t.get("expected_result_files", [])}
    on_disk = {f"tasks_results/{p.name}" for p in (ROOT / "tasks_results").glob("*.csv")}
    assert files == on_disk  # every gold file is linked, no link points to a missing file
    for name in files:
        columns, rows = load_expected(ROOT / name)
        assert columns and rows
