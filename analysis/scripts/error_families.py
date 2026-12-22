"""Error-family distribution from the study logs (no LLM annotation).

Non-executable turns: family from the MySQL error code or the validator's rejection reason
(analysis/data/engine_families.csv). Executed but incorrect turns: families of the contexts
selected in the correction (analysis/data/context_families.csv). A turn with several contexts
of one family counts once in that family.

Usage: python analysis/scripts/error_families.py [--logs logs] [--out analysis/results/error_families.md]
"""
import argparse
import collections
import csv
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, HERE)
from paths import REPO, HARNESS, DATA, RESULTS  # noqa: E402
ROOT = HARNESS

FAMILY_ORDER = ["GEN", "SYNTAX", "SCHEMA", "AGG_ENGINE", "TIMEOUT",
                "BIZ_FILTER", "BIZ_TERM", "MISLEAD", "REL", "AGG", "GEN_REPEAT", "UNLABELED"]
FAMILY_LABEL = {
    "GEN": "Generation (format, no SQL)",
    "SYNTAX": "Syntax / query construction",
    "SCHEMA": "Non-existent schema element",
    "AGG_ENGINE": "Aggregation (engine error)",
    "TIMEOUT": "Execution time limit",
    "BIZ_FILTER": "Missing / wrong business filter",
    "BIZ_TERM": "Business term / population",
    "MISLEAD": "Misleading legacy element",
    "REL": "Relational path",
    "AGG": "Aggregation / result shape",
    "GEN_REPEAT": "Repeated query unchanged",
    "UNLABELED": "Executed, wrong, no correction (budget end)",
}
MODEL_ORDER = ["mistral-large", "devstral", "eurollm", "alia", "bielik", "pllum", "claude", "gemini-flash"]
MODEL_LABEL = {"mistral-large": "Mistral Large", "devstral": "Devstral", "eurollm": "EuroLLM", "alia": "ALIA",
               "bielik": "Bielik", "pllum": "PLLuM", "claude": "Claude Opus 5.5", "gemini-flash": "Gemini 3.8 Flash"}


def load_maps():
    ctx_family = {}
    with open(os.path.join(DATA, "context_families.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ctx_family[row["context_id"]] = row["family"]
    engine = {}
    with open(os.path.join(DATA, "engine_families.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            fam = row["family"]
            if row["source"] == "mysql" and fam == "AGG":
                fam = "AGG_ENGINE"
            engine[(row["source"], row["code"])] = fam
    repo = json.load(open(os.path.join(ROOT, "feedback_repository.json"), encoding="utf-8"))["contexts"]
    annotations = sorted(((a, c["id"]) for c in repo for a in c["annotations"].values()),
                         key=lambda x: -len(x[0]))
    return ctx_family, engine, annotations


def contexts_in(feedback, annotations):
    found, text = [], feedback
    for ann, cid in annotations:  # longest first, so that shorter ones do not match inside longer ones
        if ann in text:
            found.append(cid)
            text = text.replace(ann, "\0")
    return found


def turn_families(t, ctx_family, engine, annotations):
    src = t.get("evaluation_source")
    if src == "validator":
        val = t.get("validation") if isinstance(t.get("validation"), dict) else {}
        code = val.get("code") or ""
        if code == "parser_error":
            has_sql = re.search(r"\bselect\b", t.get("response") or "", re.I)
            code = "parser_error:sql" if has_sql else "parser_error:no_sql"
        return {engine.get(("validator", code), "GEN")}, []
    if t.get("compiled") is False:
        code = str((t.get("execution") or {}).get("error_code"))
        return {engine.get(("mysql", code), "SYNTAX")}, []
    if t.get("compiled") is True and t.get("result_matches") is False:
        if t.get("feedback_source") != "operator" or not t.get("feedback"):
            return {"UNLABELED"}, []
        cids = contexts_in(t["feedback"], annotations)
        fams = {"GEN_REPEAT" if ctx_family[c] == "GEN" else ctx_family[c] for c in cids}
        return fams or {"UNLABELED"}, cids
    return set(), []


def table(rows, cols, counts, row_label, col_label, total=True):
    head = "| " + row_label + " | " + " | ".join(col_label(c) for c in cols) + (" | Total |" if total else " |")
    sep = "|---" * (len(cols) + 1 + (1 if total else 0)) + "|"
    out = [head, sep]
    for r in rows:
        vals = [counts[(r, c)] for c in cols]
        out.append("| " + r + " | " + " | ".join(str(v) for v in vals) + (f" | {sum(vals)} |" if total else " |"))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=os.path.join(REPO, "logs"))
    ap.add_argument("--out", default=os.path.join(RESULTS, "error_families.md"))
    args = ap.parse_args()
    ctx_family, engine, annotations = load_maps()

    by_model = collections.Counter()
    by_group = collections.Counter()
    by_variant = collections.Counter()
    ctx_use = collections.Counter()
    ctx_per_corr = collections.Counter()
    persist = collections.Counter()   # (family, 'occ'|'next_same')
    first_turn = collections.Counter()
    n_trials = n_turns = 0

    for f in sorted(glob.glob(os.path.join(args.logs, "badanie_[EMH]*", "state.json"))):
        st = json.load(open(f, encoding="utf-8"))
        m = re.match(r"badanie_([EMH]\d)_(low|high)_(.+?)_r\d+_", os.path.basename(os.path.dirname(f)))
        task, variant, model = m.group(1), m.group(2), m.group(3)
        n_trials += 1
        fams_seq = []
        for i, t in enumerate(st["turns"]):
            n_turns += 1
            fams, cids = turn_families(t, ctx_family, engine, annotations)
            fams_seq.append(fams)
            for c in cids:
                ctx_use[c] += 1
            if cids:
                ctx_per_corr[len(cids)] += 1
            for fam in fams:
                by_model[(MODEL_LABEL[model], fam)] += 1
                by_group[(task[0], fam)] += 1
                by_variant[(variant, fam)] += 1
                if i == 0:
                    first_turn[(MODEL_LABEL[model], fam)] += 1
        for a, b in zip(fams_seq, fams_seq[1:]):
            for fam in a:
                persist[(fam, "occ")] += 1
                if fam in b:
                    persist[(fam, "next_same")] += 1

    fams = [x for x in FAMILY_ORDER if any(by_model[(MODEL_LABEL[mm], x)] for mm in MODEL_ORDER)]
    models = [MODEL_LABEL[mm] for mm in MODEL_ORDER]
    lab = lambda c: c
    lines = [
        "# Error-family distribution (from the logs)", "",
        f"Trials: {n_trials}, turns: {n_turns}. Numbers are turns with the given family; an executed turn with contexts "
        "of several families counts once in each of them. Successful turns are not counted.", "",
        "Legend: " + "; ".join(f"`{k}` = {FAMILY_LABEL[k]}" for k in fams), "",
        "## All turns by model", "",
        table(models, fams, by_model, "Model", lab), "",
        "## First turn by model", "",
        table(models, fams, first_turn, "Model", lab), "",
        "## By task group", "",
        table(["E", "M", "H"], fams, by_group, "Group", lab), "",
        "## By prompt variant", "",
        table(["low", "high"], fams, by_variant, "Variant", lab), "",
        "## Persistence of the error in the next turn", "",
        "| Family | Occurrences with a next turn | Same family in the next turn | Share |",
        "|---|---|---|---|",
    ]
    for fam in fams:
        occ, same = persist[(fam, "occ")], persist[(fam, "next_same")]
        if occ:
            lines.append(f"| {fam} | {occ} | {same} | {same / occ:.0%} |")
    lines += ["", "## Contexts per correction", "",
              "| Number of contexts | Corrections |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(ctx_per_corr.items())]
    lines += ["", "## Context usage (descending)", "", "| Context | Family | Uses |", "|---|---|---|"]
    lines += [f"| {c} | {ctx_family[c]} | {n} |" for c, n in ctx_use.most_common()]
    unused = sorted(set(ctx_family) - set(ctx_use))
    lines += ["", f"Unused contexts ({len(unused)}): " + (", ".join(unused) or "none"), ""]
    open(args.out, "w", encoding="utf-8").write("\n".join(lines))
    print(f"Written {args.out}")


if __name__ == "__main__":
    main()
