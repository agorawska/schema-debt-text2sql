"""Agreement of the three repetitions of each task-prompt configuration."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collections import defaultdict  # noqa: E402

from common.names import MODELS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import diagnostic  # noqa: E402

r = Report(__file__, "Consistency across repetitions",
           "Do the three repetitions of a configuration lead to the same outcome?",
           "section \"Behavioral Consistency and Conversational Correction\"")
rows = []
for m in MODELS:
    configs = defaultdict(list)
    for t in diagnostic():
        if t.model == m:
            configs[t.config].append(t)
    same = lambda key: sum(len({key(t) for t in v}) == 1 for v in configs.values())
    failed = [v for v in configs.values() if any(t.families[0] for t in v)]
    rows.append([MODELS[m], same(lambda t: t.first_solved), same(lambda t: t.solved), same(lambda t: len(t.turns)),
                 sum(len({frozenset(t.families[0]) for t in v}) == 1 for v in failed), len(failed)])
r.section("Configurations in which all three repetitions agree", "Of 24 configurations (task and prompt variant) per "
          "model. The error families are compared only in configurations in which at least one first response failed.")
r.table(["Model", "Same first-attempt outcome", "Same final outcome", "Same number of turns",
         "Same error families in the first response", "of configurations with a failed first response"],
        rows + [["All models (192)"] + [sum(x[i] for x in rows) for i in range(1, 6)]], "")
r.save()
