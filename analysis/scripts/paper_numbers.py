"""Numbers cited in the text of the paper that the other scripts do not print.

Turn counts, error-family recurrence with observable next responses, correction uptake of the
self-deployed models, repetition loops, re-selected corrections and failed trials by budget.
Model groups as in the paper: the four large API models (Mistral Large, Devstral, Claude Opus 5.5,
Gemini 3.8 Flash) and the four self-deployed models. Error families come from error_families.py.
Usage: python -I analysis/scripts/paper_numbers.py [--logs DIR] [--feedback-repo FILE] > analysis/results/paper_numbers.md
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import error_families as E  # noqa: E402
from feedback_uptake import resent_unchanged  # noqa: E402
from paths import HARNESS, LOGS  # noqa: E402

LARGE = {"mistral-large", "devstral", "claude", "gemini-flash"}
SELF = ["alia", "bielik", "eurollm", "pllum"]
BIZ = [("BIZ_FILTER", "business filters"), ("MISLEAD", "misleading elements"), ("BIZ_TERM", "business terms")]
BIZ_KEYS = {k for k, _ in BIZ}


def variants_in(feedback, repo):
    """(context, variant number) of every annotation found in a feedback text, longest annotations first."""
    found, text = [], feedback
    pairs = sorted(((a, c["id"], int(k.rsplit("_", 1)[1])) for c in repo for k, a in c["annotations"].items()),
                   key=lambda x: -len(x[0]))
    for a, cid, v in pairs:
        if a in text:
            found.append((cid, v))
            text = text.replace(a, "\0")
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=str(LOGS))
    ap.add_argument("--feedback-repo", default=os.path.join(HARNESS, "feedback_repository.json"))
    args = ap.parse_args()
    LOGS_DIR = args.logs
    repo = json.load(open(args.feedback_repo, encoding="utf-8"))["contexts"]
    cf, eng, _ = E.load_maps()
    ann = sorted(((a, c["id"]) for c in repo for a in c["annotations"].values()), key=lambda x: -len(x[0]))
    n = collections.Counter()
    rep, rep_eng, runs, runs_end, reselect = (collections.Counter() for _ in range(5))
    regressed_responses = set()
    all_turns = sum(len(json.load(open(f, encoding="utf-8"))["turns"])
                    for f in glob.glob(os.path.join(LOGS_DIR, "badanie_*", "state.json")))
    for f in sorted(glob.glob(os.path.join(LOGS_DIR, "badanie_[EMH]*", "state.json"))):
        name = os.path.basename(os.path.dirname(f))
        task, var, model, r = re.match(r"badanie_([EMH]\d)_(low|high)_(.+?)_r(\d+)_", name).groups()
        g = "large" if model in LARGE else "self"
        T = json.load(open(f, encoding="utf-8"))["turns"]
        L = [E.turn_families(t, cf, eng, ann) for t in T]
        F = [fams for fams, _ in L]
        for t, fams in zip(T, F):
            n["turns"] += 1
            if t.get("evaluation_source") == "validator":
                n["validator"] += 1
            elif t.get("compiled") is False:
                n["engine"] += 1
            elif t.get("compiled") is True:
                n["executed"] += 1
            if fams:
                n["failed"] += 1
                n["unlabeled"] += fams == {"UNLABELED"}
            for fam in ("SCHEMA", "BIZ_FILTER", "BIZ_TERM"):
                if fam in fams:
                    n[f"{fam}_{var}"] += 1
                    if g == "self" and fam == "SCHEMA":
                        n[f"SCHEMA_self_{task[0]}"] += 1
        # recurrence in the next response
        for i in range(len(T) - 1):
            a, b, nxt = F[i], F[i + 1], T[i + 1]
            last_unlabeled = i + 1 == len(T) - 1 and b == {"UNLABELED"}
            observable = nxt.get("compiled") is True and not last_unlabeled
            # a resent incorrect query keeps its business error, although it is labeled as repeated only
            resent = observable and resent_unchanged(T[i], nxt)
            for fam in a:
                again = fam in b or (resent and fam in BIZ_KEYS)
                for key in (fam, f"{fam}_{g}"):
                    n[f"occ_{key}"] += 1
                    n[f"rec_{key}"] += again
                    if observable:
                        n[f"obs_{key}"] += 1
                        n[f"obsrec_{key}"] += again
                n[f"nonexec_{fam}"] += nxt.get("compiled") is not True
                if fam == "SCHEMA":
                    if nxt.get("evaluation_source") == "validator":
                        n["schema_next_validator"] += 1
                    elif nxt.get("compiled") is False and "SCHEMA" not in b:
                        n["schema_next_other_engine"] += 1
        # uptake: uses of a context followed by a non-executable response (self-deployed models)
        for i, (_, cids) in enumerate(L):
            for c in set(cids):
                n["uses"] += 1
                if g == "self" and T[i + 1].get("compiled") is not True:
                    n["self_regressed"] += 1
                    n["self_regressed_schema"] += "SCHEMA" in F[i + 1]
                    regressed_responses.add((name, i + 1))
        # corrections and the rotation of annotation variants
        prior = collections.Counter()
        for t, (_, cids) in zip(T, L):
            if cids:
                n["corrections"] += 1
                n["corrections_one"] += len(cids) == 1
            if t.get("feedback_source") == "operator" and t.get("feedback"):
                for cid, v in dict(variants_in(t["feedback"], repo)).items():
                    expected = (int(r) - 1 + prior[cid]) % 3 + 1
                    key = "first" if prior[cid] == 0 else "later"
                    n["rot_uses"] += 1
                    n["rot_ok"] += v == expected
                    n[f"rot_bad_{key}"] += v != expected
                    prior[cid] += 1
        # trial outcome
        succ = T[-1].get("compiled") is True and not F[-1]
        if "SCHEMA" in F[0]:
            n[f"start_schema_{g}"] += 1
            n[f"start_schema_succ_{g}"] += succ
        if g == "self" and not succ:
            n["self_failed"] += 1
            if T[-1].get("error_type") == "syntactic":
                n["self_end_syn"] += 1
                n["self_end_syn_schema"] += "SCHEMA" in F[-1]
        # identical consecutive SQL queries
        sql = [(t.get("sql") or "").strip() for t in T]
        run = 1
        for i in range(1, len(T) + 1):
            if i < len(T) and sql[i - 1] and sql[i - 1] == sql[i]:
                rep[model] += 1
                rep_eng[model] += T[i - 1].get("compiled") is False
                run += 1
                continue
            if run > 1:
                runs[model] += 1
                runs_end[model] += i == len(T)
            run = 1
        # a context selected again later in the same trial
        last, again, gap = {}, False, False
        for i, (_, cids) in enumerate(L):
            for c in cids:
                if c in last:
                    again = True
                    # selected again after an intervening correction without it
                    gap |= any(L[j][1] and c not in L[j][1] for j in range(last[c] + 1, i))
                last[c] = i
        reselect[model] += again
        n["reselect_after_gap"] += gap

    pct = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"
    out = ["# Numbers cited in the text of the paper", "",
           "Diagnostic trials (tasks E1-H4) unless noted.", "",
           "## Turns", "",
           f"- All trials (control queries included): {all_turns} model turns.",
           f"- Diagnostic tasks: {n['turns']} turns; {n['validator']} rejected by the validator, {n['engine']} failed "
           f"in the database engine, {n['executed']} executed.",
           f"- Failed turns: {n['failed']}, of which {n['failed'] - n['unlabeled']} labeled with an error family "
           f"({n['unlabeled']} final responses without a correction remain unlabeled).", "",
           "## Recurrence of an error family in the next response", "",
           f"- Schema grounding: {n['rec_SCHEMA']} of {n['occ_SCHEMA']} ({pct(n['rec_SCHEMA'], n['occ_SCHEMA'])}); "
           f"of these next responses, {n['schema_next_validator']} failed in the validator and "
           f"{n['schema_next_other_engine']} with another engine error.",
           f"- Syntax: {n['rec_SYNTAX']} of {n['occ_SYNTAX']} ({pct(n['rec_SYNTAX'], n['occ_SYNTAX'])}).",
           f"- Self-deployed models, schema grounding: {n['rec_SCHEMA_self']} of {n['occ_SCHEMA_self']} "
           f"({pct(n['rec_SCHEMA_self'], n['occ_SCHEMA_self'])}).", "",
           "Business families are observable only if the next query executes and is not the final, unlabeled "
           "response of a trial. An incorrect query resent unchanged counts as a recurrence of its business errors, even "
           "if the evaluator only noted that the query was unchanged.", "",
           "| Family | Observable: recurred | All next responses | Not executable | Recurred / all | "
           "Self-deployed, observable |", "|---|---|---|---|---|---|"]
    for fam, label in BIZ:
        out.append(f"| {label} | {n[f'obsrec_{fam}']} of {n[f'obs_{fam}']} ({pct(n[f'obsrec_{fam}'], n[f'obs_{fam}'])}) "
                   f"| {n[f'occ_{fam}']} | {n[f'nonexec_{fam}']} | {pct(n[f'rec_{fam}'], n[f'occ_{fam}'])} "
                   f"| {n[f'obsrec_{fam}_self']} of {n[f'obs_{fam}_self']} "
                   f"({pct(n[f'obsrec_{fam}_self'], n[f'obs_{fam}_self'])}) |")
    out += ["", "## Trials", "",
            f"- Trials that started with a schema error and succeeded: large API models {n['start_schema_succ_large']} "
            f"of {n['start_schema_large']}, self-deployed models {n['start_schema_succ_self']} of {n['start_schema_self']}.",
            f"- Failed trials of the self-deployed models: {n['self_failed']}; {n['self_end_syn']} ended on the "
            f"syntactic budget, {n['self_end_syn_schema']} of them with a schema error in the final response.", "",
            "## Turns by prompt variant and task group", "",
            f"- Schema grounding: low {n['SCHEMA_low']}, high {n['SCHEMA_high']}; business filters: low "
            f"{n['BIZ_FILTER_low']}, high {n['BIZ_FILTER_high']}; business terms: low {n['BIZ_TERM_low']}, "
            f"high {n['BIZ_TERM_high']}.",
            "- Schema grounding of the self-deployed models by task group: "
            + ", ".join(f"{k} {n[f'SCHEMA_self_{k}']}" for k in "EMH") + ".", "",
            "## Corrections", "",
            f"- Corrections (executable, incorrect responses with contexts): {n['corrections']}, "
            f"{n['corrections_one']} with a single context.",
            f"- Rotation of variants (variant r in repetition r at the first use, then cycling): {n['rot_ok']} of "
            f"{n['rot_uses']} uses follow it; of the others, {n['rot_bad_first']} differ in the first use and "
            f"{n['rot_bad_later']} in a later one.", "",
            "## Correction uptake", "",
            f"- Context uses: {n['uses']} (a context repeated within one message counts once).",
            f"- Self-deployed models: {n['self_regressed']} uses followed by a non-executable response "
            f"({len(regressed_responses)} distinct responses), {n['self_regressed_schema']} of them by one with an "
            "invalid schema reference (taken up, repeated and unassessable uses: feedback_uptake.md).", "",
            "## Repetition loops and re-selected corrections", "",
            "| Model | Identical consecutive queries | after an engine error | Runs | Runs until the end of the trial "
            "| Trials with a re-selected correction |", "|---|---|---|---|---|---|"]
    for m in ["mistral-large", "devstral", "claude", "gemini-flash"] + SELF:
        out.append(f"| {E.MODEL_LABEL[m]} | {rep[m]} | {rep_eng[m]} | {runs[m]} | {runs_end[m]} | {reselect[m]} |")
    out.append(f"| Self-deployed, total | {sum(rep[m] for m in SELF)} | {sum(rep_eng[m] for m in SELF)} "
               f"| {sum(runs[m] for m in SELF)} | {sum(runs_end[m] for m in SELF)} | - |")
    out += ["", f"Trials in which a correction was selected again after an intervening correction without it: "
            f"{n['reselect_after_gap']}."]
    print("\n".join(out))


if __name__ == "__main__":
    main()
