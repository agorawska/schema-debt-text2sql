"""Successful trials by the number of turns used."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collections import Counter  # noqa: E402

from common.names import GROUPS, MODELS, SELF, VARIANTS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import diagnostic  # noqa: E402

T = diagnostic()
solved_by = lambda q, k: sum(t.solved and len(t.turns) <= k for t in q)
r = Report(__file__, "Success by turn", "How quickly do the models reach a correct result?",
           "section \"Success Across Correction Turns\"")
r.section("Solved trials by turn, per model", "Cumulative, of 72 trials. Turn 1 is the initial response; no trial has "
          "more than seven turns.")
r.table(["Model"] + [f"Turn {k}" for k in range(1, 8)],
        [[MODELS[m]] + [solved_by([t for t in T if t.model == m], k) for k in range(1, 8)] for m in MODELS], "")
r.section("Solved trials by turn, per model group and prompt variant", "Cumulative, of 144 trials.")
r.table(["Models", "Prompt"] + [f"Turn {k}" for k in range(1, 8)],
        [[g, v] + [solved_by([t for t in T if t.group == g and t.variant == v], k) for k in range(1, 8)]
         for g in GROUPS for v in VARIANTS])
late = [t for t in T if t.group == SELF and len(t.turns) >= 4]
won = Counter(MODELS[t.model] for t in late if t.solved)
r.section("Long conversations of the self-deployed models")
r.bullets([f"Trials that reached turn 4: {len(late)}, with {sum(len(t.turns) - 3 for t in late)} turns from turn 4 onward.",
           f"Solved at turn 4 or later: {sum(won.values())} (" + ", ".join(f"{m} {n}" for m, n in won.most_common()) + ")."])
r.save()
