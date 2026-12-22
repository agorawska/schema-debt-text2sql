"""Uptake of expert corrections, repetition loops and token cost per model.

For every feedback context (CTX-xxx) selected by the evaluator, the next model
turn is classified as:
  applied     - the trial succeeded, or a changed query executed and the same context
                was not selected again;
  repeated    - the query executed, but the same context had to be selected again;
  unchanged   - the incorrect query was resent unchanged and the evaluator selected other
                contexts, usually CTX-014 ("the query is unchanged"); the correction
                was therefore not taken up although it was not selected again;
  regressed   - the next response was not executable (validator or engine error);
  unassessable - the next response executed but was the trial's final, uncorrected
                response (semantic budget exhausted, family UNLABELED), so whether the
                context would have been needed again is unknown. Excluded from the
                shares and reported separately.
Contexts are recovered from the feedback text with the mapping used by
error_families.py.

Also reported: context uses per prompt variant, contexts needed by only one model
group, runs of identical consecutive SQL queries (loops) and whether the trial
ended inside the loop, and input tokens per successful trial.

Usage: uv run python analysis/scripts/feedback_uptake.py [--logs logs] [--out analysis/results/feedback_uptake.md]
"""
import argparse
import ast
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import error_families as ef  # noqa: E402

STRONG = {"mistral-large", "devstral", "claude", "gemini-flash"}
FAMILIES = ["BIZ_FILTER", "BIZ_TERM", "MISLEAD", "REL", "AGG", "GEN"]
OUTCOMES = ("applied", "repeated", "unchanged", "regressed")


def resent_unchanged(turn, nxt):
    """True if an executed, incorrect query was resent unchanged (up to whitespace)."""
    if turn.get("compiled") is not True or nxt.get("compiled") is not True or nxt.get("result_matches") is True:
        return False
    a, b = (" ".join((t.get("sql") or "").split()) for t in (turn, nxt))
    return bool(a) and a == b


def usage_tokens(t):
    u = t.get("usage")
    if isinstance(u, str):
        try:
            u = ast.literal_eval(u)
        except (ValueError, SyntaxError):
            u = {}
    u = u or {}
    prompt = (u.get("prompt_tokens") or u.get("prompt_token_count")
              or u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
              + u.get("cache_read_input_tokens", 0))
    return prompt or 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=os.path.join(ef.REPO, "logs"))
    ap.add_argument("--out", default=os.path.join(ef.RESULTS, "feedback_uptake.md"))
    args = ap.parse_args()
    ctx_family, engine, annotations = ef.load_maps()

    outcome = collections.Counter()          # (group, family, outcome)
    ctx_outcome = collections.Counter()      # (ctx, group, outcome)
    variant_uses = collections.Counter()     # (group, variant)
    final_unchanged = collections.Counter()  # group -> unassessable uses whose final query was unchanged
    ctx_groups = collections.defaultdict(set)
    loops = collections.defaultdict(lambda: [0, 0, 0])  # model -> runs, ended in loop, repeated pairs
    tokens = collections.Counter()
    successes = collections.Counter()

    for path in sorted(glob.glob(os.path.join(args.logs, "badanie_[EMH]*", "state.json"))):
        name = os.path.basename(os.path.dirname(path))
        m = re.match(r"badanie_([EMH]\d)_(low|high)_(.+?)_r(\d)", name)
        variant, model = m.group(2), m.group(3)
        group = "strong" if model in STRONG else "weak"
        turns = json.load(open(path, encoding="utf-8"))["turns"]
        labels = [ef.turn_families(t, ctx_family, engine, annotations) for t in turns]

        for i, (t, (_, cids)) in enumerate(zip(turns, labels)):
            tokens[model] += usage_tokens(t)
            for c in cids:
                fam = ctx_family[c]
                variant_uses[(group, variant)] += 1
                ctx_groups[c].add(group)
                nxt = turns[i + 1]
                if nxt.get("compiled") is True and nxt.get("result_matches") is True:
                    res = "applied"
                elif nxt.get("compiled") is True and labels[i + 1][0] == {"UNLABELED"}:
                    res = "unassessable"
                    final_unchanged[group] += resent_unchanged(t, nxt)
                elif nxt.get("compiled") is True:
                    res = ("repeated" if c in labels[i + 1][1]
                           else "unchanged" if resent_unchanged(t, nxt) else "applied")
                else:
                    res = "regressed"
                outcome[(group, fam, res)] += 1
                ctx_outcome[(c, group, res)] += 1

        last = turns[-1]
        if last.get("compiled") is True and last.get("result_matches") is True:
            successes[model] += 1

        run = 1
        for i in range(1, len(turns) + 1):
            prev = (turns[i - 1].get("sql") or "").strip()
            cur = (turns[i].get("sql") or "").strip() if i < len(turns) else None
            if cur is not None and prev and prev == cur:
                run += 1
                loops[model][2] += 1
                continue
            if run > 1:
                loops[model][0] += 1
                loops[model][1] += cur is None
            run = 1

    out = ["# Uptake of expert corrections", "",
           "Next turn after each selected context: applied / same context again / incorrect query resent unchanged / not executable.", ""]
    out += ["| Family | " + " | ".join(f"{g}: {r}" for g in ("Strong", "Weak") for r in OUTCOMES) + " |",
            "|" + "---|" * (1 + 2 * len(OUTCOMES))]
    for fam in FAMILIES + ["ALL"]:
        row = [fam]
        for g in ("strong", "weak"):
            fams = FAMILIES if fam == "ALL" else [fam]
            n = sum(outcome[(g, f, r)] for f in fams for r in OUTCOMES)
            for r in OUTCOMES:
                k = sum(outcome[(g, f, r)] for f in fams)
                row.append(f"{k}/{n} ({100 * k / n:.0f}%)" if n else "-")
        out.append("| " + " | ".join(row) + " |")

    out += ["", "Unassessable uses (next response was the final, uncorrected one; excluded above): "
            + "; ".join(f"{g} {sum(outcome[(g, f, 'unassessable')] for f in FAMILIES)}" for g in ("strong", "weak"))]
    out += ["Of these, the final query was the previous one unchanged: "
            + "; ".join(f"{g} {final_unchanged[g]}" for g in ("strong", "weak"))
            + ". Counting them as not applied: "
            + "; ".join("{} {}/{} ({:.0f}%)".format(g, k, n, 100 * k / n) for g, k, n in (
                (g, sum(outcome[(g, f, "applied")] for f in FAMILIES),
                 sum(outcome[(g, f, r)] for f in FAMILIES for r in OUTCOMES) + final_unchanged[g])
                for g in ("strong", "weak"))) + ".", ""]
    # sensitivity: without the two contexts whose wording can be misread (paper, threats to validity)
    ambiguous = {"CTX-029", "CTX-061"}
    parts = []
    for g in ("strong", "weak"):
        keep = [c for c in ctx_family if c not in ambiguous]
        n = sum(ctx_outcome[(c, g, r)] for c in keep for r in OUTCOMES)
        k = sum(ctx_outcome[(c, g, "applied")] for c in keep)
        parts.append(f"{g} {k}/{n} ({100 * k / n:.0f}%)")
    out += [f"Applied without {', '.join(sorted(ambiguous))} (ambiguous wording): " + "; ".join(parts), ""]
    out += ["", "## Context uses by prompt variant", "",
            "| Group | low | high |", "|---|---|---|"]
    for g in ("strong", "weak"):
        out.append(f"| {g} | {variant_uses[(g, 'low')]} | {variant_uses[(g, 'high')]} |")
    only = collections.Counter(tuple(sorted(v)) for v in ctx_groups.values())
    out += ["", f"Contexts used only for strong models: {only[('strong',)]}; only for weak models: "
            f"{only[('weak',)]}; for both: {only[('strong', 'weak')]}.", ""]

    out += ["## Uptake per context", "", "| Context | Family | Group | Uses | Applied |", "|---|---|---|---|---|"]
    for c in sorted(ctx_family):
        for g in ("strong", "weak"):
            n = sum(ctx_outcome[(c, g, r)] for r in OUTCOMES)
            if n:
                out.append(f"| {c} | {ctx_family[c]} | {g} | {n} | {ctx_outcome[(c, g, 'applied')]} |")

    out += ["", "## Loops (runs of identical consecutive SQL queries)", "",
            "| Model | Runs | Runs lasting until the end of the trial | Repeated pairs |", "|---|---|---|---|"]
    for mdl in ef.MODEL_ORDER:
        r, e, p = loops[mdl]
        out.append(f"| {ef.MODEL_LABEL[mdl]} | {r} | {e} | {p} |")

    out += ["", "## Input tokens per successful trial", "",
            "Provider-reported prompt tokens summed over all turns (each model's own tokenizer).", "",
            "| Model | Input tokens | Successes | Tokens per success |", "|---|---|---|---|"]
    for mdl in ef.MODEL_ORDER:
        s = successes[mdl]
        out.append(f"| {ef.MODEL_LABEL[mdl]} | {tokens[mdl]:,} | {s} | "
                   f"{f'{tokens[mdl] // s:,}' if s else 'n/a'} |")

    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out[:12] + out[out.index("## Context uses by prompt variant"):out.index("## Uptake per context")]))
    print("\n".join(out[out.index("## Loops (runs of identical consecutive SQL queries)"):]))


if __name__ == "__main__":
    main()
