"""Use of the 64 feedback contexts: how often, for which models, and with which wording."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collections import Counter  # noqa: E402

from common.names import GROUPS, LARGE, SELF  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import context_family, contexts_in, diagnostic, feedback_repository  # noqa: E402
from common.uptake import TAKEN_UP, determined, uses  # noqa: E402

T, U = diagnostic(), uses(diagnostic())
FAM = context_family()
r = Report(__file__, "Use of the feedback contexts", "Which feedback messages were used, how often, and for whom?",
           "the paragraph \"Semantic Feedback Protocol\" and the feedback part of section \"Threats to Validity\"")
corrections = [c for t in T for c in t.contexts if c]
rotation = Counter()
for t in T:
    prior = Counter()
    for x in t.turns:
        if x.get("feedback_source") == "operator" and x.get("feedback"):
            for cid, v in dict(contexts_in(x["feedback"])).items():
                follows = v == (t.rep - 1 + prior[cid]) % 3 + 1
                rotation["follows" if follows else "differs, later use" if prior[cid] else "differs, first use"] += 1
                prior[cid] += 1
count = lambda **kw: sum(all(getattr(u.trial, k) == v for k, v in kw.items()) for u in U)  # noqa: E731
used = {g: {u.context for u in U if u.trial.group == g} for g in GROUPS}
r.section("Overview")
r.bullets([f"{len(corrections)} corrections (executed, incorrect responses answered with contexts) with {len(U)} uses of "
           "contexts; a context repeated within one message counts once.",
           "Uses by prompt variant: " + "; ".join(f"{g} low {count(group=g, variant='low')}, high "
                                                   f"{count(group=g, variant='high')}" for g in GROUPS) + ".",
           f"Contexts used only for {LARGE} models: {len(used[LARGE] - used[SELF])}; only for {SELF} models: "
           f"{len(used[SELF] - used[LARGE])}; for both: {len(used[LARGE] & used[SELF])}.",
           f"Contexts never used: {', '.join(sorted(set(FAM) - used[LARGE] - used[SELF])) or 'none'} (CTX-063 was withdrawn as "
           "invalid and is not counted here).",
           "Rotation of the three wordings (wording r in repetition r at the first use, then the next one): "
           f"{rotation['follows']} of {rotation.total()} uses follow it; of the others, {rotation['differs, first use']} "
           f"differ at the first use and {rotation['differs, later use']} at a later one."])
r.section("Contexts per correction")
r.table(["Contexts in the message", "Corrections"], sorted(Counter(map(len, corrections)).items()))
r.section("Every context", "Uptake as defined in `correction_uptake.md`; uses that cannot be judged are left out of it. All three "
          "wordings of each message: `docs/feedback.md`.")
D, topic = determined(U), {c["id"]: c["error_description"] for c in feedback_repository()}
rows = []
for c, n in sorted(Counter(u.context for u in U).items(), key=lambda x: (-x[1], x[0])):
    cells = []
    for g in GROUPS:
        q = [u for u in D if u.context == c and u.trial.group == g]
        cells += [sum(u.context == c and u.trial.group == g for u in U), sum(u.outcome == TAKEN_UP for u in q), len(q)]
    rows.append([c, topic[c], FAM[c], n] + cells)
r.table(["Context", "Error it corrects", "Family", "Uses", "Uses, large API", "Taken up", "of", "Uses, self-deployed",
         "Taken up", "of"], rows)
r.csv(["context", "error", "family", "uses", "uses_large_api", "taken_up_large_api", "judged_large_api",
       "uses_self_deployed", "taken_up_self_deployed", "judged_self_deployed"], rows)
r.save()
