"""Main results per model: valid SQL, execution accuracy, recovery, turns and errors."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re  # noqa: E402
from collections import defaultdict  # noqa: E402

from common.names import GROUP_OF, GROUPS, MODELS  # noqa: E402
from common.report import Report, fixed, percent, share  # noqa: E402
from common.trials import diagnostic, engine_error, executed, rejected  # noqa: E402

T = diagnostic()


def not_executable(turn):
    return rejected(turn) or engine_error(turn)


def wrong_result(turn):
    return executed(turn) and turn.get("result_matches") is False


def summary(model):
    q = [t for t in T if t.model == model]
    solved = [t for t in q if t.solved]
    configs = defaultdict(list)
    for t in q:
        configs[t.config].append(t.solved)
    low_high = lambda key: [sum(getattr(t, key) for t in q if t.variant == v) for v in ("low", "high")]
    return dict(
        model=MODELS[model], group=GROUP_OF[model], trials=len(q),
        initial_valid_sql=sum(executed(t.turns[0]) for t in q),
        initial_ex=sum(t.first_solved for t in q), initial_ex_low=low_high("first_solved")[0],
        initial_ex_high=low_high("first_solved")[1],
        final_ex=len(solved), final_ex_low=low_high("solved")[0], final_ex_high=low_high("solved")[1],
        solved_after_feedback=len(solved) - sum(t.first_solved for t in q), unsolved=len(q) - len(solved),
        avg_turns=sum(len(t.turns) for t in q) / len(q),
        avg_turns_solved=sum(len(t.turns) for t in solved) / len(solved) if solved else None,
        syntactic_errors_per_trial=sum(not_executable(x) for t in q for x in t.turns) / len(q),
        semantic_errors_per_trial=sum(wrong_result(x) for t in q for x in t.turns) / len(q),
        configs_solved_3_of_3=sum(all(v) for v in configs.values()),
        configs_solved_at_least_1_of_3=sum(any(v) for v in configs.values()),
        unsolved_on_syntactic_budget=sum(not t.solved and not_executable(t.turns[-1]) for t in q))


r = Report(__file__, "Performance per model",
           "How often does each model solve a task, at once and with feedback, and how many turns and errors does it take?",
           "the main performance table (\"Conversational Text-to-SQL performance per model\"), the outcome bars of the "
           "figure \"Outcomes and errors per model\", and the section on the Multi-turn Resolution Rate")
S = [summary(m) for m in MODELS]
r.csv(list(S[0]), [["" if v is None else round(v, 4) if isinstance(v, float) else v for v in s.values()] for s in S])

r.section("Main table", "72 trials per model. *Initial*: first response of a trial; *final*: last response within the "
          "error budget. EX: execution accuracy. Low / high: solved trials per prompt variant (of 36). A configuration "
          "is a task with a prompt variant (24 per model, three repetitions each).")
k = lambda n: f"{n} ({percent(n, 72, 1)})"
r.table(["Model", "Initial valid SQL", "Initial EX", "Initial EX low / high", "Final EX", "Final EX low / high",
         "Avg. turns", "Avg. turns (solved)", "Syntactic errors per trial", "Semantic errors per trial",
         "Configurations solved 3/3", "Configurations solved at least 1/3"],
        [[s["model"], k(s["initial_valid_sql"]), k(s["initial_ex"]), f"{s['initial_ex_low']} / {s['initial_ex_high']}",
          k(s["final_ex"]), f"{s['final_ex_low']} / {s['final_ex_high']}", fixed(s["avg_turns"]),
          fixed(s["avg_turns_solved"]) if s["avg_turns_solved"] else "n/a", fixed(s["syntactic_errors_per_trial"]),
          fixed(s["semantic_errors_per_trial"]), s["configs_solved_3_of_3"], s["configs_solved_at_least_1_of_3"]] for s in S])

r.section("Outcome of the trials and recovery",
          "Multi-turn Resolution Rate: share of failed first attempts that were solved with feedback.")
r.table(["Model", "Solved by the first response", "Solved after feedback", "Unsolved", "Multi-turn Resolution Rate",
         "Unsolved, ended on the syntactic budget"],
        [[s["model"], s["initial_ex"], s["solved_after_feedback"], s["unsolved"],
          share(s["solved_after_feedback"], 72 - s["initial_ex"], 1), f"{s['unsolved_on_syntactic_budget']}/{s['unsolved']}"]
         for s in S])

r.section("Recovery by the kind of the first error",
          "A trial whose first query executed but was incorrect started with expert feedback; a trial whose first response "
          "did not execute started with an automatic error message.")
rows = []
for g in GROUPS:
    q = [t for t in T if t.group == g and not t.first_solved]
    wrong, failed = [t for t in q if executed(t.turns[0])], [t for t in q if not executed(t.turns[0])]
    rows.append([g, share(sum(t.solved for t in wrong), len(wrong)), share(sum(t.solved for t in failed), len(failed))])
r.table(["Models", "First query incorrect: solved in the end", "First response not executable: solved in the end"], rows)
r.section("Turns with reasoning", "Responses for which the provider reported reasoning tokens. For the other models none were reported; "
          "Bielik leaked reasoning tags in some responses (`../errors/response_patterns.md`).")
REASONED = re.compile(r"(thoughts_token_count|thinking_tokens|reasoning_tokens)'?\"?: ?[1-9]")
r.bullets([f"{MODELS[m]}: {k} of {len(x)}" for m in MODELS for x in [[x for t in T if t.model == m for x in t.turns]]
           for k in [sum(bool(REASONED.search(str(x.get("usage")))) for x in x)] if k])
r.section("Totals")
r.bullets([f"{g}: {sum(t.first_solved for t in T if t.group == g)} of 288 trials solved at once, "
           f"{sum(t.solved for t in T if t.group == g)} in the end" for g in GROUPS])
r.save()
