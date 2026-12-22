import os

from sqlstudy.cli import main


def test_env_file_is_loaded_without_overriding_shell(tmp_path, monkeypatch, capsys):
    env = tmp_path / ".env"
    env.write_text("SQLSTUDY_TEST_SHELL=from_file\nSQLSTUDY_TEST_FILE=from_file\n")
    monkeypatch.setenv("SQLSTUDY_TEST_SHELL", "from_shell")
    monkeypatch.delenv("SQLSTUDY_TEST_FILE", raising=False)
    try:
        assert main(["--list", "--env-file", str(env)]) == 0
        assert os.environ["SQLSTUDY_TEST_SHELL"] == "from_shell"
        assert os.environ["SQLSTUDY_TEST_FILE"] == "from_file"
    finally:
        os.environ.pop("SQLSTUDY_TEST_FILE", None)


def test_list_reports_model_limitations(tmp_path, capsys):
    assert main(["--list", "--env-file", str(tmp_path / "missing.env")]) == 0
    out = capsys.readouterr().out
    assert "Anthropic API does not support the parameters temperature, top_p, seed" in out
    assert "thinking_level=low" in out


def test_invalid_sampling_is_rejected(tmp_path, capsys):
    assert main(["--list", "--top-p", "0", "--env-file", str(tmp_path / "x")]) == 1
    assert "top_p" in capsys.readouterr().err


def test_trials_run_model_by_model(tmp_path, monkeypatch):
    import json
    import sqlstudy.cli as cli
    models = {name: {"provider": "mistral", "model_id": name, "api_key_env": "K"} for name in ("a", "b")}
    (tmp_path / "models.json").write_text(json.dumps(models))
    (tmp_path / "tasks.json").write_text("{}")
    (tmp_path / "db.json").write_text(json.dumps({"dialect": "mysql"}))
    for key in ["MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]:
        monkeypatch.setenv(key, "x")
    monkeypatch.setattr(cli, "load_task", lambda path, name: {"prompt": "P", "system_prompt": "S", "dialect": "mysql"})
    order = []
    monkeypatch.setattr(cli, "run_state", lambda state, store: order.append((state["model_name"], state["repetition"])) or 0)
    assert cli.main(["--task", "T", "--models", "a,b", "--repetitions", "3",
                     "--models-file", str(tmp_path / "models.json"), "--tasks-file", str(tmp_path / "tasks.json"),
                     "--db-config", str(tmp_path / "db.json"), "--logs-dir", str(tmp_path / "logs"),
                     "--env-file", str(tmp_path / "none")]) == 0
    assert order == [("a", 1), ("a", 2), ("a", 3), ("b", 1), ("b", 2), ("b", 3)]
