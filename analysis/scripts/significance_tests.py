"""Uncertainty and significance: cluster-bootstrap CIs, McNemar tests, recurrence by group.

- 95% confidence intervals for initial and final EX per model, from a cluster
  bootstrap over the 12 tasks (each resampled task brings all 6 of its trials).
- Exact McNemar tests on paired trials (same task, prompt variant and repetition):
  each European model vs. each reference model (final EX), and high- vs. low-context
  prompts (initial and final EX, pooled over models, paired by task, repetition, model).
- Next-turn recurrence of each error family, by model group. Groups are fixed a priori
  by scale and provider: large API models (Mistral Large 3, Devstral 2, Claude Opus 5.5,
  Gemini 3.8 Flash) vs. self-hosted models of at most 70B parameters (Bielik, EuroLLM,
  ALIA, PLLuM).
- Number of failed turns per group (the turn-level denominator for error shares).

Usage: uv run python analysis/scripts/significance_tests.py [--logs logs] [--out analysis/results/significance_tests.md] [--seed 1]
"""
import argparse
import collections
import glob
import json
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import error_families as ef  # noqa: E402

LARGE = {"mistral-large", "devstral", "claude", "gemini-flash"}
REFS = ["claude", "gemini-flash"]
EUROPEAN = ["mistral-large", "devstral", "pllum", "bielik", "eurollm", "alia"]
FAMILIES = ["SCHEMA", "SYNTAX", "GEN", "AGG_ENGINE", "BIZ_FILTER", "BIZ_TERM", "MISLEAD", "REL", "AGG"]


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=os.path.join(ef.REPO, "logs"))
    ap.add_argument("--out", default=os.path.join(ef.RESULTS, "significance_tests.md"))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--reps", type=int, default=10000)
    args = ap.parse_args()
    ctx_family, engine, annotations = ef.load_maps()

    outcome = {}                                  # (model, task, variant, rep) -> (initial, final)
    rec = collections.Counter()
    failed_turns = collections.Counter()
    for path in sorted(glob.glob(os.path.join(args.logs, "badanie_[EMH]*", "state.json"))):
        m = re.match(r"badanie_([EMH]\d)_(low|high)_(.+?)_r(\d)", os.path.basename(os.path.dirname(path)))
        task, variant, model, rep = m.groups()
        turns = json.load(open(path, encoding="utf-8"))["turns"]
        ok = lambda t: t.get("compiled") is True and t.get("result_matches") is True  # noqa: E731
        outcome[(model, task, variant, rep)] = (ok(turns[0]), ok(turns[-1]))
        group = "large" if model in LARGE else "small"
        labels = [ef.turn_families(t, ctx_family, engine, annotations)[0] for t in turns]
        for i, fams in enumerate(labels):
            if fams:
                failed_turns[group] += 1
            if i + 1 < len(labels):
                for f in fams:
                    rec[(group, f, "n")] += 1
                    rec[(group, f, "r")] += f in labels[i + 1]

    tasks = sorted({k[1] for k in outcome})
    rng = random.Random(args.seed)
    out = ["# Uncertainty and significance tests", "", f"Cluster bootstrap over {len(tasks)} tasks, {args.reps} resamples, seed {args.seed}.", "",
           "| Model | Initial EX | 95% CI | Final EX | 95% CI | Tasks solved in all 6 trials |", "|---|---|---|---|---|---|"]
    for model in ef.MODEL_ORDER:
        per_task = {t: [v for k, v in outcome.items() if k[0] == model and k[1] == t] for t in tasks}
        res = []
        for idx in (0, 1):
            point = sum(v[idx] for t in tasks for v in per_task[t]) / sum(len(per_task[t]) for t in tasks)
            boots = []
            for _ in range(args.reps):
                sample = [rng.choice(tasks) for _ in tasks]
                vals = [v[idx] for t in sample for v in per_task[t]]
                boots.append(sum(vals) / len(vals))
            boots.sort()
            lo, hi = boots[int(0.025 * args.reps)], boots[int(0.975 * args.reps) - 1]
            res += [f"{100 * point:.1f}%", f"[{100 * lo:.1f}, {100 * hi:.1f}]"]
        solved = sum(all(v[1] for v in per_task[t]) for t in tasks)
        out.append(f"| {ef.MODEL_LABEL[model]} | {' | '.join(res)} | {solved}/12 |")

    out += ["", "## McNemar (exact), final EX, European model vs. reference, paired trials", "",
            "| European model | Reference | only European correct | only reference correct | p |", "|---|---|---|---|---|"]
    for eu in EUROPEAN:
        for ref in REFS:
            b = c = 0
            for k, v in outcome.items():
                if k[0] == eu:
                    r = outcome[(ref,) + k[1:]][1]
                    b += v[1] and not r
                    c += r and not v[1]
            out.append(f"| {ef.MODEL_LABEL[eu]} | {ef.MODEL_LABEL[ref]} | {b} | {c} | {mcnemar_exact(b, c):.3g} |")

    out += ["", "## McNemar (exact), high- vs. low-context prompt, paired by model, task and repetition", "",
            "| Outcome | Group | only high correct | only low correct | p |", "|---|---|---|---|---|"]
    for idx, label in ((0, "initial EX"), (1, "final EX")):
        for group, models in (("all", set(ef.MODEL_ORDER)), ("large", LARGE), ("small", set(ef.MODEL_ORDER) - LARGE)):
            b = c = 0
            for k, v in outcome.items():
                if k[2] == "high" and k[0] in models:
                    lo = outcome[(k[0], k[1], "low", k[3])][idx]
                    b += v[idx] and not lo
                    c += lo and not v[idx]
            out.append(f"| {label} | {group} | {b} | {c} | {mcnemar_exact(b, c):.3g} |")

    out += ["", "## Next-turn recurrence of error families by a-priori group", "",
            "| Family | Large API models | Self-hosted models (<=70B) |", "|---|---|---|"]
    for f in FAMILIES:
        cells = []
        for g in ("large", "small"):
            n, r = rec[(g, f, "n")], rec[(g, f, "r")]
            cells.append(f"{r}/{n} ({100 * r / n:.0f}%)" if n else "-")
        out.append(f"| {f} | {' | '.join(cells)} |")
    out += ["", f"Failed turns: large {failed_turns['large']}, small {failed_turns['small']}."]

    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
