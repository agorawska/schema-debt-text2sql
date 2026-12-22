from sqlstudy.trial_dirs import trial_dirs


def make(folder, state=True):
    folder.mkdir(parents=True)
    if state:
        (folder / "state.json").write_text("{}")


def test_finds_flat_and_grouped_trials_by_name(tmp_path):
    make(tmp_path / "diagnostic" / "claude" / "s_E2_low_claude")
    make(tmp_path / "control" / "alia" / "s_C1_low_alia")
    make(tmp_path / "s_E1_low_new_run")
    assert [p.name for p in trial_dirs(tmp_path)] == ["s_C1_low_alia", "s_E1_low_new_run", "s_E2_low_claude"]


def test_skips_excluded_unless_given_as_root(tmp_path):
    make(tmp_path / "excluded" / "s_E1_low_a__before_repair")
    assert trial_dirs(tmp_path) == []
    assert len(trial_dirs(tmp_path / "excluded")) == 1


def test_reports_trial_without_state(tmp_path):
    make(tmp_path / "diagnostic" / "claude" / "broken", state=False)
    assert [p.name for p in trial_dirs(tmp_path)] == ["broken"]
