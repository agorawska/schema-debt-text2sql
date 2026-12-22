"""Does a second person, who sees neither the model nor the evaluator's choice, select the same contexts?

The choices of the first author are in blind_review/contexts/choices.csv; the evaluator's choices are read from the logs.
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "analysis" / "scripts"), str(REPO / "blind_review" / "contexts")]

import csv  # noqa: E402
from collections import Counter  # noqa: E402
from dataclasses import dataclass  # noqa: E402

import draw_sample  # noqa: E402
from common.names import BUSINESS, GROUPS, LARGE, MODELS, SELF  # noqa: E402
from common.report import Report, share  # noqa: E402
from common.trials import context_family, contexts_in  # noqa: E402

# contexts that state the same rule in different words
SAME_RULE = {"CTX-002": "CTX-016", "CTX-023": "CTX-054", "CTX-058": "CTX-001"}
KINDS = ["same contexts", "evaluator gave an additional context", "first author chose a context given in a later turn",
         "first author chose a context never given in the trial"]


def merged(contexts):
    return {SAME_RULE.get(c, c) for c in contexts}


def business(contexts):
    return {c for c in merged(contexts) if context_family()[c] in BUSINESS}


@dataclass
class Item:
    number: int
    trial: object
    turn: int
    evaluator: set
    author: set
    later: set          # contexts given in later turns, merged

    @property
    def kind(self):
        added = merged(self.author) - merged(self.evaluator)
        if not added:
            return KINDS[0] if merged(self.author) == merged(self.evaluator) else KINDS[1]
        return KINDS[2] if added <= self.later else KINDS[3]


def items():
    with open(REPO / "blind_review" / "contexts" / "choices.csv", encoding="utf-8", newline="") as fh:
        choices = {int(r["item"]): set(r["contexts"].split()) for r in csv.DictReader(fh)}
    out = []
    for n, (t, i) in enumerate(draw_sample.sample(), 1):
        later = {c for x in t.turns[i + 1:] if x.get("feedback_source") == "operator" and x.get("feedback")
                 for c, _ in contexts_in(x["feedback"])}
        out.append(Item(n, t, i + 1, set(t.contexts[i]), choices[n], merged(later)))
    assert len(choices) == len(out)
    return out


def agreement(rows, view=merged):
    pairs = [(view(x.evaluator), view(x.author)) for x in rows]
    return dict(n=len(rows), same=sum(e == a for e, a in pairs), overlap=sum(bool(e & a) for e, a in pairs),
                common=sum(len(e & a) for e, a in pairs), evaluator=sum(len(e) for e, _ in pairs),
                author=sum(len(a) for _, a in pairs))


def groups(rows):
    return [("all models", rows)] + [(g, [x for x in rows if x.trial.group == g]) for g in GROUPS]


def report():
    rows = items()
    r = Report(__file__, "Blind review of the selected contexts",
               "Does a second person, who sees neither the model nor the evaluator's choice, select the same contexts?",
               'the re-selection of contexts by the first author, under "Feedback" in section "Threats to Validity"',
               f"a random sample of {len(rows)} of the {len(draw_sample.population())} first corrections of the diagnostic "
               f"trials ({', '.join(f'{len(v)} {g}' for g, v in groups(rows)[1:])}); materials in `blind_review/contexts/`")
    full, exact = agreement(rows), agreement(rows, set)
    r.text(f"The first author's selection contained {share(full['common'], full['evaluator'])} of the evaluator's contexts. The two "
           f"sets were the same in {share(full['same'], full['n'])} of the items, and their business-rule contexts in "
           f"{share(agreement(rows, business)['same'], len(rows))}. **These numbers of the paper count two contexts that state the "
           f"same rule as one**; with exact identifiers they are {share(exact['common'], exact['evaluator'])}, "
           f"{share(exact['same'], exact['n'])} and "
           f"{share(sum({c for c in x.evaluator if context_family()[c] in BUSINESS} == {c for c in x.author if context_family()[c] in BUSINESS} for x in rows), len(rows))}.")

    r.section("Agreement")
    head = ["Models", "Items", "Same contexts", "At least one in common", "Evaluator's contexts also chosen by the first author",
            "First author's contexts also chosen by the evaluator"]
    line = lambda label, a: [label, a["n"], share(a["same"], a["n"]), share(a["overlap"], a["n"]),  # noqa: E731
                             share(a["common"], a["evaluator"], 1), share(a["common"], a["author"], 1)]
    r.text("Contexts that state the same rule count as one (the numbers of the paper):")
    r.table(head, [line(g, agreement(v)) for g, v in groups(rows)])
    r.text("Exact identifiers:")
    r.table(head, [line(g, agreement(v, set)) for g, v in groups(rows)])
    r.text(f"Business-rule contexts only (families {', '.join(BUSINESS)}), same rule counted as one; an item without such a "
           "context on both sides counts as the same:")
    r.table(head, [line(g, agreement(v, business)) for g, v in groups(rows)])
    r.text("By model, same rule counted as one:")
    r.table(head, [line(name, agreement([x for x in rows if x.trial.model == m])) for m, name in MODELS.items()])

    r.section("Contexts that state the same rule")
    link = lambda c: f"[{c}](../../../docs/feedback.md#{c.lower()})"  # noqa: E731
    changed = [x for x in rows if x.evaluator & x.author != x.evaluator
               and len(merged(x.evaluator) & merged(x.author)) > len(x.evaluator & x.author)]
    used = Counter(c for x in changed for c in x.evaluator - x.author if c in SAME_RULE)
    r.bullets([f"{link('CTX-002')} and {link('CTX-016')}: the edition of a project follows from its completion date.",
               f"{link('CTX-023')} and {link('CTX-054')}: a user can have several login methods.",
               f"{link('CTX-058')} and {link('CTX-001')}: no effect, because CTX-058 was chosen in no item."])
    r.text(f"Counting them as one changes {len(changed)} items ({', '.join(str(x.number) for x in changed)}): the evaluator chose "
           + " and ".join(f"{c} in {n}" for c, n in sorted(used.items())) + ", the first author the other context of the pair.")

    r.section("Did the differences matter for the trials?", "Same rule counted as one. An item with several differences is counted "
              "in the last row that applies.")
    r.table(["Difference"] + [f"{g}: {what}" for g in GROUPS for what in ("items", "solved trials")],
            [[k] + [n for g in GROUPS for q in [[x for x in rows if x.kind == k and x.trial.group == g]]
                    for n in (len(q), sum(x.trial.solved for x in q))] for k in KINDS])
    added = {g: [(c, c in x.later) for x in v for c in merged(x.author) - merged(x.evaluator)] for g, v in groups(rows)}
    missed = {g: sum(len(merged(x.evaluator) - merged(x.author)) for x in v) for g, v in groups(rows)}
    r.table(["Models", "Contexts chosen by both", "Only by the evaluator", "Only by the first author", "of these, given in a later turn"],
            [[g, agreement(v)["common"], missed[g], len(added[g]), sum(later for _, later in added[g])] for g, v in groups(rows)])
    a, b = (agreement([x for x in rows if x.trial.group == g]) for g in (LARGE, SELF))
    unsolved = [x.number for x in rows if x.kind == KINDS[3] and not x.trial.solved]
    r.bullets([f"In the sampled turns, the evaluator gave the {LARGE} models {a['evaluator']} contexts, and the first author chose "
               f"{a['author']}; for the {SELF} models {b['evaluator']} and {b['author']}. The sample therefore does not show that the "
               f"evaluator helped the {LARGE} models more.",
               f"In {len(unsolved)} unsolved trials (items {', '.join(map(str, unsolved))}), the first author chose a context that the "
               "evaluator never gave. The logs cannot show whether it would have changed the outcome."])

    r.section("Limits")
    queries = Counter((x.trial.turns[x.turn - 1].get("sql") or "").strip() for x in rows)
    r.bullets(["The first author worked with the query results of the production database. The published items show the results of "
               "the synthetic database.",
               f"The {len(rows)} items contain {len(queries)} distinct queries, because trials can produce the same query.",
               "The reviewer is an author of the paper, not an independent expert."])
    names = lambda s: " ".join(sorted(s))  # noqa: E731
    r.csv(["item", "task", "prompt", "model", "group", "repetition", "turn", "solved", "evaluator_contexts", "first_author_contexts",
           "same_contexts_exact", "same_contexts", "same_business_contexts", "difference", "folder"],
          [[x.number, x.trial.task, x.trial.variant, MODELS[x.trial.model], x.trial.group, x.trial.rep, x.turn, int(x.trial.solved),
            names(x.evaluator), names(x.author), int(x.evaluator == x.author), int(merged(x.evaluator) == merged(x.author)),
            int(business(x.evaluator) == business(x.author)), x.kind, x.trial.folder.relative_to(REPO / "logs").as_posix()]
           for x in rows])
    r.save()


if __name__ == "__main__":
    report()
