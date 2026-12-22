import json
import os

import pytest

import logs_rename_tasks as rt
from tests.test_logs_verify import make_trial


def to_old(folder):
    """Turn a freshly made trial (E1_low) back into the old naming (T01_low), as the study logs were."""
    for name in rt.EDITED:
        p = folder / name
        p.write_text(p.read_text(encoding="utf-8").replace("E1_low", "T01_low"), encoding="utf-8")
    old = folder.with_name(folder.name.replace("_E1_low_", "_T01_low_"))
    folder.rename(old)
    return old


def snapshot(folder):
    return {f.name: f.read_text(encoding="utf-8") for f in sorted(folder.iterdir()) if f.is_file()}


def test_rename_restores_new_ids_and_keeps_everything_else(tmp_path):
    new = make_trial(tmp_path)
    state = json.loads((new / "state.json").read_text(encoding="utf-8"))
    state["turns"][0]["execution"]["result_file"] = str(new / "result-01.jsonl")
    state["messages"][0]["content"] += ' Mention "T01_low" and T10 in text.'
    (new / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    expected = snapshot(new)
    old = to_old(new)
    # an escaped "T01_low" inside free text is not a task field, so it is left as it is
    os.utime(old / "state.json", (1_000_000, 1_000_000))
    todo = rt.plan([old.parent])
    assert [(f.name, t.name) for f, t, _ in todo] == [(old.name, new.name)]
    rt.apply(todo)
    assert not old.exists() and snapshot(new) == expected
    assert (new / "state.json").stat().st_mtime == 1_000_000
    assert rt.plan([new.parent]) == []  # idempotent


def test_backup_suffix_and_mapping():
    assert rt.new_folder_name("badanie_T10_high_pllum_r2_20261218T092406Z_07b943c1__kopia2") == \
        "badanie_M2_high_pllum_r2_20261218T092406Z_07b943c1__kopia2"
    assert rt.new_folder_name("badanie_T05_low_x_r1_20261201T120000Z_0123abcd").startswith("badanie_H1_low_")
    assert rt.new_folder_name("badanie_E1_low_x_r1_20261201T120000Z_0123abcd") is None


def test_check_refuses_other_changes(tmp_path):
    p = tmp_path / "state.json"
    with pytest.raises(rt.RenameError, match="more than task identifiers"):
        rt.check(p, '{"task_name": "T01_low", "x": 1}', '{"task_name": "E1_low", "x": 2}')


def test_cli_preview_changes_nothing(tmp_path, capsys):
    old = to_old(make_trial(tmp_path))
    before = snapshot(old)
    assert rt.main([str(old.parent)]) == 0
    assert old.exists() and snapshot(old) == before
    assert "Trials to rename: 1" in capsys.readouterr().out
