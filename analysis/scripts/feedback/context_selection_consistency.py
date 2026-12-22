"""Did the evaluator select the same contexts in the same situation, regardless of the model?

No manual annotation. Two corrections are in the same situation if their queries are identical after canonicalization
(table aliases replaced by table names, output aliases dropped, SELECT list sorted, formatting normalized) and the same
contexts had been selected before in both trials; disclosure is step by step, so the selection depends on them.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import itertools  # noqa: E402
import re  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402

import sqlglot  # noqa: E402
from sqlglot import exp  # noqa: E402

from common.names import GROUP_OF, GROUPS, LARGE, SELF, TASKS  # noqa: E402
from common.report import Report, share  # noqa: E402
from common.trials import context_family, diagnostic, executed  # noqa: E402

UNCHANGED = "CTX-014"  # "the query is unchanged"
KINDS = ["same model", "same group", "other group"]


def canonical(sql):
    """Canonical form of a query, or the whitespace-normalized text if it does not parse."""
    text = re.sub(r"\s+", " ", (sql or "").strip().rstrip(";")).lower()
    try:
        tree = sqlglot.parse_one(sql, read="mysql")
    except Exception:  # noqa: BLE001 - unparsable queries are compared as text
        return text
    for sel in tree.find_all(exp.Select):
        aliases = {t.alias.lower(): t.name.lower() for t in sel.find_all(exp.Table) if t.alias}
        for c in sel.find_all(exp.Column):
            if c.table and c.table.lower() in aliases:
                c.set("table", exp.to_identifier(aliases[c.table.lower()]))
    for t in tree.find_all(exp.Table):
        t.set("alias", None)
    for a in list(tree.find_all(exp.Alias)):
        if isinstance(a.parent, exp.Select):
            a.replace(a.this)
    for sel in tree.find_all(exp.Select):
        sel.set("expressions", sorted(sel.expressions, key=lambda e: e.sql()))
    tree = tree.transform(lambda n: exp.to_identifier(n.name.lower()) if isinstance(n, exp.Identifier) else n)
    return tree.sql(dialect="mysql", normalize=True).lower()


def load():
    corrections, unchanged, trials = [], [], []
    for t in diagnostic():
        given, prev = set(), None
        trial = dict(trial=t.name, task=t.task, variant=t.variant, model=t.model, group=t.group, ctx=set(), corr=[])
        trials.append(trial)
        for i, (x, cids) in enumerate(zip(t.turns, t.contexts)):
            if not executed(x):
                continue
            sql = canonical(x.get("sql"))
            if cids:
                row = dict(trial=t.name, task=t.task, variant=t.variant, model=t.model, group=t.group, turn=i + 1, sql=sql,
                           ctx=frozenset(cids), prior=frozenset(given), new=len(set(cids) - given),
                           raw=(x.get("sql") or "").lower(), label=f"{t.label} turn {i + 1}",
                           next_success=i + 1 == len(t.turns) - 1 and t.solved)
                corrections.append(row)
                trial["corr"].append(row)
                trial["ctx"] |= set(cids) - {UNCHANGED}
                if prev == sql:
                    unchanged.append(row)
                given |= set(cids)
            prev = sql
    for trial in trials:
        trial["fam"] = {context_family()[c] for c in trial["ctx"]}
    return corrections, unchanged, trials


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 1.0


def overlap(trials, groups, level):
    """Mean Jaccard similarity of trial pairs in the same configuration, by kind of pair."""
    by_cfg = defaultdict(list)
    for t in trials:
        if t["corr"] and t[level]:
            by_cfg[(t["task"], t["variant"])].append(t)
    sums, n = Counter(), Counter()
    per_task = defaultdict(lambda: [0.0, 0, 0.0, 0])
    for (task, _), v in by_cfg.items():
        for a, b in itertools.combinations(v, 2):
            kind = ("same model" if a["model"] == b["model"]
                    else "same group" if groups[a["model"]] == groups[b["model"]] else "other group")
            j = jaccard(a[level], b[level])
            sums[kind] += j
            n[kind] += 1
            if kind != "same model":
                k = 0 if kind == "same group" else 2
                per_task[task][k] += j
                per_task[task][k + 1] += 1
    return {k: (sums[k] / n[k] if n[k] else float("nan"), n[k]) for k in KINDS}, per_task


def permutation(trials, level):
    models = sorted({t["model"] for t in trials})
    real = {m: GROUP_OF[m] == LARGE for m in models}
    stat = lambda g: overlap(trials, g, level)[0]["same group"][0] - overlap(trials, g, level)[0]["other group"][0]
    observed = stat(real)
    splits = [c for c in itertools.combinations(models, 4) if models[0] in c]
    values = [stat({m: m in c for m in models}) for c in splits]
    return observed, sum(v >= observed - 1e-12 for v in values), len(values)


def intensity(rows):
    if not rows:
        return None
    return dict(n=len(rows), ctx=sum(len(r["ctx"]) for r in rows) / len(rows),
                new=sum(r["new"] for r in rows) / len(rows),
                alone=sum(r["ctx"] == {UNCHANGED} for r in rows))


names = lambda ctx: ", ".join(sorted(ctx))  # noqa: E731
corrections, unchanged, trials = load()
r = Report(__file__, "Consistency of context selection",
           "Did the evaluator, who saw which model was judged, treat the models alike?",
           "the discussion of the evaluator's choices under \"Feedback\" in section \"Threats to Validity\"")
r.text(f"Based on {len(corrections)} corrections (executed, incorrect responses answered with contexts).")

r.section("Same query after the same earlier contexts")
clusters = defaultdict(list)
for c in corrections:
    clusters[c["task"], c["sql"], c["prior"]].append(c)
n, same, situations, mismatches = Counter(), Counter(), Counter(), []
for v in clusters.values():
    if len({c["trial"] for c in v}) < 2:
        continue
    situations[frozenset(c["group"] for c in v)] += 1
    for a, b in itertools.combinations(v, 2):
        if a["trial"] == b["trial"]:
            continue
        kind = KINDS[0] if a["model"] == b["model"] else KINDS[1] if a["group"] == b["group"] else KINDS[2]
        n[kind] += 1
        same[kind] += a["ctx"] == b["ctx"]
        if a["ctx"] != b["ctx"]:
            mismatches.append([a["task"], kind, a["label"], names(a["ctx"]), b["label"], names(b["ctx"]), names(a["prior"])])
r.table(["Pair of trials", "Pairs", "Same contexts selected"], [[k, n[k], share(same[k], n[k])] for k in KINDS])
r.text(f"Situations shared by at least two trials: {sum(situations.values())} ({LARGE} models only "
       f"{situations[frozenset({LARGE})]}, {SELF} only {situations[frozenset({SELF})]}, both groups "
       f"{situations[frozenset(GROUPS)]}). The {len(mismatches)} pairs with different contexts are listed in "
       "`context_selection_consistency__different_choices.csv`.")
r.csv(["task", "pair", "first_correction", "first_contexts", "second_correction", "second_contexts", "earlier_contexts"],
      sorted(mismatches), "different_choices")

r.section("Overlap of the contexts selected for a configuration", "For every pair of trials with the same task and prompt "
          "variant: Jaccard similarity of the sets of contexts (or of their error families) selected in the two trials. "
          "CTX-014 and trials without a correction are left out.")
with_corr = [t for t in trials if t["corr"]]
real = {t["model"]: t["group"] == LARGE for t in trials}
ctx_ov, ctx_task = overlap(trials, real, "ctx")
fam_ov, _ = overlap(trials, real, "fam")
r.table(["Pair of trials", "Pairs", "Mean similarity of the contexts", "Mean similarity of the families"],
        [[k, ctx_ov[k][1], f"{ctx_ov[k][0]:.2f}", f"{fam_ov[k][0]:.2f}"] for k in KINDS])
found = []
for level, label in (("ctx", "contexts"), ("fam", "families")):
    obs, ge, m = permutation(trials, level)
    found.append(f"{label}: similarity within minus across the two groups = {obs:.3f}; {ge} of the {m} splits of the eight "
                 f"models into two groups of four give at least this value (p = {ge / m:.2f})")
r.text("Exact permutation test:")
r.bullets(found + [f"Trials with at least one correction: {len(with_corr)} of {len(trials)} (" + ", ".join(
    f"{g} {sum(t['group'] == g for t in with_corr)}" for g in GROUPS) + ")."])
r.text("By task (pairs of different models):")
rows = []
for task in TASKS:
    sg, nsg, og, nog = ctx_task[task]
    used = {g: set().union(*[t["ctx"] for t in with_corr if t["task"] == task and t["group"] == g]) for g in GROUPS}
    rows.append([task, f"{sg / nsg:.2f}" if nsg else "-", f"{og / nog:.2f}" if nog else "-",
                 len(used[LARGE] & used[SELF]), len(used[LARGE] | used[SELF])])
r.table(["Task", "Same group", "Other group", "Contexts used in both groups", "Contexts used in either"], rows)

r.section("Unchanged queries", "Corrections of a query identical to the previous executed one. CTX-014 tells the model that "
          "the query is unchanged.")
r.table(["Models", "Corrections", "CTX-014 alone", "CTX-014 and others", "Substantive contexts only"],
        [[g, len(q), sum(u["ctx"] == {UNCHANGED} for u in q), sum(UNCHANGED in u["ctx"] and len(u["ctx"]) > 1 for u in q),
          sum(UNCHANGED not in u["ctx"] for u in q)] for g in GROUPS for q in [[u for u in unchanged if u["group"] == g]]])
r.text("Corrections without CTX-014:")
r.bullets([f"{u['label']}: {names(u['ctx'])}" + (" (solved in the next turn)" if u["next_success"] else "")
           for u in unchanged if UNCHANGED not in u["ctx"]])
changed = sum(UNCHANGED in c["ctx"] for c in corrections) - sum(UNCHANGED in u["ctx"] for u in unchanged)
r.text(f"CTX-014 selected although the canonical query differed from the previous executed one: {changed}.")

r.section("CTX-028 in task M4", "The context on the acceptance of supervisors should be given only once the query uses the "
          "table `projects_keepers`. Uses of CTX-028:")
r.bullets([c["label"] + ": query " + ("uses `projects_keepers`" if "projects_keepers" in c["raw"]
                                      else "does not use `projects_keepers` (mentor column), so the context came too early")
           + (", solved in the next turn" if c["next_success"] else "")
           for c in corrections if c["task"] == "M4" and "CTX-028" in c["ctx"]])
r.text("Corrections after CTX-032 whose query still used the mentor column:")
r.bullets([f"{c['label']}: {names(c['ctx'])}" for c in corrections if c["task"] == "M4" and "CTX-032" in c["prior"]
           and "projects_keepers" not in c["raw"] and "mentor" in c["raw"]])

r.section("Amount of help per correction", "New contexts: not selected earlier in the trial.")
rows = []
for g in GROUPS:
    q = [c for c in corrections if c["group"] == g]
    firsts = [t["corr"][0]["turn"] for t in with_corr if t["group"] == g]
    for label, x in (("all corrections", q), ("without CTX-014 alone", [c for c in q if c["ctx"] != {UNCHANGED}])):
        i = intensity(x)
        rows.append([g, label, i["n"], f"{i['ctx']:.2f}", f"{i['new']:.2f}", share(i["alone"], i["n"]),
                     f"{sum(firsts) / len(firsts):.2f}" if label == "all corrections" else ""])
r.table(["Models", "Corrections", "Number", "Contexts per correction", "New contexts per correction", "CTX-014 alone",
         "Turn of the first correction"], rows)
configs = defaultdict(lambda: defaultdict(list))
for c in corrections:
    configs[c["task"], c["variant"]][c["group"]].append(c)
both = [v for v in configs.values() if v[LARGE] and v[SELF]]
r.text(f"Mean over the {len(both)} configurations in which both groups received corrections:")
rows = []
for g in GROUPS:
    vals = [intensity(v[g]) for v in both]
    rows.append([g] + [f"{sum(x[k] for x in vals) / len(vals):.2f}" for k in ("ctx", "new")]
                + [f"{100 * sum(x['alone'] / x['n'] for x in vals) / len(vals):.0f}%"])
r.table(["Models", "Contexts per correction", "New contexts per correction", "CTX-014 alone"], rows)
r.save()
