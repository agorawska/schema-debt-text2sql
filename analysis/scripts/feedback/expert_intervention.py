"""How much help of the expert do the models need?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ast  # noqa: E402

from common.names import GROUPS, MODELS, VARIANTS  # noqa: E402
from common.report import Report, fixed  # noqa: E402
from common.trials import diagnostic, executed  # noqa: E402

T = diagnostic()
ROWS = [(g, [t for t in T if t.group == g]) for g in GROUPS]
ROWS += [(f"{g}, {v}", [t for t in T if t.group == g and t.variant == v]) for g in GROUPS for v in VARIANTS]
ROWS += [(MODELS[m], [t for t in T if t.model == m]) for m in MODELS]


def expert(t):
    """Number of corrections with at least one feedback context."""
    return sum(bool(c) for c in t.contexts)


def input_tokens(turn):
    u = turn.get("usage") or {}
    if isinstance(u, str):
        try:
            u = ast.literal_eval(u)
        except (ValueError, SyntaxError):
            u = {}
    return (u.get("prompt_tokens") or u.get("prompt_token_count") or u.get("input_tokens", 0)
            + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)) or 0


ratio = lambda a, b: fixed(a / b) if b else "n/a"  # noqa: E731
r = Report(__file__, "Expert intervention", "How many expert corrections does a solved trial cost?",
           "the number of corrections in sections \"Prompt Specificity and Success Rates\", \"Robustness of the results\" and "
           "\"Threats to Validity\"")
r.section("Corrections and contexts", "An expert correction is a message with at least one feedback context; validator and "
          "engine messages are automatic and not counted. *Per solved trial*: all corrections of the row, including those in "
          "failed trials, divided by its solved trials. *Judged results*: results that matched no reference automatically and "
          "were judged by the evaluator.")
rows = []
for name, q in ROWS:
    s, x, c = sum(t.solved for t in q), sum(map(expert, q)), sum(len(k) for t in q for k in t.contexts)
    judged = sum(x.get("result_evaluation_source") == "operator_after_mismatch" for t in q for x in t.turns)
    rows.append([name, len(q), s, x, ratio(x, s), c, ratio(c, s), judged])
r.table(["Models", "Trials", "Solved", "Expert corrections", "per solved trial", "Contexts", "per solved trial",
         "Judged results"], rows, "")
r.section("Trials with and without an expert correction", "A trial in which no query executed gave the expert nothing to correct.")
r.table(["Models", "Trials with a correction", "Solved without one", "Failed without one", "No query executed"],
        [[name, f"{len(q) - len(w)}/{len(q)}", sum(t.solved for t in w), sum(not t.solved for t in w),
          sum(not any(map(executed, t.turns)) for t in q)] for name, q in ROWS for w in [[t for t in q if not expert(t)]]])
r.section("Solved trials by the number of expert corrections", "*Automatic messages only*: solved after at least one validator "
          "or engine message and no expert correction.")
r.table(["Models", "None", "of these, automatic messages only", "At most 1", "At most 2", "At most 3"],
        [[name, sum(expert(t) == 0 for t in ok), sum(expert(t) == 0 and len(t.turns) > 1 for t in ok)]
         + [sum(expert(t) <= k for t in ok) for k in (1, 2, 3)] for name, q in ROWS for ok in [[t for t in q if t.solved]]])
messages = lambda q: sum(len(t.turns) - 1 for t in q)  # noqa: E731
r.section("Expert corrections among all corrective messages")
r.bullets([f"{g}: {sum(map(expert, q))} of {messages(q)}" for g, q in ROWS[:2]])
r.section("Input tokens per solved trial", "Prompt tokens reported by the provider, summed over all turns. Each model has its own "
          "tokenizer, so the numbers are only roughly comparable.")
rows = []
for name, q in ROWS[6:]:
    n, s = sum(input_tokens(x) for t in q for x in t.turns), sum(t.solved for t in q)
    rows.append([name, f"{n:,}", s, f"{n // s:,}" if s else "n/a"])
r.table(["Model", "Input tokens", "Solved trials", "Tokens per solved trial"], rows)
r.section("Reading the numbers")
r.bullets(["The number of corrections is not a measure of working time, which was not recorded. Judging results, writing the "
           "contexts and writing the high-context prompts also take effort and are not included.",
           "Fewer trials with a correction do not always mean less reliance on the expert: trials whose queries never executed "
           "received none either (most trials of ALIA). For the self-deployed models there are more such trials with the "
           "high-context prompt."])
r.save()
