"""Sensitivity checks and breakdowns cited in the paper (576 diagnostic trials, read-only over logs/).

1. Initial and final EX by model and prompt variant; first attempts by task, variant and model group.
2. Final EX, correction uptake and schema-error recurrence without the trials listed in results/repairs.csv,
   and with these trials in their earliest version, from before any repair (logs/excluded/).
3. 95% cluster-bootstrap intervals for uptake and recurrence: whole tasks are resampled with replacement
   (12 clusters, 10,000 resamples, seed 1), numerators and denominators are pooled, percentile endpoints.
4. Bielik's first responses: validator outcome, and whether all SQL blocks of a response are identical.
5. Schema errors of the self-deployed models followed by the same invalid reference.
Uptake is defined in feedback_uptake.py: a correction followed by the same incorrect query is not taken up.
Usage: python -I analysis/scripts/sensitivity_checks.py > analysis/results/sensitivity_checks.md
"""
import collections
import csv
import glob
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import error_families as E  # noqa: E402
from feedback_uptake import resent_unchanged  # noqa: E402
from paths import LOGS, RESULTS  # noqa: E402

LARGE = {"mistral-large", "devstral", "claude", "gemini-flash"}
ORDER = ["alia", "bielik", "devstral", "eurollm", "mistral-large", "pllum", "claude", "gemini-flash"]
GROUPS = [("large", "large API models"), ("self", "self-deployed models")]
VARIANTS = ("low", "high")


def invalid_reference(turn):
    """Column or table named by an unknown-column/unknown-table error, or None for other turns."""
    ex = turn.get("execution") or {}
    if str(ex.get("error_code")) not in ("1054", "1146"):
        return None
    m = re.search(r"Unknown column '([^']+)'|Table '([^']+)'", turn.get("feedback") or json.dumps(ex))
    return (m[1] or m[2]).lower() if m else "?"


def originals():
    """Trial cell (task, prompt, model, repetition) -> state.json of its earliest version, from before any repair."""
    best = {}
    for f in glob.glob(os.path.join(LOGS, "excluded", "badanie_[EMH]*", "state.json")):
        copy = os.path.basename(os.path.dirname(f))
        cell = re.match(r"(badanie_[EMH]\d_(?:low|high)_.+?_r\d+)_", copy)[1]
        # a replaced run precedes the final run; then by start time and number of the repair
        key = (not copy.endswith("__replaced"), copy[len(cell):])
        if cell not in best or key < best[cell][0]:
            best[cell] = (key, f)
    return {cell: f for cell, (_, f) in best.items()}


def load(swap=None):
    cf, eng, ann = E.load_maps()
    with open(os.path.join(RESULTS, "repairs.csv"), encoding="utf-8") as fh:
        repaired = {r[0] for r in csv.reader(fh)}
    trials = []
    for f in sorted(glob.glob(os.path.join(LOGS, "badanie_[EMH]*", "state.json"))):
        name = os.path.basename(os.path.dirname(f))
        cell, task, var, model = re.match(r"(badanie_([EMH]\d)_(low|high)_(.+?)_r\d+)_", name).groups()
        f = (swap or {}).get(cell, f)
        turns = json.load(open(f, encoding="utf-8"))["turns"]
        labels = [E.turn_families(t, cf, eng, ann) for t in turns]
        ok = [t.get("compiled") is True and t.get("result_matches") is True for t in turns]
        refs = [invalid_reference(t) for t in turns]
        uptake, recur, same = [], [], 0
        for i in range(len(turns) - 1):
            executed = turns[i + 1].get("compiled") is True
            for c in labels[i][1]:
                if executed and not ok[i + 1] and labels[i + 1][0] == {"UNLABELED"}:
                    continue  # final, uncorrected response: uptake cannot be determined
                applied = executed and c not in labels[i + 1][1] and not resent_unchanged(turns[i], turns[i + 1])
                uptake.append((ok[i + 1] or applied, executed))
            if refs[i]:
                recur.append(refs[i + 1] is not None)
                same += refs[i] == refs[i + 1]
        trials.append(dict(task=task, var=var, model=model, group="large" if model in LARGE else "self",
                           first=ok[0], final=ok[-1], uptake=uptake, recur=recur, same=same,
                           repaired=name in repaired, turn1=turns[0]))
    return trials


def share(trials, key):
    if key == "recur":
        x = [a for t in trials for a in t["recur"]]
    else:
        x = [a for t in trials for a, ex in t["uptake"] if ex or key == "uptake"]
    return sum(x), len(x)


def interval(trials, key, n=10000, seed=1):
    by = collections.defaultdict(list)
    for t in trials:
        by[t["task"]].append(t)
    units = [share(v, key) for v in by.values()]
    rnd, out = random.Random(seed), []
    for _ in range(n):
        s = [rnd.choice(units) for _ in units]
        den = sum(b for _, b in s)
        if den:
            out.append(sum(a for a, _ in s) / den)
    out.sort()
    return f"{100 * out[int(.025 * len(out))]:.0f}-{100 * out[int(.975 * len(out))]:.0f}%"


def main():
    T, first_versions = load(), originals()
    O = load(first_versions)
    fmt = lambda p: f"{p[0]}/{p[1]} ({100 * p[0] / p[1]:.0f}%)" if p[1] else "-"
    cnt = lambda key, **kw: sum(t[key] for t in T if all(t[k] == v for k, v in kw.items()))
    print("# Sensitivity checks and breakdowns\n\n## Initial and final EX by prompt variant (of 36)\n")
    print("| Model | Initial low | Initial high | Final low | Final high |\n|---|---|---|---|---|")
    for m in ORDER:
        print(f"| {m} | " + " | ".join(str(cnt(k, model=m, var=v)) for k in ("first", "final") for v in VARIANTS) + " |")
    print("\n## First-attempt successes by task (of 12 per cell)\n")
    print("| Task | Large API low | Large API high | Self-deployed low | Self-deployed high |\n|---|---|---|---|---|")
    for k in sorted({t["task"] for t in T}, key=lambda x: ("EMH".index(x[0]), x)):
        print(f"| {k} | " + " | ".join(str(cnt("first", task=k, var=v, group=g)) for g, _ in GROUPS for v in VARIANTS) + " |")
    print(f"\n## Without the {sum(t['repaired'] for t in T)} continued or replaced trials\n")
    print("| Trials | Group | Final EX | Uptake | Uptake if the next query executed | Schema-error recurrence |")
    print("|---|---|---|---|---|---|")
    for name, S in (("all", T), ("without repairs", [t for t in T if not t["repaired"]]),
                    (f"original versions of {len(first_versions)} trials", O)):
        for g, label in GROUPS:
            q = [t for t in S if t["group"] == g]
            print(f"| {name} | {label} | {fmt((sum(t['final'] for t in q), len(q)))} | "
                  + " | ".join(fmt(share(q, k)) for k in ("uptake", "executed", "recur")) + " |")
    print("\n## Models affected by the repairs (of 72)\n")
    print("| Model | Initial EX | Initial EX, original versions | Final EX | Final EX, original versions |\n|---|---|---|---|---|")
    for m in ORDER:
        row = [sum(t[k] for t in S if t["model"] == m) for k in ("first", "final") for S in (T, O)]
        if row[0] != row[1] or row[2] != row[3]:
            print(f"| {m} | " + " | ".join(map(str, row)) + " |")
    print("\n## 95% cluster-bootstrap intervals (12 tasks, 10,000 resamples, seed 1)\n")
    print("| Group | Uptake | Uptake if the next query executed | Schema-error recurrence |\n|---|---|---|---|")
    for g, label in GROUPS:
        q = [t for t in T if t["group"] == g]
        print(f"| {label} | {interval(q, 'uptake')} | {interval(q, 'executed')} | "
              + (interval(q, "recur") if g == "self" else "- (10 cases)") + " |")
    print("\n## Bielik: first responses\n")
    first = [t["turn1"] for t in T if t["model"] == "bielik"]
    text = lambda t: t.get("response") or ""
    code = lambda t: (t.get("validation") or {}).get("code")
    print(f"- With a closing `</think>` tag: {sum('</think>' in text(t) for t in first)} of {len(first)}.")
    print("- Validator outcome: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(map(code, first)).most_common()) + ".")
    multi = [t for t in first if code(t) == "multiple_blocks"]
    blocks = lambda t: {re.sub(r"\s+", " ", q).strip().rstrip("; ").lower()
                        for q in re.findall(r"```sql\s*(.*?)```", text(t), re.S | re.I)}
    print(f"- Rejected for several SQL blocks: {len(multi)}; all blocks contain the same query in "
          f"{sum(len(blocks(t)) == 1 for t in multi)} of them.")
    q = [t for t in T if t["group"] == "self"]
    print("\n## Repeated invalid references (self-deployed models)\n")
    print(f"- Same invalid reference in the next response: {sum(t['same'] for t in q)} of {share(q, 'recur')[1]} schema errors.")


if __name__ == "__main__":
    main()
