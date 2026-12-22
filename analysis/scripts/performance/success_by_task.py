"""Successful trials per task."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.names import DIFFICULTY, GROUPS, LARGE, MODELS, SELF, TASKS, VARIANTS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import diagnostic  # noqa: E402

T = diagnostic()
count = lambda key, **kw: sum(getattr(t, key) for t in T if all(getattr(t, k) == v for k, v in kw.items()))
r = Report(__file__, "Success by task", "Which tasks are difficult, at once and with feedback?",
           "the figure \"Successful trials per task\" and section \"Success by Task Complexity\"")
r.csv(["model", "task", "variant", "trials", "solved_by_first_response", "solved"],
      [[MODELS[m], k, v, 3, count("first_solved", model=m, task=k, variant=v), count("solved", model=m, task=k, variant=v)]
       for m in MODELS for k in TASKS for v in VARIANTS])
r.section("Solved trials per model and task", "Of 6 trials: two prompt variants, three repetitions.")
r.table(["Model"] + TASKS + ["All (72)"],
        [[MODELS[m]] + [count("solved", model=m, task=k) for k in TASKS] + [count("solved", model=m)] for m in MODELS])
r.section("All models together")
r.table(["Trials"] + TASKS,
        [["Solved by the first response (of 48)"] + [count("first_solved", task=k) for k in TASKS],
         ["Solved in the end (of 48)"] + [count("solved", task=k) for k in TASKS],
         [f"Solved in the end, {LARGE} (of 24)"] + [count("solved", task=k, group=LARGE) for k in TASKS],
         [f"Solved in the end, {SELF} (of 24)"] + [count("solved", task=k, group=SELF) for k in TASKS]])
r.section("First responses that solved the task, by prompt variant", "Of 12 trials per cell.")
r.table(["Models", "Prompt"] + TASKS + ["All (144)"],
        [[g, v] + [count("first_solved", task=k, variant=v, group=g) for k in TASKS]
         + [count("first_solved", variant=v, group=g)] for g in GROUPS for v in VARIANTS])
r.section("By difficulty group")
of = lambda key, d, g=None: sum(getattr(t, key) for t in T if t.task[0] == d and g in (None, t.group))
r.table(["Tasks", "Solved by the first response (of 192)", f"Solved, {LARGE} (of 96)", f"Solved, {SELF} (of 96)"],
        [[f"{d}1-{d}4 ({name})", of("first_solved", d), of("solved", d, LARGE), of("solved", d, SELF)]
         for d, name in DIFFICULTY.items()])
none = [k for k in TASKS if not count("first_solved", task=k, variant="low")]
q = [t for t in T if t.task in none and t.variant == "low" and t.group == LARGE and not t.first_solved]
r.section("Tasks that no model solved at once with the low-context prompt")
r.bullets([f"{len(none)} of 12: {', '.join(none)}. The {LARGE} models solved {sum(t.solved for t in q)} of these "
           f"{len(q)} trials after feedback."])
r.save()
