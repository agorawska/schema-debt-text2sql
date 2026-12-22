"""Consistency checker for study logs.

Usage:
    python tools/logs/logs_verify.py [LOGS_DIR ...] [-m MODEL ...] [-t TASK ...] [--level info|warn|error]
                          [--revalidate] [--no-current] [-o report.json]

Examples:
    python tools/logs/logs_verify.py                       # whole logs/ directory, shows errors and warnings
    python tools/logs/logs_verify.py -t M3 -m claude       # selected trials only
    python tools/logs/logs_verify.py --level error         # errors only
    python tools/logs/logs_verify.py logs other_logs       # several directories (e.g. duplicate trial_id across them)

For each trial (directory) it checks:
  files       - presence of state.json, summary.json, events.jsonl; leftovers (*.tmp, *.partial),
                whether the directory name matches the model/task/repetition/start time;
  state.json  - status/phase, turn numbering, consistency of each turn's fields (validation ->
                execution -> evaluation -> feedback), error counters and budget, messages history,
                SQL repeats;
  result-NN   - whether a result file exists for every turn with an 'ok' execution, whether columns,
                row count and preview match state.json, whether the file comes from the last execution
                (modification time), orphaned files from rolled-back turns;
  comparison  - re-compares result-NN with the expected-result files (same outcome and reason as in
                state.json), SHA-256 checksums of expected results recorded in the trial vs files on disk;
  events.jsonl- JSONL format (glued lines, pretty-printing after manual editing), time order,
                trial_started/generation_warnings, and for each turn: response, sql_repeated,
                sql_validation, sql_execution_started/finished, result_comparison, evaluation,
                feedback - presence, duplicates (traces of rollback), whether the last event matches
                state.json, events for turns absent from state.json;
  summary.json- comparison with a summary recomputed from state.json (like Store.summary);
  currency    - (by default) task_hash vs the current tasks.json, and re-evaluation of results
                against the current set of expected results (e.g. newly added *_alt_N.csv files).
Across trials: duplicate trial_id, repeated (model, task, repetition), differing model_id,
task_hash, sampling, max_corrections within a model/task.

Levels: ERROR - data inconsistency; WARN - trace of manual intervention/rollback or a change since
the trial, needs review; INFO - older log format, informational. Exit code 1 if there are errors.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
import hashlib
import json
import logging
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HARNESS = REPO / "harness"
ROOT = HARNESS
sys.path.insert(0, str(HARNESS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from logs_summary import normalize_task_filter, task_matches  # noqa: E402
from sqlstudy.compare import compare, file_sha256  # noqa: E402
from sqlstudy.config import load_json, load_task  # noqa: E402
from sqlstudy.sqlgate import find_repeated_sql, validate  # noqa: E402
from sqlstudy.store import Store  # noqa: E402

logging.getLogger("sqlglot").setLevel(logging.ERROR)

LEVELS = {"info": 0, "warn": 1, "error": 2}
LEVEL_NAMES = {0: "INFO", 1: "WARN", 2: "ERROR"}
INFO, WARN, ERROR = 0, 1, 2

KNOWN_FILES = {"state.json", "summary.json", "events.jsonl", "run.lock", "comment.txt"}
RESULT_FILE = re.compile(r"^result-(\d+)\.jsonl$")
DIR_NAME = re.compile(r"^(?P<study>.+)_(?P<task>[A-Z]+\d+_(?:low|high))_(?P<model>.+)_r(?P<rep>\d+)_"
                      r"(?P<stamp>\d{8}T\d{6}Z)_[0-9a-f]{8}(?:__\w+)?$")
# logs/excluded/ holds the versions of repaired trials from before the repair; verify it separately
EXCLUDED_DIR = "excluded"
TURN_EVENTS = ["response", "sql_repeated", "sql_validation", "sql_execution_started",
               "sql_execution_finished", "result_comparison", "evaluation", "feedback"]
TRIAL_EVENTS = {"trial_started", "generation_warnings"}
FINISHED_STATUSES = {"success", "failed_budget"}
PAUSED_DB = {"infra_error", "resource_limit"}
MTIME_TOLERANCE = 3  # s


@dataclass
class Issue:
    level: int
    code: str
    message: str
    turn: int | None = None

    def as_dict(self):
        return {**asdict(self), "level": LEVEL_NAMES[self.level]}


class Trial:
    def __init__(self, folder: Path):
        self.folder = folder
        self.issues: list[Issue] = []
        self.state = None
        self.summary = None
        self.events: list[dict] = []

    def add(self, level, code, message, turn=None):
        self.issues.append(Issue(level, code, message, turn))

    @property
    def name(self):
        return self.folder.name


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_ts(value):
    try:
        return datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def short(value, limit=80):
    text = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
    text = text.replace("\n", "\\n")
    return text if len(text) <= limit else text[:limit] + "…"


def diff(trial, level, code, what, actual, expected, turn=None):
    """Report a difference if the values differ; return True if they match."""
    if actual == expected:
        return True
    trial.add(level, code, f"{what}: {short(actual)} ≠ {short(expected)}", turn)
    return False


# ---------------------------------------------------------------- files and loading

def read_json_file(trial, name):
    path = trial.folder / name
    if not path.exists():
        trial.add(ERROR, "missing_file", f"Missing file {name}.")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        trial.add(ERROR, "bad_json", f"{name} is not valid JSON: {exc}")
        return None


def read_events(trial):
    """Read events.jsonl robustly against manual edits and report deviations from the JSONL format."""
    path = trial.folder / "events.jsonl"
    if not path.exists():
        trial.add(ERROR, "missing_file", "Missing file events.jsonl.")
        return []
    text = path.read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    events, pos, multiline, glued, prev_end = [], 0, 0, [], 0
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            break
        start = pos
        try:
            obj, pos = decoder.raw_decode(text, pos)
        except json.JSONDecodeError as exc:
            line = text.count("\n", 0, start) + 1
            trial.add(ERROR, "events_corrupt", f"events.jsonl: unreadable content from line {line}: {exc.msg}; "
                                               "remaining events skipped.")
            break
        if "\n" in text[start:pos]:
            multiline += 1
        if events and "\n" not in text[prev_end:start]:
            glued.append(text.count("\n", 0, start) + 1)
        prev_end = pos
        if not isinstance(obj, dict) or "event" not in obj:
            trial.add(ERROR, "events_corrupt", f"events.jsonl: object without an 'event' field: {short(obj)}")
            continue
        obj["_index"] = len(events)
        events.append(obj)
    if multiline:
        trial.add(WARN, "events_not_jsonl", f"events.jsonl is not in JSONL format ({multiline} events "
                                            "spread over multiple lines) - file edited/formatted manually.")
    if glued:
        trial.add(WARN, "events_glued", "events.jsonl: events glued on one line (missing newline) "
                                        f"at lines {', '.join(map(str, glued))} - trace of manually "
                                        "truncating the file and appending further events.")
    if text and not text.endswith("\n"):
        trial.add(WARN, "events_no_newline", "events.jsonl does not end with a newline - "
                                             "the next event will be glued to the last one.")
    return events


def check_files(trial):
    for path in sorted(trial.folder.iterdir()):
        name = path.name
        if path.is_dir():
            trial.add(WARN, "unexpected_file", f"Unexpected subdirectory {name}.")
        elif name.endswith((".tmp", ".partial")):
            trial.add(WARN, "leftover_file", f"Leftover from an interrupted write: {name}.")
        elif name not in KNOWN_FILES and not RESULT_FILE.match(name):
            trial.add(WARN, "unexpected_file", f"Unexpected file {name}.")
        elif name == "comment.txt":
            trial.add(INFO, "comment", "Operator comment: " + short(path.read_text(encoding="utf-8"), 200))


def check_dir_name(trial):
    s = trial.state
    m = DIR_NAME.match(trial.name)
    if not m:
        if not trial.name.startswith("demo_"):
            trial.add(WARN, "dir_name", "Directory name does not match the pattern study_task_model_rN_time_id.")
        return
    diff(trial, ERROR, "dir_name", "Task in directory name vs state.task_name", m["task"], s.get("task_name"))
    diff(trial, ERROR, "dir_name", "Model in directory name vs state.model_name", m["model"],
         re.sub(r"[^\w-]+", "_", s.get("model_name") or ""))
    diff(trial, ERROR, "dir_name", "Repetition in directory name vs state.repetition", int(m["rep"]),
         s.get("repetition"))
    if s.get("study"):
        diff(trial, WARN, "dir_name", "Study in directory name vs state.study", m["study"],
             re.sub(r"[^\w-]+", "_", s["study"]))
    created = parse_ts(s.get("created_at"))
    stamp = datetime.strptime(m["stamp"] + "+0000", "%Y%m%dT%H%M%SZ%z")
    if created and abs(created - stamp) > timedelta(minutes=2):
        trial.add(WARN, "dir_name", f"Time in directory name ({m['stamp']}) differs from created_at "
                                    f"({s.get('created_at')}) - directory copied/renamed?")


# ---------------------------------------------------------------- state.json

def expected_phase_ok(state):
    """Whether the last turn matches the phase in which the trial stopped."""
    phase, turns = state.get("phase"), state.get("turns") or []
    last = turns[-1] if turns else None
    if phase in {"GENERATE", "REQUESTING", "API_PAUSED"}:
        return last is None or "feedback" in last
    if last is None:
        return False
    if phase == "VALIDATE":
        return "validation" not in last
    if phase in {"EXECUTE", "MANUAL_EXECUTION"}:
        return (last.get("validation") or {}).get("ok") is True and last.get("compiled") is None
    if phase == "DB_PAUSED":
        return (last.get("execution") or {}).get("status") in PAUSED_DB
    if phase == "REVIEW":
        return last.get("compiled") is True and last.get("result_matches") is None
    if phase == "DECIDE":
        return not last.get("counted") or "feedback" not in last
    if phase in {"FEEDBACK", "FINISHED"}:
        return last.get("counted") is True and "feedback" not in last
    return False


def check_state(trial):
    s = trial.state
    for key in ("trial_id", "model_name", "task_name", "repetition", "status", "phase", "turns", "errors",
                "messages", "max_corrections", "dialect"):
        if key not in s:
            trial.add(ERROR, "state_key", f"state.json: missing key {key}.")
    if any(k not in s for k in ("turns", "errors", "messages", "status", "phase")):
        return
    status, phase, turns = s["status"], s["phase"], s["turns"]
    if status in FINISHED_STATUSES and phase != "FINISHED":
        trial.add(ERROR, "status_phase", f"Status {status}, but phase {phase} (expected FINISHED).")
    elif status == "running" and phase == "FINISHED":
        trial.add(ERROR, "status_phase", "Phase FINISHED with status running.")
    elif status not in FINISHED_STATUSES | {"running"}:
        trial.add(ERROR, "status_phase", f"Unknown status {status}.")
    if status == "running":
        trial.add(INFO, "unfinished", f"Trial unfinished (phase {phase}).")
    if not expected_phase_ok(s):
        trial.add(ERROR, "status_phase", f"Last turn does not match phase {phase} - state rolled back inconsistently?")

    numbers = [t.get("number") for t in turns]
    if numbers != list(range(1, len(turns) + 1)):
        trial.add(ERROR, "turn_numbers", f"Turn numbers {numbers} are not consecutive from 1.")

    manual = s.get("manual_db")
    for i, t in enumerate(turns):
        check_turn(trial, s, t, is_last=i == len(turns) - 1, manual=manual)

    # Error counters and budget.
    counted = Counter(t.get("error_type") for t in turns if t.get("counted") and t.get("error_type"))
    expected_errors = {"syntactic": counted["syntactic"], "semantic": counted["semantic"]}
    diff(trial, ERROR, "errors", "state.errors vs number of counted turns with an error", s["errors"], expected_errors)
    limit = s["max_corrections"]
    running = {"syntactic": 0, "semantic": 0}
    for t in turns:
        if t.get("counted") and t.get("error_type") in running:
            running[t["error_type"]] += 1
            if running[t["error_type"]] > limit and t is not turns[-1]:
                trial.add(ERROR, "budget", f"{t['error_type']} error budget exceeded in turn {t['number']}, "
                                           "but the trial continued.", t["number"])
    if status == "success":
        if not turns or turns[-1].get("result_matches") is not True:
            trial.add(ERROR, "budget", "Status success, but the last turn does not have result_matches = true.")
    elif status == "failed_budget":
        last_type = turns[-1].get("error_type") if turns else None
        if not last_type or s["errors"].get(last_type, 0) <= limit:
            trial.add(ERROR, "budget", f"Status failed_budget, but the budget was not exceeded "
                                       f"(errors={s['errors']}, max_corrections={limit}).")
    if status in FINISHED_STATUSES:
        expected_turns = sum(s["errors"].values()) + (status == "success")
        diff(trial, ERROR, "budget", "Number of turns vs sum of errors (+1 for success)", len(turns), expected_turns)

    check_messages(trial, s)
    check_repeated(trial, s)


def check_turn(trial, s, t, is_last, manual):
    n = t.get("number")
    v = t.get("validation")
    complete = not is_last or s["phase"] in {"FEEDBACK", "FINISHED", "GENERATE", "REQUESTING", "API_PAUSED"}
    if v is None:
        if complete or s["phase"] not in {"VALIDATE"}:
            trial.add(ERROR, "turn", "Missing validation result (validation).", n)
        return
    diff(trial, ERROR, "turn", "turn.sql vs validation.sql", t.get("sql"), v.get("sql"), n)
    ex = t.get("execution")
    if not v.get("ok"):
        diff(trial, ERROR, "turn", "error_type after rejection by the validator", t.get("error_type"), "syntactic", n)
        diff(trial, ERROR, "turn", "evaluation_source after rejection", t.get("evaluation_source"), "validator", n)
        diff(trial, ERROR, "turn", "compiled after rejection", t.get("compiled"), None, n)
        if ex is not None or t.get("executed"):
            trial.add(ERROR, "turn", "SQL rejected by the validator, yet executed.", n)
        if "pending_feedback" in t:
            diff(trial, ERROR, "turn", "pending_feedback vs validation.feedback", t["pending_feedback"],
                 v.get("feedback"), n)
    elif manual:
        if t.get("compiled") is not None:
            diff(trial, ERROR, "turn", "evaluation_source (manual execution)", t.get("evaluation_source"),
                 "operator", n)
    else:
        if ex is None:
            if complete or s["phase"] not in {"EXECUTE"}:
                trial.add(ERROR, "turn", "SQL accepted, but no execution result (execution).", n)
            return
        status = ex.get("status")
        if status in PAUSED_DB:
            if not (is_last and s["phase"] in {"DB_PAUSED", "EXECUTE"}):
                trial.add(ERROR, "turn", f"Execution {status} left in a turn that moved on.", n)
            return
        diff(trial, ERROR, "turn", "executed", t.get("executed"), True, n)
        diff(trial, ERROR, "turn", "compiled vs execution.status", t.get("compiled"), status == "ok", n)
        diff(trial, ERROR, "turn", "evaluation_source after execution", t.get("evaluation_source"), "database", n)
        if status == "db_error":
            diff(trial, ERROR, "turn", "error_type after a database error", t.get("error_type"), "syntactic", n)
            if "pending_feedback" in t:
                diff(trial, ERROR, "turn", "pending_feedback vs execution.error", t["pending_feedback"],
                     ex.get("error"), n)
        elif status != "ok":
            trial.add(ERROR, "turn", f"Unknown execution status {status}.", n)
    if t.get("compiled") is True:
        rm = t.get("result_matches")
        if rm is None:
            if complete:
                trial.add(ERROR, "turn", "SQL compiled, but no result evaluation (result_matches).", n)
        else:
            diff(trial, ERROR, "turn", "error_type vs result_matches", t.get("error_type"),
                 None if rm else "semantic", n)
            check_evaluation_source(trial, t, n)
    elif t.get("result_matches") is not None:
        trial.add(ERROR, "turn", "Result evaluation (result_matches) for non-compilable SQL.", n)
    if t.get("result_matches") is True and not is_last:
        trial.add(ERROR, "turn", "Result matched, but the trial continued.", n)
    if complete:
        diff(trial, ERROR, "turn", "counted", t.get("counted"), True, n)
    if not is_last or s["phase"] in {"GENERATE", "REQUESTING", "API_PAUSED"}:
        if "feedback" not in t:
            trial.add(ERROR, "turn", "Turn without feedback, yet another turn follows it.", n)
    elif "feedback" in t and s["phase"] == "FINISHED":
        trial.add(ERROR, "turn", "Last turn of a finished trial has feedback.", n)
    if "feedback" in t:
        if "pending_feedback" in t:
            diff(trial, ERROR, "turn", "feedback vs pending_feedback", t["feedback"], t["pending_feedback"], n)
            diff(trial, ERROR, "turn", "feedback_source", t.get("feedback_source"), t.get("evaluation_source"), n)
        else:
            diff(trial, ERROR, "turn", "feedback_source (operator feedback)", t.get("feedback_source"), "operator", n)


def check_evaluation_source(trial, t, n):
    c = t.get("comparison")
    src = t.get("result_evaluation_source")
    if src is None:
        trial.add(INFO, "legacy", "Missing result_evaluation_source (older format).", n)
        return
    if c is None:
        diff(trial, ERROR, "turn", "result_evaluation_source without a comparison", src, "operator", n)
    elif c.get("compared_at"):
        # Comparison added after the operator's verdict (logs_add_comparison.py): the verdict stays the operator's.
        diff(trial, ERROR, "turn", "result_evaluation_source with a comparison added later", src, "operator", n)
        if c.get("match") and not t.get("result_matches"):
            trial.add(WARN, "comparison", "The comparison added later matches the expected result, but the operator "
                                          "judged the result a mismatch.", n)
        elif not c.get("match") and t.get("result_matches"):
            trial.add(INFO, "operator_override", "Operator accepted the result as correct despite a mismatch with "
                                                 f"the expected results ({c.get('reason')}).", n)
    elif c.get("match"):
        diff(trial, ERROR, "turn", "result_evaluation_source when matching the expected result", src, "expected_result", n)
        diff(trial, ERROR, "turn", "result_matches when matching the expected result", t.get("result_matches"), True, n)
    else:
        diff(trial, ERROR, "turn", "result_evaluation_source after a mismatch", src, "operator_after_mismatch", n)
        if t.get("result_matches"):
            trial.add(INFO, "operator_override", "Operator accepted the result as correct despite a mismatch with "
                                                 f"the expected results ({c.get('reason')}).", n)


def check_messages(trial, s):
    msgs, turns = s["messages"], s["turns"]
    expected = []
    for t in turns:
        expected.append(("assistant", t.get("response")))
        if "feedback" in t:
            expected.append(("user", t["feedback"]))
    if not msgs or msgs[0].get("role") != "user":
        trial.add(ERROR, "messages", "messages[0] is not the user prompt.")
        return
    actual = [(m.get("role"), m.get("content")) for m in msgs[1:]]
    if len(actual) != len(expected):
        trial.add(ERROR, "messages", f"messages has {len(msgs)} entries, the turns imply {len(expected) + 1} - "
                                     "conversation history does not match the turns (rollback?).")
    for i, (a, e) in enumerate(zip(actual, expected), 1):
        if a != e:
            trial.add(ERROR, "messages", f"messages[{i}] ({a[0]}) does not match the turns: {short(a[1])} ≠ {short(e[1])}")
            break


def check_repeated(trial, s):
    turns = s["turns"]
    if not any("repeated_sql" in t for t in turns) and trial.summary is not None \
            and "repeated_sql_turns" not in trial.summary:
        return  # trial predates repeat detection
    for i, t in enumerate(turns):
        if "validation" not in t:
            continue
        try:
            repeated = find_repeated_sql(t.get("sql"), turns[:i], s["dialect"])
        except Exception as exc:  # sqlglot may change
            trial.add(WARN, "repeated_sql", f"Failed to check for repeated SQL: {exc}", t["number"])
            continue
        diff(trial, WARN, "repeated_sql", "repeated_sql recorded vs recomputed", t.get("repeated_sql"),
             repeated, t["number"])


def check_revalidate(trial):
    s = trial.state
    for t in s["turns"]:
        v = t.get("validation")
        if v is None:
            continue
        gate = validate(t["response"], s["dialect"])
        if (gate.ok, gate.code, gate.sql) != (v.get("ok"), v.get("code"), v.get("sql")):
            trial.add(WARN, "revalidate", f"Current validator gives a different result: {gate.code} (ok={gate.ok}) "
                                          f"instead of {v.get('code')} (ok={v.get('ok')}).", t["number"])


# ---------------------------------------------------------------- expected results and result files

def gold_entries(state):
    if state.get("expected_results"):
        return state["expected_results"]
    if state.get("expected_result"):
        return [{"path": state["expected_result"], "sha256": state.get("expected_result_sha256")}]
    return []


def resolve_gold(path):
    p = Path(path)
    if p.exists():
        return p
    local = ROOT / "tasks_results" / p.name
    return local if local.exists() else None


class GoldCache:
    def __init__(self):
        self.sha: dict[Path, str] = {}
        self.cmp: dict[tuple, dict] = {}

    def file_sha(self, path):
        if path not in self.sha:
            self.sha[path] = file_sha256(path)
        return self.sha[path]

    def compare(self, result, gold):
        key = (result, gold)
        if key not in self.cmp:
            self.cmp[key] = compare(result, gold).to_dict()
        return self.cmp[key]


def check_golds(trial, cache):
    """Return {expected-result file name: (path, unchanged?)}."""
    golds = {}
    for g in gold_entries(trial.state):
        name = Path(g["path"]).name
        path = resolve_gold(g["path"])
        if path is None:
            trial.add(ERROR, "gold_missing", f"Missing expected-result file {name} ({g['path']}).")
            continue
        unchanged = g.get("sha256") is None or cache.file_sha(path) == g["sha256"]
        if not unchanged:
            trial.add(WARN, "gold_changed", f"Expected result {name} has changed since the trial (different SHA-256) - "
                                            "the trial's comparisons refer to the previous version of the file.")
        golds[name] = (path, unchanged)
    return golds


def scan_result_file(path):
    with path.open(encoding="utf-8") as f:
        header = json.loads(f.readline())
        rows, preview = 0, []
        for line in f:
            if not line.strip():
                continue
            rows += 1
            if len(preview) < 100:
                preview.append(json.loads(line))
    return header.get("columns"), rows, preview


def last_events(trial, kind, turn):
    return [e for e in trial.events if e["event"] == kind and e.get("turn") == turn]


def check_results(trial, golds, cache):
    s = trial.state
    turns = {t.get("number"): t for t in s["turns"]}
    moved = False
    for t in s["turns"]:
        ex = t.get("execution")
        n = t["number"]
        if not ex or ex.get("status") != "ok":
            continue
        expected_name = f"result-{n:02}.jsonl"
        recorded = ex.get("result_file")
        if not recorded:
            trial.add(ERROR, "result_file", "Execution ok without a result_file path.", n)
            continue
        recorded = Path(recorded)
        diff(trial, ERROR, "result_file", "Result file name", recorded.name, expected_name, n)
        if recorded.parent != trial.folder.resolve():
            moved = True
        path = trial.folder / expected_name
        if not path.exists():
            trial.add(ERROR, "result_file", f"Missing file {expected_name} for an ok execution.", n)
            continue
        try:
            columns, rows, preview = scan_result_file(path)
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError) as exc:
            trial.add(ERROR, "result_file", f"{expected_name} is corrupted: {exc}", n)
            continue
        diff(trial, ERROR, "result_file", f"Columns in {expected_name} vs execution.columns", columns,
             ex.get("columns"), n)
        diff(trial, ERROR, "result_file", f"Row count in {expected_name} vs execution.row_count", rows,
             ex.get("row_count"), n)
        stored_preview = ex.get("preview") or []
        diff(trial, ERROR, "result_file", f"Preview in state.json vs first rows of {expected_name}",
             stored_preview, preview[:len(stored_preview)], n)
        finished = last_events(trial, "sql_execution_finished", n)
        started = last_events(trial, "sql_execution_started", n)
        if finished and started:
            lo, hi = parse_ts(started[-1].get("timestamp")), parse_ts(finished[-1].get("timestamp"))
            mtime = datetime.fromtimestamp(path.stat().st_mtime).astimezone()
            tol = timedelta(seconds=MTIME_TOLERANCE)
            if lo and hi and not (lo - tol <= mtime <= hi + tol):
                trial.add(WARN, "result_mtime", f"{expected_name} written at {mtime.isoformat(timespec='seconds')}, "
                                                f"outside the last execution ({lo.isoformat(timespec='seconds')} – "
                                                f"{hi.isoformat(timespec='seconds')}) - file from another execution "
                                                "or copied without preserving the timestamp.", n)
        check_comparison(trial, t, path, golds, cache)
    if moved:
        trial.add(INFO, "moved", "result_file paths point to another directory (trial moved/copied).")
    for path in trial.folder.glob("result-*.jsonl"):
        m = RESULT_FILE.match(path.name)
        if not m:
            continue
        n = int(m[1])
        t = turns.get(n)
        if t is None:
            trial.add(WARN, "orphan_result", f"{path.name}: no turn {n} in state.json - leftover from a "
                                             "rolled-back turn.")
        elif (t.get("execution") or {}).get("status") != "ok":
            trial.add(WARN, "orphan_result", f"{path.name}: turn {n} has no successful execution in state.json - "
                                             "leftover from an earlier execution/rollback.", n)


def check_comparison(trial, t, path, golds, cache):
    n = t["number"]
    c = t.get("comparison")
    phase_done = t.get("result_matches") is not None
    if not golds:
        if c is not None:
            trial.add(ERROR, "comparison", "Comparison with an expected result, although the trial has none.", n)
        return
    if c is None:
        if phase_done and gold_entries(trial.state):
            trial.add(ERROR, "comparison", "Missing comparison with the expected result for executed SQL.", n)
        return
    ex = t["execution"]
    diff(trial, ERROR, "comparison", "comparison.actual_rows vs execution.row_count", c.get("actual_rows"),
         ex.get("row_count"), n)
    diff(trial, ERROR, "comparison", "comparison.actual_columns vs execution.columns", c.get("actual_columns"),
         ex.get("columns"), n)
    names = list(golds)
    listed = t.get("comparisons")
    if listed is not None:
        files = [x.get("expected_file") for x in listed]
        if c.get("match"):
            if not listed or listed[-1].get("expected_file") != c.get("expected_file") or not listed[-1]["match"]:
                trial.add(ERROR, "comparison", "The matching expected result is not the last one checked.", n)
            if any(x["match"] for x in listed[:-1]):
                trial.add(ERROR, "comparison", "Checking did not stop at the first matching expected result.", n)
            expected_files = names[:len(listed)]
        else:
            expected_files = names
            if c.get("expected_file") not in files:
                trial.add(ERROR, "comparison", "The closest expected result is not among those checked.", n)
        diff(trial, ERROR, "comparison", "Checked expected results (order)", files, expected_files, n)
    else:
        listed = [{"expected_file": c.get("expected_file", names[0]), "match": c.get("match"),
                   "reason": c.get("reason")}]
    # Re-compare result-NN with the expected-result files.
    for entry in listed:
        name = entry.get("expected_file") or names[0]
        if name not in golds:
            trial.add(ERROR, "comparison", f"Expected result {name} is not in the trial's list of expected results.", n)
            continue
        gold_path, unchanged = golds[name]
        level = ERROR if unchanged else WARN
        try:
            fresh = cache.compare(path, gold_path)
        except Exception as exc:
            trial.add(ERROR, "comparison", f"Failed to compare with {name}: {exc}", n)
            continue
        suffix = "" if unchanged else " (expected result changed since the trial)"
        diff(trial, level, "recompare", f"Comparison outcome with {name}{suffix}", entry.get("match"), fresh["match"], n)
        diff(trial, level, "recompare", f"Comparison reason with {name}{suffix}", entry.get("reason"), fresh["reason"], n)
        if name == c.get("expected_file"):
            stored = {k: v for k, v in c.items() if k not in ("expected_file", "compared_at")}
            for key in sorted(set(stored) | set(fresh)):
                if key not in ("match", "reason") and stored.get(key) != fresh.get(key):
                    diff(trial, level, "recompare", f"comparison.{key} vs re-comparison with {name}{suffix}",
                         stored.get(key), fresh.get(key), n)


# ---------------------------------------------------------------- events.jsonl

def check_events(trial):
    s, events = trial.state, trial.events
    if not events:
        trial.add(ERROR, "events", "events.jsonl is empty.")
        return
    prev = None
    for e in events:
        ts = parse_ts(e.get("timestamp"))
        if ts is None:
            trial.add(ERROR, "events", f"Event {e['event']} without a valid timestamp.", e.get("turn"))
        elif prev and ts < prev:
            trial.add(WARN, "events_order", f"Event {e['event']} has an earlier time than the previous one "
                                            "(manually reordered?).", e.get("turn"))
        prev = ts or prev
        if e["event"] not in TRIAL_EVENTS and e["event"] not in TURN_EVENTS:
            trial.add(WARN, "events", f"Unknown event type {e['event']}.", e.get("turn"))

    started = [e for e in events if e["event"] == "trial_started"]
    if len(started) != 1:
        trial.add(ERROR, "trial_started", f"{len(started)} trial_started events (expected 1).")
    if started:
        e = started[0]
        if e["_index"] != 0:
            trial.add(ERROR, "trial_started", "trial_started is not the first event.")
        for field, key in (("trial_id", "trial_id"), ("model", "model_name"), ("task", "task_name"),
                           ("repetition", "repetition"), ("seed", "seed"), ("sampling", "sampling")):
            if field in e:
                diff(trial, ERROR, "trial_started", f"trial_started.{field} vs state.{key}", e[field], s.get(key))
    gw = [e for e in events if e["event"] == "generation_warnings"]
    if s.get("generation_warnings"):
        if not gw:
            trial.add(ERROR, "events", "Missing generation_warnings event, although state has warnings.")
        else:
            diff(trial, ERROR, "events", "generation_warnings vs state", gw[-1].get("warnings"),
                 s["generation_warnings"])
    elif gw:
        trial.add(ERROR, "events", "generation_warnings event present, although state has no warnings.")

    turns = s["turns"]
    by_key = defaultdict(list)
    for e in events:
        if e["event"] in TURN_EVENTS:
            by_key[(e.get("turn"), e["event"])].append(e)
    stale = sorted({e.get("turn") for e in events if e["event"] in TURN_EVENTS
                    and (not isinstance(e.get("turn"), int) or not 1 <= e["turn"] <= len(turns))}, key=str)
    if stale:
        trial.add(WARN, "events_stale_turn", f"Events for turns {stale} that are not in state.json "
                                             f"(state has {len(turns)} turns) - leftover from a rollback.")

    present_kinds = {e["event"] for e in events}
    errors = {"syntactic": 0, "semantic": 0}
    last_order = -1
    for i, t in enumerate(turns):
        n, is_last = t["number"], i == len(turns) - 1
        if t.get("counted") and t.get("error_type") in errors:
            errors[t["error_type"]] += 1
        expected = expected_turn_events(s, t, is_last, errors)
        for kind in TURN_EVENTS:
            got = by_key.get((n, kind), [])
            want = expected.get(kind)
            if want is None:
                if got:
                    trial.add(ERROR, "event_unexpected", f"Event {kind} not justified by the turn's state "
                                                         f"({short(strip(got[-1]))}).", n)
                continue
            if not got:
                if kind not in present_kinds:
                    trial.add(INFO, "legacy", f"No {kind} events in the whole trial (older program version).")
                    present_kinds.add(kind)  # report once
                elif kind in present_kinds and all(e.get("turn", 0) > n for e in events if e["event"] == kind):
                    trial.add(INFO, "legacy", f"Missing {kind} before the first such event (program "
                                              "updated during the trial).", n)
                else:
                    trial.add(ERROR, "event_missing", f"Missing event {kind}.", n)
                continue
            dupes = got
            if kind == "sql_execution_finished":
                dupes = [e for e in got if e.get("execution_status") not in PAUSED_DB]
            elif kind == "sql_execution_started":
                retried = [e for e in by_key.get((n, "sql_execution_finished"), [])
                           if e.get("execution_status") in PAUSED_DB]
                dupes = got[len(retried):]
            if len(dupes) > 1:
                trial.add(WARN, "event_duplicate", f"{len(dupes)} {kind} events - trace of rolling back and repeating "
                                                   "the turn; comparing the last one.", n)
            last = got[-1]
            for field, value in want.items():
                if field not in last:
                    continue  # field added in a later program version
                diff(trial, ERROR, "event_mismatch", f"{kind}.{field} vs state.json", last[field], value, n)
            if last["_index"] < last_order:
                trial.add(WARN, "events_order", f"{kind} written before events of an earlier stage.", n)
            last_order = max(last_order, last["_index"])


def strip(e):
    return {k: v for k, v in e.items() if k not in ("_index", "timestamp")}


def expected_turn_events(s, t, is_last, errors):
    """Event type -> expected fields for the turn in its current state (None: the event should not exist)."""
    want = {"response": {"response": t.get("response"), "usage": t.get("usage")}}
    if t.get("repeated_sql"):
        want["sql_repeated"] = {"same_as_turn": t["repeated_sql"].get("turn"),
                                "repeat_kind": t["repeated_sql"].get("kind")}
    v = t.get("validation")
    if v is not None:
        want["sql_validation"] = {"validation_code": v.get("code"), "accepted": v.get("ok"), "sql": t.get("sql"),
                                  "sql_sha256": sha(t["sql"]) if t.get("sql") is not None else None}
    ex = t.get("execution")
    if ex is not None:
        want["sql_execution_started"] = {"sql": t.get("sql"), "sql_sha256": sha(t.get("sql") or "")}
        want["sql_execution_finished"] = {"sql_sha256": sha(t.get("sql") or ""), "execution_status": ex.get("status"),
                                          "error_code": ex.get("error_code"), "error": ex.get("error"),
                                          "row_count": ex.get("row_count"), "result_file": ex.get("result_file")}
    c = t.get("comparison")
    if c is not None:
        want["result_comparison"] = {"match": c.get("match"), "reason": c.get("reason"),
                                     "expected_file": c.get("expected_file"),
                                     "expected_rows": c.get("expected_rows"), "actual_rows": c.get("actual_rows"),
                                     "column_mapping": c.get("column_mapping")}
        if t.get("comparisons") is not None:
            want["result_comparison"]["expected_files_checked"] = len(t["comparisons"])
    if t.get("counted"):
        status = s["status"] if is_last else "running"
        want["evaluation"] = {"compiled": t.get("compiled"), "result_matches": t.get("result_matches"),
                              "error_type": t.get("error_type"), "errors": dict(errors), "status": status}
    if "feedback" in t:
        want["feedback"] = {"content": t["feedback"], "source": t.get("feedback_source")}
    return want


# ---------------------------------------------------------------- summary.json

def check_summary(trial, store):
    expected = store.summary(trial.state)
    actual = trial.summary
    for key in expected:
        if key not in actual:
            trial.add(INFO, "legacy", f"summary.json without field {key} (older format).")
        else:
            diff(trial, ERROR, "summary", f"summary.{key} vs recomputed from state.json", actual[key], expected[key])
    extra = set(actual) - set(expected)
    if extra - {"expected_result"}:
        trial.add(WARN, "summary", f"summary.json has unknown fields: {', '.join(sorted(extra))}.")


class SummaryStore(Store):
    """Store.summary without writing to the trial directory: returns a dict."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        super().__init__(self.tmp.name)

    def summary(self, state):
        super().summary(state)
        return json.loads((self.folder / "summary.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- currency of expected results and tasks

class CurrentTasks:
    def __init__(self, tasks_file):
        self.tasks_file = tasks_file
        self.cache = {}
        try:
            self.names = set(load_json(tasks_file))
        except (OSError, ValueError):
            self.names = set()

    def get(self, name):
        if name not in self.cache:
            try:
                self.cache[name] = load_task(self.tasks_file, name) if name in self.names else None
            except (OSError, ValueError) as exc:
                self.cache[name] = exc
        return self.cache[name]


def check_current(trial, current, cache):
    s = trial.state
    task = current.get(s["task_name"])
    if task is None:
        trial.add(WARN, "current_task", f"Task {s['task_name']} is not in the current tasks.json.")
        return
    if isinstance(task, Exception):
        trial.add(WARN, "current_task", f"Cannot load the current task: {task}")
        return
    task_hash = sha(task["system_prompt"] + "\n" + task["prompt"])
    if s.get("task_hash") and s["task_hash"] != task_hash:
        trial.add(WARN, "current_task_hash", "task_hash differs from the current tasks.json (prompt, "
                                             "template or DDL changed since the trial).")
    if s["messages"] and s["messages"][0].get("content") != task["prompt"]:
        trial.add(WARN, "current_task_hash", "First message differs from the current task text.")
    current_golds = task.get("expected_results", [])
    recorded = {(Path(g["path"]).name, g.get("sha256")) for g in gold_entries(s)}
    now = {(Path(g["path"]).name, g["sha256"]) for g in current_golds}
    if recorded == now:
        return
    trial.add(INFO, "current_golds", "Set of expected results differs from the current one: in the trial "
                                     f"{sorted(n for n, _ in recorded)}, now {sorted(n for n, _ in now)} "
                                     "(or changed files).")
    for t in s["turns"]:
        ex = t.get("execution") or {}
        path = trial.folder / f"result-{t['number']:02}.jsonl"
        if ex.get("status") != "ok" or t.get("result_matches") is None or not path.exists():
            continue
        matched = None
        for g in current_golds:
            try:
                if cache.compare(path, Path(g["path"]))["match"]:
                    matched = Path(g["path"]).name
                    break
            except Exception:
                continue
        n = t["number"]
        if matched and t["result_matches"] is False:
            trial.add(WARN, "current_reeval", f"Result matches the current expected result {matched}, but the trial judged "
                                              "it a mismatch - the trial outcome may need re-evaluation.", n)
        elif not matched and t["result_matches"] and t.get("result_evaluation_source") == "expected_result":
            trial.add(WARN, "current_reeval", "Result judged as matching an expected result, but it matches none "
                                              "of the current expected results.", n)


# ---------------------------------------------------------------- run

def verify_trial(folder, args, cache, summary_store, current):
    trial = Trial(folder)
    check_files(trial)
    trial.state = read_json_file(trial, "state.json")
    trial.summary = read_json_file(trial, "summary.json")
    trial.events = read_events(trial)
    if trial.state is None:
        return trial
    check_dir_name(trial)
    check_state(trial)
    if any(k not in trial.state for k in ("turns", "errors", "messages", "status", "phase")):
        return trial
    golds = check_golds(trial, cache)
    check_results(trial, golds, cache)
    if (trial.folder / "events.jsonl").exists():
        check_events(trial)
    if trial.summary is not None:
        try:
            check_summary(trial, summary_store)
        except (KeyError, TypeError) as exc:
            trial.add(ERROR, "summary", f"Cannot recompute the summary: {exc!r}")
    if args.revalidate:
        check_revalidate(trial)
    if current is not None:
        check_current(trial, current, cache)
    return trial


def cross_checks(trials):
    issues = []
    by_id = defaultdict(list)
    groups = defaultdict(list)
    for t in trials:
        if t.state is None:
            continue
        by_id[t.state.get("trial_id")].append(t)
        groups[(t.state.get("model_name"), t.state.get("task_name"))].append(t)
    for trial_id, ts in by_id.items():
        if len(ts) > 1:
            issues.append(Issue(ERROR, "duplicate_trial_id", f"trial_id {trial_id} in {len(ts)} directories: "
                                + ", ".join(str(t.folder) for t in ts)))
    by_model = defaultdict(list)
    by_task = defaultdict(list)
    for (model, task), ts in sorted(groups.items(), key=lambda kv: tuple(map(str, kv[0]))):
        by_model[model] += ts
        by_task[task] += ts
        reps = Counter((t.folder.parent, t.state.get("repetition")) for t in ts)
        for (parent, rep), count in sorted(reps.items(), key=str):
            if count > 1:
                dirs = [t.name for t in ts if t.folder.parent == parent and t.state.get("repetition") == rep]
                issues.append(Issue(WARN, "duplicate_repetition", f"{model} / {task}: repetition r{rep} occurs "
                                    f"{count} times in {parent.name}/: " + ", ".join(dirs)))
        for key, label in (("max_corrections", "max_corrections"), ("sampling", "sampling"),
                           ("manual_db", "manual_db")):
            values = Counter(json.dumps(t.state.get(key), sort_keys=True) for t in ts)
            if len(values) > 1:
                issues.append(Issue(WARN, "inconsistent_setup", f"{model} / {task}: differing {label}: "
                                    + ", ".join(f"{v} ×{c}" for v, c in values.items())))
    for model, ts in sorted(by_model.items(), key=lambda kv: str(kv[0])):
        ids = Counter((t.state.get("model_config") or {}).get("model_id") for t in ts)
        if len(ids) > 1:
            issues.append(Issue(WARN, "inconsistent_model", f"{model}: trials with differing model_id: "
                                + ", ".join(f"{k} ×{c}" for k, c in ids.most_common())))
    for task, ts in sorted(by_task.items(), key=lambda kv: str(kv[0])):
        hashes = Counter(t.state.get("task_hash") for t in ts)
        if len(hashes) > 1:
            issues.append(Issue(WARN, "inconsistent_task", f"{task}: {len(hashes)} different task_hash values (prompt/DDL "
                                "changed during the study): " + ", ".join(f"{str(k)[:10]} ×{c}"
                                                                           for k, c in hashes.most_common())))
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("logs_dirs", nargs="*", default=[REPO / "logs"], type=Path)
    parser.add_argument("-m", "--model", nargs="+", default=[], help="only these models")
    parser.add_argument("-t", "--task", nargs="+", default=[], help="only these tasks (M1 = both variants)")
    parser.add_argument("--level", choices=LEVELS, default="warn", help="lowest level to print (default warn)")
    parser.add_argument("--revalidate", action="store_true",
                        help="re-validate responses with the current validator and report differences")
    parser.add_argument("--no-current", action="store_true",
                        help="skip the comparison with the current tasks.json and current expected results")
    parser.add_argument("--tasks-file", type=Path, default=ROOT / "tasks.json")
    parser.add_argument("-o", "--output", type=Path, help="write the full report (all levels) to a JSON file")
    args = parser.parse_args()
    min_level = LEVELS[args.level]
    task_filters = [normalize_task_filter(t) for t in args.task]

    folders = []
    for logs_dir in args.logs_dirs:
        if not logs_dir.is_dir():
            print(f"Directory not found: {logs_dir}", file=sys.stderr)
            return 2
        folders += sorted(p for p in logs_dir.iterdir() if p.is_dir() and p.name != EXCLUDED_DIR)

    cache, summary_store = GoldCache(), SummaryStore()
    current = None if args.no_current else CurrentTasks(args.tasks_file)
    trials = []
    for folder in folders:
        m = DIR_NAME.match(folder.name)
        if m and (args.model and m["model"] not in args.model
                  or task_filters and not task_matches(m["task"], task_filters)):
            continue
        trial = verify_trial(folder, args, cache, summary_store, current)
        s = trial.state or {}
        if (args.model and s.get("model_name") not in args.model
                or task_filters and not task_matches(s.get("task_name") or "", task_filters)):
            continue
        trials.append(trial)
    global_issues = cross_checks(trials)

    totals = Counter()
    codes = Counter()
    shown = 0
    for trial in trials:
        for i in trial.issues:
            totals[i.level] += 1
            codes[(i.level, i.code)] += 1
        visible = sorted((i for i in trial.issues if i.level >= min_level), key=lambda i: (-i.level, i.turn or 0))
        if not visible:
            continue
        shown += 1
        print(f"\n{trial.folder}")
        for i in visible:
            turn = f" [turn {i.turn}]" if i.turn else ""
            print(f"  {LEVEL_NAMES[i.level]:5} {i.code}{turn}: {i.message}")
    visible_global = [i for i in global_issues if i.level >= min_level]
    for i in global_issues:
        totals[i.level] += 1
        codes[(i.level, i.code)] += 1
    if visible_global:
        print("\n=== Across trials ===")
        for i in sorted(visible_global, key=lambda i: -i.level):
            print(f"  {LEVEL_NAMES[i.level]:5} {i.code}: {i.message}")

    clean = sum(not any(i.level >= WARN for i in t.issues) for t in trials)
    print(f"\n=== Summary: {len(trials)} trials, without errors or warnings: {clean}, "
          f"with problems (≥ {args.level}): {shown} ===")
    print(f"ERROR: {totals[ERROR]}  WARN: {totals[WARN]}  INFO: {totals[INFO]}")
    for (level, code), count in sorted(codes.items(), key=lambda kv: (-kv[0][0], -kv[1])):
        print(f"  {LEVEL_NAMES[level]:5} {code:24} {count}")

    if args.output:
        report = {"trials": [{"dir": str(t.folder), "issues": [i.as_dict() for i in t.issues]} for t in trials],
                  "cross_trial": [i.as_dict() for i in global_issues],
                  "totals": {LEVEL_NAMES[k]: v for k, v in totals.items()}}
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Report saved: {args.output}")
    return 1 if totals[ERROR] else 0


if __name__ == "__main__":
    sys.exit(main())
