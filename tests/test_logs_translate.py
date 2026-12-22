import json
import os

import pytest

import logs_translate as lt
from sqlstudy.compare import compare
from tests.test_compare import gold, result
from sqlstudy.config import resolve_generation


@pytest.mark.parametrize("polish, english", [
    ("Wynik zgodny ze wzorcem.", "The result matches the expected result."),
    ("Model zwrócił 1 kolumn, wzorzec ma 2.", "The model returned 1 columns; the expected result has 2."),
    ("Inna liczba wierszy: model 4, wzorzec 3.", "Different number of rows: model 4, expected 3."),
    ("Brak kolumny modelu o wartościach zgodnych z kolumną wzorca: COUNT(DISTINCT u.user_id), a.b.",
     "No model column has values matching the expected column: COUNT(DISTINCT u.user_id), a.b."),
    ("Kolumny zgadzają się osobno, ale wiersze nie (inne powiązanie wartości).",
     "Columns match individually, but rows do not (values are paired differently)."),
    ("x-1: API Anthropic nie pozwala wyłączyć myślenia w tym modelu – użyto najniższego poziomu effort=low.",
     "x-1: the Anthropic API does not allow disabling thinking for this model – the lowest level effort=low was used."),
    ("g: Gemini 3.x nie pozwala wyłączyć myślenia – użyto najniższego dostępnego poziomu thinking_level=low.",
     "g: Gemini 3.x does not allow disabling thinking – the lowest available level thinking_level=low was used."),
    ("g: API Gemini 3.x (Google wycofało te parametry) nie obsługuje parametrów temperature, top_p – pominięto, "
     "model działa z wartościami domyślnymi dostawcy.",
     "g: Gemini 3.x API (Google removed these parameters) does not support the parameters temperature, top_p – "
     "omitted; the model runs with the provider's default values."),
    ("MySQL: OperationalError; kod=2013. Sprawdź połączenie, uprawnienia i limity.",
     "MySQL: OperationalError; code=2013. Check the connection, permissions and limits."),
    ("Lokalny błąd konfiguracji lub pliku: KeyError", "Local configuration or file error: KeyError"),
])
def test_templates(polish, english):
    assert lt.translate(polish)[0] == english


def test_templates_match_current_code(tmp_path):
    """Translated log texts must equal what the code produces now (logs_verify recomputes comparisons)."""
    g = gold(tmp_path, "a,b\n1,2\n")
    cases = [("Wynik zgodny ze wzorcem.", ["a", "b"], [[1, 2]]),
             ("Model zwrócił 1 kolumn, wzorzec ma 2.", ["a"], [[1]]),
             ("Inna liczba wierszy: model 2, wzorzec 1.", ["a", "b"], [[1, 2], [1, 2]]),
             ("Brak kolumny modelu o wartościach zgodnych z kolumną wzorca: b.", ["a", "b"], [[1, 3]])]
    for polish, cols, rows in cases:
        assert lt.translate(polish)[0] == compare(result(tmp_path, cols, rows), g).reason
    claude = {"provider": "anthropic", "model_id": "claude-opus-4-5", "thinking": "off"}
    for w in resolve_generation(claude, {"temperature": 0.05, "top_p": 0.9}, 1)[1]:
        pl = {"does not support": "claude-opus-4-5: API Anthropic nie obsługuje parametrów temperature, top_p, seed – "
                                  "pominięto, model działa z wartościami domyślnymi dostawcy.",
              "disabling thinking": "claude-opus-4-5: API Anthropic nie pozwala wyłączyć myślenia w tym modelu – "
                                    "użyto najniższego poziomu effort=low."}
        key = next(k for k in pl if k in w)
        assert lt.translate(pl[key])[0] == w


def test_untranslated_polish_in_program_field_is_reported(tmp_path):
    trial = tmp_path / "logs" / "t1"
    trial.mkdir(parents=True)
    (trial / "state.json").write_text(json.dumps({"turns": [{"comparison": {"reason": "Coś nowego."}}]},
                                                 ensure_ascii=False), encoding="utf-8")
    lines = []
    _, skipped, left = lt.run([tmp_path / "logs"], out=lines.append)
    assert left == {"Coś nowego.": 1} and not skipped
    assert lt.main([str(tmp_path / "logs")]) == 1


def make(tmp_path, response="Ok"):
    trial = tmp_path / "logs" / "t1"
    trial.mkdir(parents=True)
    state = {"turns": [{"response": response, "comparison": {"reason": "Wynik zgodny ze wzorcem."},
                        "execution": {"status": "ok", "preview": [["śląskie"]]}}],
             "messages": [{"role": "assistant", "content": "Przepraszam, nie rozumiem."}],
             "generation_warnings": []}
    (trial / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    events = [{"event": "result_comparison", "turn": 1, "reason": "Wynik zgodny ze wzorcem."},
              {"event": "response", "turn": 1, "response": response}]
    # pretty-printed events file (as some real logs are)
    (trial / "events.jsonl").write_text("\n".join(json.dumps(e, ensure_ascii=False, indent=2) for e in events) + "\n",
                                        encoding="utf-8")
    os.utime(trial / "state.json", ns=(1_000_000_000, 1_000_000_000))
    return trial


def test_apply_changes_only_program_fields_and_keeps_format(tmp_path):
    trial = make(tmp_path)
    before_events = (trial / "events.jsonl").read_text(encoding="utf-8")
    lt.run([tmp_path / "logs"], apply=True, backup=tmp_path / "b.tar.gz", out=lambda _: None)
    s = json.loads((trial / "state.json").read_text(encoding="utf-8"))
    assert s["turns"][0]["comparison"]["reason"] == "The result matches the expected result."
    assert s["turns"][0]["execution"]["preview"] == [["śląskie"]]          # database data unchanged
    assert s["messages"][0]["content"] == "Przepraszam, nie rozumiem."      # model text unchanged
    assert (trial / "state.json").stat().st_mtime_ns == 1_000_000_000
    after_events = (trial / "events.jsonl").read_text(encoding="utf-8")
    assert after_events == before_events.replace("Wynik zgodny ze wzorcem.", "The result matches the expected result.")
    assert (tmp_path / "b.tar.gz").exists()


def test_string_also_in_model_text_skips_file(tmp_path):
    trial = make(tmp_path, response="Wynik zgodny ze wzorcem.")
    before = (trial / "state.json").read_text(encoding="utf-8")
    lines = []
    _, skipped, _ = lt.run([tmp_path / "logs"], apply=True, backup=tmp_path / "b.tar.gz", out=lines.append)
    assert {p.name for p, _ in skipped} == {"state.json", "events.jsonl"}
    assert (trial / "state.json").read_text(encoding="utf-8") == before
