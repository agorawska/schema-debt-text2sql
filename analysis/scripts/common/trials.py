"""Load the trials with the error families and feedback contexts of every turn."""
import csv
import functools
import json
import re
import sys
from dataclasses import dataclass

from common import names
from common.names import DATA, GROUP_OF, HARNESS, LOGS

sys.path.insert(0, str(HARNESS))
from sqlstudy.trial_dirs import trial_dirs  # noqa: E402

NAME = re.compile(r"badanie_([A-Z]\d)_(low|high)_(.+?)_r(\d+)_")


@dataclass
class Trial:
    name: str           # directory name
    folder: object      # Path
    task: str           # E1
    variant: str        # low / high
    model: str          # identifier used in the logs
    rep: int
    group: str          # large API / self-deployed
    status: str
    turns: list         # turns of state.json
    families: list      # per turn: set of error families (empty for a correct result)
    contexts: list      # per turn: feedback contexts selected by the evaluator

    @property
    def solved(self):
        return correct(self.turns[-1])

    @property
    def first_solved(self):
        return correct(self.turns[0])

    @property
    def config(self):
        return self.task, self.variant

    @property
    def label(self):
        return f"{self.task}_{self.variant} {names.MODELS[self.model]} r{self.rep}"


def executed(turn):
    return turn.get("compiled") is True


def correct(turn):
    return executed(turn) and turn.get("result_matches") is True


def rejected(turn):
    """Rejected by the validator, so never sent to the database."""
    return turn.get("evaluation_source") == "validator"


def engine_error(turn):
    return not rejected(turn) and turn.get("compiled") is False


def sql_of(turn):
    return (turn.get("sql") or "").strip()


def resent_unchanged(turn, nxt):
    """True if an executed, incorrect query was resent unchanged (up to whitespace)."""
    if not executed(turn) or not executed(nxt) or correct(nxt):
        return False
    a, b = " ".join(sql_of(turn).split()), " ".join(sql_of(nxt).split())
    return bool(a) and a == b


@functools.cache
def feedback_repository():
    return json.loads((HARNESS / "feedback_repository.json").read_text(encoding="utf-8"))["contexts"]


@functools.cache
def context_family():
    """Feedback context -> error family."""
    with open(DATA / "context_families.csv", encoding="utf-8") as fh:
        return {r["context_id"]: r["family"] for r in csv.DictReader(fh)}


@functools.cache
def engine_family():
    """(source, code) of a rejected or failed query -> error family."""
    with open(DATA / "engine_families.csv", encoding="utf-8") as fh:
        return {(r["source"], r["code"]): r["family"] for r in csv.DictReader(fh)}


@functools.cache
def annotations():
    """(text, context, variant) of every feedback message, longest first, so that a short message does not match
    inside a longer one."""
    return sorted(((a, c["id"], int(k.rsplit("_", 1)[1])) for c in feedback_repository()
                   for k, a in c["annotations"].items()), key=lambda x: -len(x[0]))


def contexts_in(feedback):
    """(context, variant) of every message found in a feedback text."""
    found, text = [], feedback
    for a, cid, v in annotations():
        if a in text:
            found.append((cid, v))
            text = text.replace(a, "\0")
    return found


def classify(turn):
    """Error families and feedback contexts of a turn; no families if the result was accepted.

    Not executable: family from the validator's reason or the MySQL error code. Executed but incorrect: families of
    the contexts selected in the correction; `unlabeled` if no correction followed (semantic budget exhausted).
    """
    if rejected(turn):
        val = turn.get("validation") if isinstance(turn.get("validation"), dict) else {}
        code = val.get("code") or ""
        if code == "parser_error":
            code += ":sql" if re.search(r"\bselect\b", turn.get("response") or "", re.I) else ":no_sql"
        return {engine_family().get(("validator", code), names.GENERATION)}, []
    if turn.get("compiled") is False:
        code = str((turn.get("execution") or {}).get("error_code"))
        return {engine_family().get(("mysql", code), names.SYNTAX)}, []
    if executed(turn) and turn.get("result_matches") is False:
        if turn.get("feedback_source") != "operator" or not turn.get("feedback"):
            return {names.UNLABELED}, []
        cids = [c for c, _ in contexts_in(turn["feedback"])]
        return {context_family()[c] for c in cids} or {names.UNLABELED}, cids
    return set(), []


def read(folder):
    task, variant, model, rep = NAME.match(folder.name).groups()
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    labels = [classify(t) for t in state["turns"]]
    return Trial(folder.name, folder, task, variant, model, int(rep), GROUP_OF[model], state["status"], state["turns"],
                 [f for f, _ in labels], [c for _, c in labels])


@functools.cache
def _all_trials():
    return [read(d) for d in trial_dirs(LOGS) if NAME.match(d.name)]


def diagnostic():
    """The 576 trials of the tasks E1-H4."""
    return [t for t in _all_trials() if t.task[0] != "C"]


def control():
    """The 192 trials of the control queries C1-C4."""
    return [t for t in _all_trials() if t.task[0] == "C"]


def everything():
    return list(_all_trials())


def rows_by_model(trials, groups_first=True):
    """(label, trials) for the two model groups and every model, the usual rows of a result table."""
    rows = [(f"all {g}", [t for t in trials if t.group == g]) for g in names.GROUPS]
    models = [(names.MODELS[m], [t for t in trials if t.model == m]) for m in names.MODELS]
    return rows + models if groups_first else models + rows
