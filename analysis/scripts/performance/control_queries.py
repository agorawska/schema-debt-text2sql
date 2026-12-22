"""Results of the control queries C1-C4."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collections import Counter  # noqa: E402

from common.names import CONTROL_TASKS, MODELS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import control, engine_error, executed, rejected  # noqa: E402

T = control()
r = Report(__file__, "Control queries",
           "Can every model, as served in the study, answer simple questions over the same DDL?",
           "section \"Control Queries\"",
           "192 control trials (4 queries C1-C4 without schema debt, 2 prompt variants, 3 repetitions, 8 models)")
rows = []
for m in MODELS:
    q = [t for t in T if t.model == m]
    rows.append([MODELS[m]] + [sum(t.solved for t in q if t.task == k) for k in CONTROL_TASKS]
                + [sum(t.solved for t in q), sum(t.first_solved for t in q)])
r.section("Solved trials", "Of 6 per query and of 24 per model. The protocol is that of the diagnostic tasks: full DDL, "
          "system prompt, validator, error budget.")
r.table(["Model"] + CONTROL_TASKS + ["All", "Solved by the first response"],
        rows + [["All models"] + [sum(x[i] for x in rows) for i in range(1, 7)]], "")
turns = [(t, x) for t in T for x in t.turns]
by = lambda pred: ", ".join(f"{MODELS[m]} {n}" for m, n in Counter(t.model for t, x in turns if pred(x)).most_common())
accepted = Counter((MODELS[t.model], f"{t.task}_{t.variant}") for t in T
                   if t.solved and t.turns[-1].get("result_evaluation_source") == "operator_after_mismatch")
used = Counter((c, MODELS[t.model], t.task) for t in T for cs in t.contexts for c in cs)
r.section("Turns")
r.bullets([f"{len(turns)} turns: {sum(rejected(x) for _, x in turns)} rejected by the validator ({by(rejected)}), "
           f"{sum(engine_error(x) for _, x in turns)} engine errors ({by(engine_error)}), "
           f"{sum(executed(x) for _, x in turns)} executed.",
           "Accepted by the evaluator despite an automatic mismatch: "
           + ", ".join(f"{m} {k} {n}" for (m, k), n in accepted.items()) + ". They return the category identifier "
           "instead of its name.",
           "Feedback contexts used: " + ", ".join(f"{c} {n} ({m}, {k})" for (c, m, k), n in used.most_common()) + ".",
           "Unsolved: " + ", ".join(f"{t.label} ({t.status})" for t in T if not t.solved) + "."])
r.section("Excluded first version", "A first version of the high-context prompts named tables and columns. Its 96 trials "
          "were excluded (not published), and the variant was rerun with prompts that, as in the diagnostic tasks, "
          "contain no schema identifiers.")
r.save()
