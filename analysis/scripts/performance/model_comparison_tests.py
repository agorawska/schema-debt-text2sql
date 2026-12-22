"""Are the differences between the models larger than chance? Confidence intervals and tests of final EX."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import random  # noqa: E402
from collections import defaultdict  # noqa: E402

from common.names import EUROPEAN, MODELS, REFERENCES  # noqa: E402
from common.report import Report  # noqa: E402
from common.stats import holm, sign_test  # noqa: E402
from common.trials import diagnostic  # noqa: E402

T = diagnostic()
REPS, SEED = 10000, 1
r = Report(__file__, "Tests of the differences between models",
           "Which models differ from the two reference models, given only 12 tasks?",
           "the sign tests and confidence intervals in section \"Multi-turn Resolution Rate and Execution Accuracy\"")

r.section("Confidence intervals", f"Cluster bootstrap: the 12 tasks are resampled with their 6 trials each ({REPS:,} "
          f"resamples, seed {SEED}).")
tasks, rng, rows = sorted({t.task for t in T}), random.Random(SEED), {}
# the order of the models fixes the random numbers each of them gets
for m in ("mistral-large", "devstral", "eurollm", "alia", "bielik", "pllum", "claude", "gemini-flash"):
    per_task = {k: [(t.first_solved, t.solved) for t in T if t.model == m and t.task == k] for k in tasks}
    cells = []
    for i in (0, 1):
        point = sum(v[i] for q in per_task.values() for v in q) / 72
        boots = sorted(sum(v[i] for k in [rng.choice(tasks) for _ in tasks] for v in per_task[k]) / 72 for _ in range(REPS))
        cells += [f"{100 * point:.1f}%", f"{100 * boots[int(.025 * REPS)]:.1f}-{100 * boots[int(.975 * REPS) - 1]:.1f}%"]
    rows[m] = [MODELS[m]] + cells + [f"{sum(all(v[1] for v in q) for q in per_task.values())}/12"]
r.table(["Model", "Initial EX", "95% interval", "Final EX", "95% interval", "Tasks solved in all 6 trials"],
        [rows[m] for m in MODELS], "intervals")

r.section("Sign tests against the reference models (used in the paper)",
          "Both references solved every trial, so the comparison with either is the same. A task or configuration counts "
          "against a model if the model solved a smaller share of its trials. Holm correction over the six European "
          "models.")


def solved_share(model, unit):
    d = defaultdict(list)
    for t in T:
        if t.model == model:
            d[t.task if unit == "task" else t.config].append(t.solved)
    return {k: sum(v) / len(v) for k, v in d.items()}


table = []
for unit, n in (("task", 12), ("configuration", 24)):
    ref, found = solved_share("claude", unit), []
    for m in EUROPEAN:
        own = solved_share(m, unit)
        worse, better = sum(own[k] < ref[k] for k in ref), sum(own[k] > ref[k] for k in ref)
        found.append((m, worse, better, sign_test(better, worse + better)))
    for (m, worse, better, p), adjusted in zip(found, holm([x[3] for x in found])):
        table.append([f"{unit} (n = {n})", MODELS[m], worse, better, f"{p:.3g}", f"{adjusted:.3g}"])
r.table(["Unit", "Model", "Units worse than the reference", "Units better", "p", "Adjusted p"], table, "")
fewest = next(k for k in range(1, 13) if sign_test(0, k) < 0.05)
r.text("**A p-value that is not significant does not show that two models are equal.** The sign test uses only the units with "
       f"different shares. Even without correction, p < 0.05 needs at least {fewest} of them, all in the same direction "
       f"(p = {sign_test(0, fewest):.3g}). With one differing task, as for Mistral Large, p is always 1.")

r.section("Supplementary: McNemar tests over single trials (not used in the paper)",
          "**Do not read these p-values as evidence of a difference.** The test treats all 72 trials of a model as "
          "independent, but trials of the same task are not, so the p-values are too small. For example, all six failures "
          "of Mistral Large come from one task (M1): one difficulty counted six times. This gives p = 0.031, or 0.0625 "
          "after the Holm correction, but p = 1 in the test over tasks. The paper therefore relies on the sign tests above. "
          "Holm correction over the six European models, separately for each reference.")
final = {(t.model, t.task, t.variant, t.rep): t.solved for t in T}
found = {}
for ref in REFERENCES:
    counts = []
    for m in EUROPEAN:
        pairs = [(v, final[(ref,) + k[1:]]) for k, v in final.items() if k[0] == m]
        counts.append((sum(a and not b for a, b in pairs), sum(b and not a for a, b in pairs)))
    ps = [sign_test(own, own + other) for own, other in counts]
    for m, (own, other), p, adjusted in zip(EUROPEAN, counts, ps, holm(ps)):
        found[m, ref] = [MODELS[m], MODELS[ref], own, other, f"{p:.3g}", f"{adjusted:.3g}"]
r.table(["Model", "Reference", "Only the model correct", "Only the reference correct", "p", "Adjusted p"],
        [found[m, ref] for m in EUROPEAN for ref in REFERENCES])
r.save()
