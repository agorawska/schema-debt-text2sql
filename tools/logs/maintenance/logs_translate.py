"""Translate program-generated Polish messages stored in trial logs into English.

Usage:
    python tools/logs/maintenance/logs_translate.py                      # preview for logs/
    python tools/logs/maintenance/logs_translate.py --apply              # translate (makes a tar.gz backup of changed files first)
    python tools/logs/maintenance/logs_translate.py logs other_dir --apply

Only text written by the program itself is translated, in these fields:
  state.json   turns[].comparison.reason, turns[].comparisons[].reason, turns[].execution.error,
               last_infrastructure_error.error, generation_warnings[]
  summary.json generation_warnings[]
  events.jsonl result_comparison.reason, sql_execution_finished.error, generation_warnings.warnings[]
The English wording is identical to what the current code produces, so logs_verify.py --revalidate
finds no differences between stored and recomputed comparisons.

Never changed: anything sent to or produced by the model (messages, responses, SQL, feedback),
database values (previews, result rows) and every other field. Files are edited in place by replacing
only the translated JSON string literals, so formatting (including pretty-printed events files) and
modification times are preserved. A string that appears elsewhere in the same file (e.g. inside a model
response) is not touched: such a file is reported and skipped.
"""
import argparse
import json
import os
import re
import sys
import tarfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "harness"))

ROOT = Path(__file__).resolve().parents[3]  # repository root
from sqlstudy.trial_dirs import trial_dirs  # noqa: E402

LABELS = {
    "Endpoint OpenAI-compatible": "OpenAI-compatible endpoint",
    "API Anthropic": "Anthropic API",
    "API Gemini 3.x (Google wycofało te parametry)": "Gemini 3.x API (Google removed these parameters)",
    "API Gemini": "Gemini API",
    "API Mistral": "Mistral API",
}
_label_re = "|".join(re.escape(k) for k in sorted(LABELS, key=len, reverse=True))

# (name, Polish pattern matched against the whole string, English replacement)
TEMPLATES = [
    ("match", r"Wynik zgodny ze wzorcem\.", lambda m: "The result matches the expected result."),
    ("column_count", r"Model zwrócił (\d+) kolumn, wzorzec ma (\d+)\.",
     lambda m: f"The model returned {m[1]} columns; the expected result has {m[2]}."),
    ("row_count", r"Inna liczba wierszy: model (\d+), wzorzec (\d+)\.",
     lambda m: f"Different number of rows: model {m[1]}, expected {m[2]}."),
    ("missing_column", r"Brak kolumny modelu o wartościach zgodnych z kolumną wzorca: (.*)\.",
     lambda m: f"No model column has values matching the expected column: {m[1]}."),
    ("rows_differ", r"Kolumny zgadzają się osobno, ale wiersze nie \(inne powiązanie wartości\)\.",
     lambda m: "Columns match individually, but rows do not (values are paired differently)."),
    ("anthropic_thinking",
     r"(.+): API Anthropic nie pozwala wyłączyć myślenia w tym modelu – użyto najniższego poziomu effort=low\.",
     lambda m: f"{m[1]}: the Anthropic API does not allow disabling thinking for this model – "
               "the lowest level effort=low was used."),
    ("gemini_thinking",
     r"(.+): Gemini 3\.x nie pozwala wyłączyć myślenia – użyto najniższego dostępnego poziomu thinking_level=low\.",
     lambda m: f"{m[1]}: Gemini 3.x does not allow disabling thinking – "
               "the lowest available level thinking_level=low was used."),
    ("unsupported_params",
     rf"(.+?): ({_label_re}) nie obsługuje parametrów (.+) – pominięto, model działa z wartościami domyślnymi dostawcy\.",
     lambda m: f"{m[1]}: {LABELS[m[2]]} does not support the parameters {m[3]} – omitted; "
               "the model runs with the provider's default values."),
    ("mysql_infra", r"MySQL: (\w+); kod=(.*)\. Sprawdź połączenie, uprawnienia i limity\.",
     lambda m: f"MySQL: {m[1]}; code={m[2]}. Check the connection, permissions and limits."),
    ("local_error", r"Lokalny błąd konfiguracji lub pliku: (\w+)",
     lambda m: f"Local configuration or file error: {m[1]}"),
    ("fetch_limit", r"Przekroczono limit pobierania wyników; wynik jest niepełny i nie może być oceniony\.",
     lambda m: "Result fetch limit exceeded; the result is incomplete and cannot be evaluated."),
]
_compiled = [(name, re.compile(pat, re.S), repl) for name, pat, repl in TEMPLATES]
POLISH = re.compile(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]")


def translate(text):
    """Returns (English text, template name) or (None, None) when no template matches."""
    for name, pattern, repl in _compiled:
        m = pattern.fullmatch(text)
        if m:
            return repl(m), name
    return None, None


def program_strings(kind, data):
    """Program-written strings of one parsed object (state, summary or one event)."""
    out = []
    if kind == "state":
        for turn in data.get("turns", []):
            out.append((turn.get("comparison") or {}).get("reason"))
            out += [(c or {}).get("reason") for c in turn.get("comparisons") or []]
            out.append((turn.get("execution") or {}).get("error"))
        out.append((data.get("last_infrastructure_error") or {}).get("error"))
        out += data.get("generation_warnings") or []
    elif kind == "summary":
        out += data.get("generation_warnings") or []
    elif kind == "event":
        event = data.get("event")
        if event == "result_comparison":
            out.append(data.get("reason"))
        elif event == "sql_execution_finished":
            out.append(data.get("error"))
        elif event == "generation_warnings":
            out += data.get("warnings") or []
    return [s for s in out if isinstance(s, str)]


def parse_events(text):
    """Events as objects; handles JSONL and pretty-printed (concatenated) JSON objects."""
    decoder, pos, events = json.JSONDecoder(), 0, []
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            return events
        obj, pos = decoder.raw_decode(text, pos)
        events.append(obj)


def literal(s):
    return json.dumps(s, ensure_ascii=False)


def plan_file(path, kind):
    """Returns (new text or None, Counter of templates, list of untranslated Polish strings, skip reason)."""
    text = path.read_text(encoding="utf-8")
    objs = parse_events(text) if kind == "event" else [json.loads(text)]
    wanted, used, left = Counter(), Counter(), []
    mapping = {}
    for obj in objs:
        for s in program_strings(kind, obj):
            new, name = translate(s)
            if new is not None:
                mapping[s] = new
                wanted[s] += 1
                used[name] += 1
            elif POLISH.search(s):
                left.append(s)
    for old, n in wanted.items():
        if text.count(literal(old)) != n:
            return None, Counter(), left, f"the string also appears outside program fields: {old[:80]!r}"
    for old, new in mapping.items():
        text = text.replace(literal(old), literal(new))
    return (text if mapping else None), used, left, None


def trial_files(dirs):
    for d in dirs:
        for trial in trial_dirs(d):
            for name, kind in [("state.json", "state"), ("summary.json", "summary"), ("events.jsonl", "event")]:
                if (trial / name).is_file():
                    yield trial / name, kind


def run(dirs, apply=False, backup=None, out=print):
    changes, used, leftovers, skipped = [], Counter(), Counter(), []
    for path, kind in trial_files(dirs):
        try:
            new, u, left, skip = plan_file(path, kind)
        except (ValueError, json.JSONDecodeError) as exc:
            skipped.append((path, f"cannot parse: {exc}"))
            continue
        used += u
        leftovers.update(left)
        if skip:
            skipped.append((path, skip))
        elif new is not None:
            changes.append((path, new))
    out(f"Files to change: {len(changes)}")
    for name, n in sorted(used.items()):
        out(f"  {name}: {n}")
    for path, why in skipped:
        out(f"SKIPPED {path}: {why}")
    for s, n in leftovers.most_common():
        out(f"UNTRANSLATED ({n}x): {s[:160]}")
    if not apply:
        out("Preview only: nothing changed. Add --apply to translate.")
        return changes, skipped, leftovers
    if changes:
        backup = Path(backup or ROOT / f"logs_translation_backup_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.tar.gz")
        with tarfile.open(backup, "w:gz") as tar:
            for path, _ in changes:
                tar.add(path, arcname=os.path.relpath(path, ROOT) if path.is_relative_to(ROOT) else str(path))
        out(f"Backup of the original files: {backup}")
    for path, new in changes:
        st = path.stat()
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(new, encoding="utf-8")
        tmp.replace(path)
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
    out(f"Translated {len(changes)} files.")
    return changes, skipped, leftovers


def main(argv=None):
    p = argparse.ArgumentParser(description="Translate program-generated Polish messages in trial logs to English.")
    p.add_argument("dirs", nargs="*", type=Path,
                   default=[ROOT / "logs"])
    p.add_argument("--apply", action="store_true", help="Translate (without it: preview only)")
    p.add_argument("--backup", type=Path, help="Backup archive path (default: logs_translation_backup_<time>.tar.gz)")
    args = p.parse_args(argv)
    dirs = [d for d in args.dirs if d.is_dir()]
    if not dirs:
        print("Error: none of the given directories exists.", file=sys.stderr)
        return 1
    _, skipped, leftovers = run(dirs, args.apply, args.backup)
    return 1 if skipped or leftovers else 0


if __name__ == "__main__":
    sys.exit(main())
