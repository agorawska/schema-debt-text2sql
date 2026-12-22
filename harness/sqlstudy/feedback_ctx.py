"""Compose operator feedback from repository contexts (feedback_repository.json).

Study rotation rule: on the first use of a context in a trial the annotation variant = the repetition number;
each further use of the same context in that trial takes the next variant (wrapping around).
Annotations are joined with a single space, in the given order, as in manually typed feedback.
"""
import json
import re


def load_repository(path):
    contexts = json.loads(open(path, encoding="utf-8").read())["contexts"]
    return {c["id"]: c for c in contexts}


def _norm(text):
    return re.sub(r"\s+", " ", text or "").strip().lower()


def contexts_in(text, repo):
    """IDs of contexts whose annotation appears in the feedback text."""
    text = _norm(text)
    return [cid for cid, c in repo.items() if any(_norm(a) in text for a in c["annotations"].values())]


def prior_uses(state, repo):
    """How many times each context has already been used in this trial's operator feedback."""
    uses = {}
    for turn in state["turns"]:
        if turn.get("feedback_source") == "operator" and turn.get("feedback"):
            for cid in contexts_in(turn["feedback"], repo):
                uses[cid] = uses.get(cid, 0) + 1
    return uses


def compose(state, ctx_ids, repo):
    """Return (feedback text, [(context, variant number), ...])."""
    if not ctx_ids:
        raise ValueError("Give at least one context.")
    unknown = [c for c in ctx_ids if c not in repo]
    if unknown:
        raise ValueError(f"Unknown contexts: {', '.join(unknown)}")
    if len(set(ctx_ids)) != len(ctx_ids):
        raise ValueError("A context was given more than once.")
    withdrawn = [c for c in ctx_ids if not repo[c]["annotations"]]
    if withdrawn:
        raise ValueError(f"Withdrawn contexts (no active annotations): {', '.join(withdrawn)}")
    uses, rep = prior_uses(state, repo), int(state["repetition"])
    parts, chosen = [], []
    for cid in ctx_ids:
        keys = sorted(repo[cid]["annotations"], key=lambda k: int(k.rsplit("_", 1)[1]))
        variant = (rep - 1 + uses.get(cid, 0)) % len(keys) + 1
        parts.append(repo[cid]["annotations"][keys[variant - 1]].strip())
        chosen.append((cid, variant))
    return " ".join(parts), chosen


def check_ready(state):
    """Check that the trial is waiting for operator feedback (not for an engine message)."""
    if state.get("status") != "running" or state.get("phase") != "FEEDBACK":
        raise ValueError(f"The trial is not waiting for feedback (status={state.get('status')}, phase={state.get('phase')}).")
    if "pending_feedback" in state["turns"][-1]:
        raise ValueError("This turn has an automatic engine message; contexts are not given.")
