"""Does an error return in the next response?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import random  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402

from common.names import BUSINESS, FAMILIES, GROUPS, LARGE, MODELS, SCHEMA, SELF, UNLABELED  # noqa: E402
from common.report import Report, share  # noqa: E402
from common.trials import diagnostic, engine_error, executed, rejected, resent_unchanged  # noqa: E402

T = diagnostic()
n, by_model, per_task = Counter(), Counter(), defaultdict(lambda: [0, 0])
for t in T:
    for i, fams in enumerate(t.families[:-1]):
        nxt, following = t.turns[i + 1], t.families[i + 1]
        # the last, uncorrected response has no family, so a recurrence could not be seen there
        observable = executed(nxt) and following != {UNLABELED}
        # a resent incorrect query keeps its business error, although it is labeled as repeated only
        resent = observable and resent_unchanged(t.turns[i], nxt)
        for f in fams:
            again = f in following
            n[t.group, f, "all"] += 1
            n[t.group, f, "again"] += again
            n[t.group, f, "not executable"] += not executed(nxt)
            if observable:
                n[t.group, f, "observable"] += 1
                n[t.group, f, "observable again"] += again or (resent and f in BUSINESS)
            if f == SCHEMA:
                by_model[t.model, "all"] += 1
                by_model[t.model, "again"] += again
                n["next rejected"] += rejected(nxt)
                n["next other engine error"] += engine_error(nxt) and not again
                if t.group == SELF:
                    per_task[t.task][0] += again
                    per_task[t.task][1] += 1

r = Report(__file__, "Recurrence of errors", "After an error of a family, does the next response make the same kind of error?",
           "the paragraph on persisting schema errors in section \"Quantitative Error Analysis\"")
get = lambda g, f, key: sum(n[x, f, key] for x in ((g,) if g in GROUPS else GROUPS))
r.section("Same family in the next response", "Responses with a family that were followed by another response. An error of an "
          "executed query cannot be seen if the next response does not execute; the table below corrects for that.")
r.table(["Family", "all models"] + list(GROUPS),
        [[f] + [share(get(g, f, "again"), get(g, f, "all")) for g in ("all",) + GROUPS]
         for f in FAMILIES if get("all", f, "all")], "")
r.section("Business errors, if the next query executed", "Only next responses in which the error can be observed: the query "
          "executed and is not the last, unlabeled response of the trial. An incorrect query that was resent unchanged "
          "counts as a recurrence, even if the evaluator only noted that the query was unchanged.")
r.table(["Family", "Next responses", "Not executable", "Same family again (observable), all models", LARGE, SELF],
        [[f, get("all", f, "all"), get("all", f, "not executable")]
         + [share(get(g, f, "observable again"), get(g, f, "observable")) for g in ("all",) + GROUPS] for f in BUSINESS],
        "business_errors")
units, rnd, boots = [per_task[k] for k in sorted(per_task)], random.Random(1), []
for _ in range(10000):
    s = [rnd.choice(units) for _ in units]
    boots.append(sum(a for a, _ in s) / sum(b for _, b in s))
boots.sort()
r.section("Schema errors")
r.table(["Model", "Schema error followed by another one"],
        [[MODELS[m], share(by_model[m, "again"], by_model[m, "all"])] for m in MODELS])
r.bullets([f"{SELF} models: {share(n[SELF, SCHEMA, 'again'], n[SELF, SCHEMA, 'all'])}; 95% cluster-bootstrap interval over "
           f"the 12 tasks (10,000 resamples, seed 1): {100 * boots[250]:.0f}-{100 * boots[9750]:.0f}%.",
           f"All models: of the {get('all', SCHEMA, 'all')} next responses, {n['next rejected']} were rejected by the "
           f"validator and {n['next other engine error']} failed with another engine error, which can hide an invalid "
           "reference.",
           "Whether the *same* invalid name returns: `schema_errors.md`."])
r.section("Trials that started with a schema error")
start = lambda g: [t for t in T if t.group == g and SCHEMA in t.families[0]]
r.bullets([f"{g}: {sum(t.solved for t in start(g))} of {len(start(g))} solved in the end" for g in GROUPS])
r.section("How the failed trials of the self-deployed models ended")
failed = [t for t in T if t.group == SELF and not t.solved]
syntactic = [t for t in failed if t.turns[-1].get("error_type") == "syntactic"]
r.bullets([f"{len(failed)} failed trials: {len(syntactic)} ended on the syntactic budget, "
           f"{sum(SCHEMA in t.families[-1] for t in syntactic)} of them with a schema error in the last response."])
r.save()
