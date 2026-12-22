"""Did the next response follow a feedback context? The definition of correction uptake used in the paper."""
from dataclasses import dataclass

from common.names import UNLABELED
from common.trials import correct, executed, resent_unchanged

TAKEN_UP = "taken up"                       # solved, or a changed query executed and the context was not needed again
NEEDED_AGAIN = "same context needed again"  # the query executed, but the same context was selected again
UNCHANGED = "query resent unchanged"        # the incorrect query was resent, and other contexts were selected
NOT_EXECUTED = "next query not executable"  # validator or engine error
UNDETERMINED = "cannot be determined"       # the next response was the last, uncorrected one (excluded from shares)
OUTCOMES = [TAKEN_UP, NEEDED_AGAIN, UNCHANGED, NOT_EXECUTED]


@dataclass
class Use:
    trial: object
    turn: int      # index of the corrected turn
    context: str
    outcome: str


def outcome(trial, i, context):
    turn, nxt = trial.turns[i], trial.turns[i + 1]
    if correct(nxt):
        return TAKEN_UP
    if not executed(nxt):
        return NOT_EXECUTED
    if trial.families[i + 1] == {UNLABELED}:
        return UNDETERMINED
    if context in trial.contexts[i + 1]:
        return NEEDED_AGAIN
    return UNCHANGED if resent_unchanged(turn, nxt) else TAKEN_UP


def uses(trials):
    """One entry per context of every correction."""
    return [Use(t, i, c, outcome(t, i, c)) for t in trials for i, cids in enumerate(t.contexts) for c in cids]


def determined(found):
    return [u for u in found if u.outcome != UNDETERMINED]
