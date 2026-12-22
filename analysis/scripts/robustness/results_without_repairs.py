"""Do the results depend on the 81 trials that were continued or replaced after the initial runs?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import csv  # noqa: E402
import random  # noqa: E402
import re  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402

from common.names import DATA, GROUPS, LOGS, MODELS, SELF  # noqa: E402
from common.report import Report, share  # noqa: E402
from common.schema_reference import invalid_reference  # noqa: E402
from common.trials import diagnostic, read, trial_dirs  # noqa: E402
from common.uptake import NOT_EXECUTED, TAKEN_UP, determined, uses  # noqa: E402


def originals():
    """(task, variant, model, repetition) -> earliest version of a repaired trial, from before any repair."""
    best = {}
    for folder in trial_dirs(LOGS / "excluded"):
        cell, rest = re.match(r"(badanie_[EMH]\d_(?:low|high)_.+?_r\d+)_(.*)", folder.name).groups()
        # a replaced run precedes the final run; then by start time and number of the repair
        key = (not folder.name.endswith("__replaced"), "_" + rest)
        if cell not in best or key < best[cell][0]:
            best[cell] = (key, folder)
    return {cell: read(folder) for cell, (_, folder) in best.items()}


def recurrences(trials):
    """For every invalid schema reference with a next response: is the next reference invalid as well?"""
    refs = [[invalid_reference(x)[0] for x in t.turns] for t in trials]
    return [b is not None for x in refs for a, b in zip(x, x[1:]) if a]


def measure(trials, key):
    if key == "recurrence":
        x = recurrences(trials)
        return sum(x), len(x)
    u = [x for x in determined(uses(trials)) if key == "uptake" or x.outcome != NOT_EXECUTED]
    return sum(x.outcome == TAKEN_UP for x in u), len(u)


def interval(trials, key, n=10000):
    """95% cluster-bootstrap interval: whole tasks are resampled, numerators and denominators are pooled (seed 1)."""
    by_task = defaultdict(list)
    for t in trials:
        by_task[t.task].append(t)
    units, rnd, out = [measure(v, key) for v in by_task.values()], random.Random(1), []
    for _ in range(n):
        s = [rnd.choice(units) for _ in units]
        if sum(b for _, b in s):
            out.append(sum(a for a, _ in s) / sum(b for _, b in s))
    out.sort()
    return f"{100 * out[int(.025 * len(out))]:.0f}-{100 * out[int(.975 * len(out))]:.0f}%"


MEASURES = {"uptake": "Correction uptake", "executed": "Uptake if the next query executed",
            "recurrence": "Schema error followed by another one"}
T, first = diagnostic(), originals()
with open(DATA / "repairs.csv", encoding="utf-8") as fh:
    repairs = list(csv.DictReader(fh))
repaired = {x["trial"] for x in repairs}
cell = lambda t: f"badanie_{t.task}_{t.variant}_{t.model}_r{t.rep}"  # noqa: E731
SETS = [("all trials, as reported", T), ("without the repaired trials", [t for t in T if t.name not in repaired]),
        (f"with the original versions of {len(first)} trials", [first.get(cell(t), t) for t in T])]

r = Report(__file__, "Results without the repaired trials",
           "Would the conclusions change without the trials that were continued or replaced after the initial runs?",
           "the table of continued or replaced trials and \"Robustness of the results\"",
           "576 diagnostic trials, 81 of which were repaired, and their original versions in `logs/excluded/`")
r.section("Repairs", f"`analysis/data/repairs.csv` lists the {len(repaired)} trials ({len(repairs)} repairs) with the reason, the "
          "turn they were continued from, and their outcome before and after.")
kinds = Counter((x["repair"], x["reason"]) for x in repairs)
r.table(["Repair", "Reason", "Repairs"], [[a, b, n] for (a, b), n in sorted(kinds.items(), key=lambda x: (x[0][0], -x[1]))])
r.section("Main results on three sets of trials")
rows = []
for name, q in SETS:
    for g in GROUPS:
        s = [t for t in q if t.group == g]
        rows.append([name, g, share(sum(t.solved for t in s), len(s))] + [share(*measure(s, k)) for k in MEASURES])
r.table(["Trials", "Models", "Final EX"] + list(MEASURES.values()), rows, "")
r.section("Models whose results changed through the repairs", "Solved trials of 72.")
rows = []
for m in MODELS:
    now, before = ([t for t in SETS[i][1] if t.model == m] for i in (0, 2))
    x = [sum(getattr(t, k) for t in q) for k in ("first_solved", "solved") for q in (before, now)]
    if x[0] != x[1] or x[2] != x[3]:
        rows.append([MODELS[m]] + x)
r.table(["Model", "Initial EX, original versions", "Initial EX, reported", "Final EX, original versions",
         "Final EX, reported"], rows)
r.section("Confidence intervals of the reported shares", "95% cluster bootstrap over the 12 tasks, 10,000 resamples, seed 1.")
r.table(["Models"] + list(MEASURES.values()),
        [[g] + ["- (10 cases)" if k == "recurrence" and g != SELF else interval([t for t in T if t.group == g], k)
                for k in MEASURES] for g in GROUPS])
r.save()
