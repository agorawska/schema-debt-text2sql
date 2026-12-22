"""Rewind a trial to a chosen turn so that it can be continued with --resume.

Usage:
    python tools/logs/maintenance/logs_rewind.py TRIAL_DIR --turn N [--to feedback|review|validate] [--apply]
                          [--backup-dir logs_excluded]

Modes:
  --to feedback (default) - state before the feedback of turn N: turn N stays evaluated and counted in the
                budget; only its feedback and everything after it is removed. After --resume the operator
                enters new feedback. Use for: wrong, incomplete or misleading context, CTX-014 instead
                of the text.
  --to review   - state before the review of turn N: the response, SQL execution and gold-file comparison
                stay; the verdict, budget charge and feedback of turn N and everything after are removed.
                After --resume the operator reviews the result again. Use for: a result wrongly accepted
                or rejected.
  --to validate - state right after the response of turn N was generated: the response stays; its validation,
                execution, verdict, budget charge and feedback and everything after are removed. After --resume
                the current validator checks the response again. Use for: a validator rule changed after the run.

Without --apply the script only shows what it would change. With --apply it first copies the whole trial
directory to --backup-dir (default logs_excluded/, under the same name), then:
  state.json   - trims turns and messages, recomputes errors, sets status=running and phase FEEDBACK/REVIEW/VALIDATE;
  events.jsonl - removes events of the rewound turns and stages (written back as valid JSONL);
  result-NN    - moves result files of turns after N (with validate: from N) into the copy;
  summary.json - regenerates it the same way the study program does.

Seed, sampling, model and gold files stay unchanged, so --resume continues the same trial.
The script records nothing about the rewind in the trial: after resuming it looks like an ordinary trial.
The only trace is the copy in --backup-dir (and the event timestamps before and after the rewind).

Examples:
    python tools/logs/maintenance/logs_rewind.py logs/badanie_M1_low_bielik_r1_... --turn 2
    python tools/logs/maintenance/logs_rewind.py logs/badanie_M2_high_pllum_r2_... --turn 2 --to review --apply
    uv run python harness/main.py --resume logs/badanie_M2_high_pllum_r2_...
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "harness"))

from sqlstudy.store import Store

ROOT = Path(__file__).resolve().parents[3]  # repository root

# Events a turn produces after the review (review) and after the evaluation (feedback).
AFTER_REVIEW = {"evaluation", "feedback"}
AFTER_DECIDE = {"feedback"}
# Mode validate keeps only the generated response of turn N; everything from its validation on is removed.
KEEP_AT_VALIDATE = {"response"}
# Turn fields set when the response is generated (see runner.py); the rest is recomputed after resuming.
RESPONSE_FIELDS = ("number", "response", "response_id", "stop_reason", "usage", "generation_seconds")


class RewindError(Exception):
    pass


def read_events(path):
    """Read events.jsonl, including one spread over many lines after manual editing."""
    text = path.read_text(encoding="utf-8")
    decoder, events, pos = json.JSONDecoder(), [], 0
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            return events
        try:
            obj, pos = decoder.raw_decode(text, pos)
        except json.JSONDecodeError as exc:
            raise RewindError(f"events.jsonl unreadable from position {pos}: {exc.msg}") from exc
        events.append(obj)


def plan_rewind(state, n, mode):
    """Return the new state (a copy) after the rewind; raise RewindError when the rewind makes no sense."""
    turns = state.get("turns") or []
    if not 1 <= n <= len(turns):
        raise RewindError(f"Turn {n} does not exist (the trial has {len(turns)} turns).")
    turn = turns[n - 1]
    if mode == "feedback":
        if not turn.get("counted") or not turn.get("error_type"):
            raise RewindError(f"Turn {n} has no evaluated error (result_matches={turn.get('result_matches')}), "
                              "so it had no feedback. To change the verdict use --to review.")
        if "pending_feedback" in turn:
            raise RewindError(f"The feedback of turn {n} is an automatic message ({turn.get('evaluation_source')}); "
                              "the same one would be sent after resuming. Rewind to another turn.")
    elif mode == "validate":
        if not turn.get("response"):
            raise RewindError(f"Turn {n} has no response to validate again.")
    elif mode == "review":
        if turn.get("compiled") is not True or (turn.get("execution") or {}).get("status") != "ok":
            raise RewindError(f"Turn {n} has no successful SQL execution, so there was no result review.")
        if (turn.get("comparison") or {}).get("match"):
            raise RewindError(f"The result of turn {n} matched the gold file ({turn['comparison'].get('expected_file')}); "
                              "the comparison would accept it again anyway. Change the gold files or rewind to another turn.")
    else:
        raise RewindError(f"Unknown mode {mode}.")

    new = json.loads(json.dumps(state))
    new["turns"] = new["turns"][:n]
    last = new["turns"][-1]
    for key in ("feedback", "feedback_source"):
        last.pop(key, None)
    if mode == "review":
        last.update(result_matches=None, error_type=None, counted=False)
        last.pop("result_evaluation_source", None)
    if mode == "validate":
        last = {k: last[k] for k in RESPONSE_FIELDS if k in last}
        last.update(sql=None, executed=False, compiled=None, result_matches=None, error_type=None, counted=False)
        new["turns"][-1] = last

    errors = {"syntactic": 0, "semantic": 0}
    for t in new["turns"]:
        if t.get("counted") and t.get("error_type") in errors:
            errors[t["error_type"]] += 1
    if mode == "feedback" and errors[last["error_type"]] > new["max_corrections"]:
        raise RewindError(f"Turn {n} exhausted the {last['error_type']} error budget "
                          f"({errors[last['error_type']]} > {new['max_corrections']}); no feedback followed it.")
    new["errors"] = errors

    # messages: the prompt, then for each turn the response and (if any) the feedback.
    msgs = state["messages"]
    expected_len = 1 + sum(1 + ("feedback" in t) for t in new["turns"])
    keep = msgs[:expected_len]
    for i, t in enumerate(new["turns"]):
        idx = 1 + sum(1 + ("feedback" in x) for x in new["turns"][:i])
        if keep[idx].get("role") != "assistant" or keep[idx].get("content") != t.get("response"):
            raise RewindError(f"messages[{idx}] does not match the response of turn {t['number']} - "
                              "inconsistent conversation history, check logs_verify.py.")
        if "feedback" in t and keep[idx + 1].get("content") != t["feedback"]:
            raise RewindError(f"messages[{idx + 1}] does not match the feedback of turn {t['number']}.")
    new["messages"] = keep

    new["status"] = "running"
    new["phase"] = {"feedback": "FEEDBACK", "review": "REVIEW", "validate": "VALIDATE"}[mode]
    new.pop("last_infrastructure_error", None)
    return new


def filter_events(events, n, mode):
    drop_at_n = AFTER_DECIDE if mode == "feedback" else AFTER_REVIEW
    kept, dropped = [], []
    for e in events:
        turn = e.get("turn")
        if mode == "validate":
            at_n = turn == n and e.get("event") not in KEEP_AT_VALIDATE
        else:
            at_n = turn == n and e.get("event") in drop_at_n
        gone = turn is not None and (turn > n or at_n)
        (dropped if gone else kept).append(e)
    return kept, dropped


def describe(state, new, n, mode, dropped_events, orphan_files):
    old_turns, last = state["turns"], new["turns"][-1]
    lines = [f"Trial: {state['model_name']} / {state['task_name']} / r{state['repetition']} "
             f"(status {state['status']}, {len(old_turns)} turns)",
             f"Rewind to turn {n}, mode {mode} -> phase {new['phase']}, status running",
             f"Turns removed: {list(range(n + 1, len(old_turns) + 1)) or 'none'}"]
    if mode == "validate":
        t = old_turns[n - 1]
        lines.append(f"Response of turn {n} kept; its validation ({(t.get('validation') or {}).get('code')}), "
                     f"execution, verdict and feedback removed")
    elif mode == "feedback":
        lines.append(f"Feedback of turn {n} removed: {(old_turns[n - 1].get('feedback') or '')[:200]!r}")
    else:
        t = old_turns[n - 1]
        lines.append(f"Verdict of turn {n} removed: result_matches={t.get('result_matches')} "
                     f"({t.get('result_evaluation_source')}), feedback: {(t.get('feedback') or '-')[:120]!r}")
        lines.append(f"Comparison kept: {(last.get('comparison') or {}).get('reason')}")
    lines.append(f"errors: {state['errors']} -> {new['errors']}; messages: {len(state['messages'])} -> "
                 f"{len(new['messages'])}; events to remove: {len(dropped_events)}; "
                 f"result files to move: {[p.name for p in orphan_files] or 'none'}")
    return "\n".join(lines)


def backup_path(folder, backup_dir):
    target = backup_dir / folder.name
    i = 2
    while target.exists():
        target = backup_dir / f"{folder.name}__kopia{i}"
        i += 1
    return target


def rewind(folder, n, mode="feedback", apply=False, backup_dir=None, out=print):
    folder = Path(folder).resolve()
    if not (folder / "state.json").exists():
        raise RewindError(f"{folder}: no state.json.")
    backup_dir = Path(backup_dir or ROOT / "logs_excluded").resolve()
    if backup_dir == folder.parent:
        raise RewindError("The backup directory cannot be the directory that contains the trial.")
    store = Store(folder)
    with store.lock():
        state = store.load()
        new = plan_rewind(state, n, mode)
        events = read_events(folder / "events.jsonl")
        kept, dropped = filter_events(events, n, mode)
        orphans = sorted(p for p in folder.glob("result-*.jsonl") if int(p.stem.split("-")[1]) > n - (mode == "validate"))
        out(describe(state, new, n, mode, dropped, orphans))
        if not apply:
            out("Preview mode: nothing changed. Add --apply to perform it.")
            return None
        target = backup_path(folder, backup_dir)
        backup_dir.mkdir(parents=True, exist_ok=True)
        shutil.copytree(folder, target, ignore=shutil.ignore_patterns("run.lock"), copy_function=shutil.copy2)
        for p in orphans:
            p.unlink()  # the copy is in target
        store.save(new)
        tmp = folder / "events.jsonl.tmp"
        tmp.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in kept), encoding="utf-8")
        tmp.replace(folder / "events.jsonl")
        store.summary(new)
        out(f"Done. Copy from before the rewind: {target}")
        out(f'Resume: uv run python harness/main.py --resume "{folder}"')
        return target


def main(argv=None):
    p = argparse.ArgumentParser(description="Rewind a trial to turn N (before its feedback or before its result review).")
    p.add_argument("folder", type=Path, help="Directory of a single trial")
    p.add_argument("--turn", type=int, required=True, help="Number of the turn to rewind to")
    p.add_argument("--to", choices=["feedback", "review", "validate"], default="feedback",
                   help="feedback: before the feedback of turn N (default); review: before the result review of turn N; "
                        "validate: keep only the response of turn N and validate it again (e.g. after a validator fix)")
    p.add_argument("--apply", action="store_true", help="Perform the rewind (otherwise preview only)")
    p.add_argument("--backup-dir", type=Path, default=ROOT / "logs_excluded",
                   help="Where to save the copy of the trial from before the rewind (default logs_excluded/)")
    args = p.parse_args(argv)
    try:
        rewind(args.folder, args.turn, args.to, args.apply, args.backup_dir)
    except RewindError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except BlockingIOError:
        print("Error: the trial is currently running (run.lock is held).", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
