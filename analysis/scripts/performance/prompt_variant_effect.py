"""Effect of the prompt variant (low- vs. high-context) on success."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.names import LARGE, MODELS, SELF, TASKS, VARIANTS  # noqa: E402
from common.report import Report, fixed  # noqa: E402
from common.stats import sign_test, task_test  # noqa: E402
from common.trials import diagnostic  # noqa: E402

T = diagnostic()
SETS = [(LARGE, [t for t in T if t.group == LARGE]), (SELF, [t for t in T if t.group == SELF]), ("all models", T)]
count = lambda q, key, **kw: sum(getattr(t, key) for t in q if all(getattr(t, k) == v for k, v in kw.items()))
r = Report(__file__, "Effect of the prompt variant",
           "How much does a high-context prompt help, and does it help both model groups?",
           "section \"Prompt Specificity and Success Rates\"")

r.section("Solved trials and turns by prompt variant", "Of 36 trials per model and variant, 144 per group and variant.")
rows = []
for name, q in [(MODELS[m], [t for t in T if t.model == m]) for m in MODELS] + SETS:
    turns = [sum(len(t.turns) for t in q if t.variant == v) / (len(q) / 2) for v in VARIANTS]
    rows.append([name] + [count(q, key, variant=v) for key in ("first_solved", "solved") for v in VARIANTS]
                + [fixed(x) for x in turns])
r.table(["Models", "Solved by the first response, low", "high", "Solved in the end, low", "high", "Avg. turns, low", "high"],
        rows)
r.csv(["models", "first_solved_low", "first_solved_high", "solved_low", "solved_high", "avg_turns_low", "avg_turns_high"], rows)

r.section("Sign test: first responses, high vs. low context (used in the paper)",
          "Units: tasks (12), or pairs of model and task.")
rows = []
for name, q in SETS:
    for unit in ("task", "model and task"):
        groups = [q] if unit == "task" else [[t for t in q if t.model == m] for m in {t.model for t in q}]
        diff = [count(s, "first_solved", task=k, variant="high") - count(s, "first_solved", task=k, variant="low")
                for s in groups for k in TASKS]
        up, down = sum(x > 0 for x in diff), sum(x < 0 for x in diff)
        rows.append([name, unit, up, down, f"{sign_test(up, up + down):.3g}"])
r.table(["Models", "Unit", "High-context better", "Low-context better", "p"], rows)

r.section("Do the large API models gain more than the self-deployed models?",
          "Correct first responses per task (of 12). Gain: high minus low. Exploratory, not corrected for multiple tests.")
rows, gain = [], {}
for g, q in SETS[:2]:
    low, high = ([count(q, "first_solved", task=k, variant=v) for k in TASKS] for v in VARIANTS)
    gain[g] = [h - x for h, x in zip(high, low)]
    rows += [[g, "low"] + low + [f"{sum(low)}/144"], [g, "high"] + high + [f"{sum(high)}/144"]]
diff = [a - b for a, b in zip(gain[LARGE], gain[SELF])]
r.table(["Models", "Prompt"] + TASKS + ["All"], rows + [["difference in gains", ""] + [f"{x:+d}" for x in diff] + [""]])
without_one = [100 * (sum(diff) - x) / 11 / 12 for x in diff]
r.text(f"Difference in gains: {task_test(diff, 12)}. Leaving out one task: {min(without_one):.1f} to "
       f"{max(without_one):.1f} pp.")

r.section("Supplementary: McNemar tests over single trials (not used in the paper)",
          "Pairs of trials with the same model, task and repetition. The repetitions are not independent, so these "
          "p-values are too small; the paper relies on the tests over tasks above.")
rows = []
for key, label in (("first_solved", "first response"), ("solved", "final")):
    for name, q in SETS:
        by = {(t.model, t.task, t.rep, t.variant): getattr(t, key) for t in q}
        pairs = [(v, by[k[:3] + ("low",)]) for k, v in by.items() if k[3] == "high"]
        up, down = sum(a and not b for a, b in pairs), sum(b and not a for a, b in pairs)
        rows.append([label, name, up, down, f"{sign_test(up, up + down):.3g}"])
r.table(["Outcome", "Models", "Only high-context correct", "Only low-context correct", "p"], rows)
r.save()
