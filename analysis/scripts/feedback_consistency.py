"""Consistency of the evaluator's context selection across trials.

The evaluator saw which model produced a response. This script checks, without any manual annotation,
whether the same situation received the same correction regardless of the model:

A. Same situation: two corrections in different trials of the same task whose queries are identical after
   canonicalization (sqlglot: table aliases replaced by table names, output aliases dropped, SELECT list
   sorted, identifiers and formatting normalized) and that were preceded by the same set of contexts in their
   trials (step-by-step disclosure makes the selection depend on what was already given). Pairs are split
   into the same model (other repetition), another model of the same group, and the other group.
B. Unchanged query: an executed, incorrect response identical (canonically) to the previous executed
   response of the trial. The policy is to select CTX-014 ("the query is unchanged"); counted per group
   as CTX-014 alone, CTX-014 with other contexts, or other contexts without CTX-014 (with the trials solved
   in the next turn).

C. CTX-028 in M4: whether the query already used projects_keepers when the context was selected, and the
   contexts selected for queries that still used the mentor column after CTX-032.
D. Overlap per configuration: for every pair of trials of the same task and prompt variant, the Jaccard
   similarity of the contexts selected in the two trials (CTX-014 excluded), at the level of contexts and of
   error families; trials without a correction are left out. Pairs are split as in A. An exact permutation
   test over all 35 splits of the eight models into two groups of four asks whether the overlap within the
   real groups exceeds the overlap across them more than for an arbitrary split.
E. Intensity of help per group: contexts and new contexts (not selected earlier in the trial) per correction,
   corrections with CTX-014 alone, turn of the first correction; pooled and as the mean over configurations
   in which both groups received corrections.

Groups: the four large API models and the four self-deployed models. Mismatching pairs are listed.
Usage: python -I analysis/scripts/feedback_consistency.py > analysis/results/feedback_consistency.md
"""
import collections
import glob
import itertools
import json
import os
import re
import sys

import sqlglot
from sqlglot import exp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import error_families as E  # noqa: E402
from paths import LOGS  # noqa: E402

LARGE = {"mistral-large", "devstral", "claude", "gemini-flash"}
UNCHANGED = "CTX-014"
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
    cf, eng, ann = E.load_maps()
    corrections, unchanged, trials = [], [], []
    for f in sorted(glob.glob(os.path.join(LOGS, "badanie_[EMH]*", "state.json"))):
        name = os.path.basename(os.path.dirname(f))
        task, var, model, rep = re.match(r"badanie_([EMH]\d)_(low|high)_(.+?)_r(\d+)_", name).groups()
        group = "large" if model in LARGE else "self"
        given, prev = set(), None
        trial = dict(trial=name, task=task, variant=var, model=model, group=group, ctx=set(), corr=[])
        trials.append(trial)
        state = json.load(open(f, encoding="utf-8"))
        turns, status = state["turns"], state["status"]
        for i, t in enumerate(turns):
            _, cids = E.turn_families(t, cf, eng, ann)
            if t.get("compiled") is not True:
                continue
            sql = canonical(t.get("sql"))
            if t.get("feedback_source") == "operator" and cids:
                row = dict(trial=name, task=task, variant=var, model=model, rep=rep, group=group, turn=i + 1,
                           sql=sql, ctx=frozenset(cids), prior=frozenset(given))
                row["new"] = len(set(cids) - given)
                row["raw"] = (t.get("sql") or "").lower()
                row["next_success"] = i + 1 == len(turns) - 1 and status == "success"
                corrections.append(row)
                trial["corr"].append(row)
                trial["ctx"] |= set(cids) - {UNCHANGED}
                if prev == sql:
                    unchanged.append(row)
                given |= set(cids)
            prev = sql
    return corrections, unchanged, trials, cf


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 1.0


def overlap(trials, groups, level):
    """Mean Jaccard similarity of trial pairs in the same configuration, by kind of pair."""
    by_cfg = collections.defaultdict(list)
    for t in trials:
        if t["corr"] and t[level]:
            by_cfg[(t["task"], t["variant"])].append(t)
    sums, n = collections.Counter(), collections.Counter()
    per_task = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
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
    real = {m: m in LARGE for m in models}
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
                alone=sum(r["ctx"] == {UNCHANGED} for r in rows),
                first=None)


def main():
    corrections, unchanged, trials, cf = load()
    for t in trials:
        t["fam"] = {cf[c] for c in t["ctx"] if c in cf}
    clusters = collections.defaultdict(list)
    for c in corrections:
        clusters[(c["task"], c["sql"], c["prior"])].append(c)
    n, same, mismatches = collections.Counter(), collections.Counter(), []
    situations = collections.Counter()
    for v in clusters.values():
        if len({c["trial"] for c in v}) < 2:
            continue
        situations[frozenset(c["group"] for c in v)] += 1
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                a, b = v[i], v[j]
                if a["trial"] == b["trial"]:
                    continue
                kind = ("same model" if a["model"] == b["model"]
                        else "same group" if a["group"] == b["group"] else "other group")
                n[kind] += 1
                same[kind] += a["ctx"] == b["ctx"]
                if a["ctx"] != b["ctx"]:
                    mismatches.append((kind, a, b))

    pct = lambda k, m: f"{100 * k / m:.0f}%" if m else "-"
    out = ["# Consistency of context selection", "",
           f"Corrections (executable, incorrect responses followed by contexts): {len(corrections)}.", "",
           "## A. Same query and same earlier contexts in another trial of the task", "",
           f"Situations shared by at least two trials: {sum(situations.values())} "
           f"(large API models only {situations[frozenset({'large'})]}, self-deployed only "
           f"{situations[frozenset({'self'})]}, both groups {situations[frozenset({'large', 'self'})]}).", "",
           "| Pair of trials | Pairs | Same contexts |", "|---|---|---|"]
    for k in KINDS:
        out.append(f"| {k} | {n[k]} | {same[k]} ({pct(same[k], n[k])}) |")
    out += ["", "Mismatching pairs (context sets of the first and the second trial):", ""]
    for kind, a, b in sorted(mismatches, key=lambda x: (x[1]["task"], x[1]["trial"], x[1]["turn"])):
        out.append(f"- {a['task']} ({kind}): {a['model']} {a['variant']} r{a['rep']} t{a['turn']} "
                   f"{', '.join(sorted(a['ctx']))} vs {b['model']} {b['variant']} r{b['rep']} t{b['turn']} "
                   f"{', '.join(sorted(b['ctx']))}"
                   + (f"; earlier: {', '.join(sorted(a['prior']))}" if a["prior"] else ""))

    out += ["", "## B. Unchanged query (identical to the previous executed response)", "",
            "| Group | Corrections | CTX-014 alone | CTX-014 and others | Without CTX-014 |", "|---|---|---|---|---|"]
    for g in ("large", "self"):
        rows = [u for u in unchanged if u["group"] == g]
        alone = sum(u["ctx"] == {UNCHANGED} for u in rows)
        withc = sum(UNCHANGED in u["ctx"] and len(u["ctx"]) > 1 for u in rows)
        without = sum(UNCHANGED not in u["ctx"] for u in rows)
        out.append(f"| {g} | {len(rows)} | {alone} | {withc} | {without} |")
    out += ["", "Without CTX-014:", ""]
    for u in unchanged:
        if UNCHANGED not in u["ctx"]:
            out.append(f"- {u['task']} {u['model']} {u['variant']} r{u['rep']} t{u['turn']}: {', '.join(sorted(u['ctx']))}"
                       + (" (solved in the next turn)" if u["next_success"] else ""))
    changed = sum(1 for c in corrections if UNCHANGED in c["ctx"]) - sum(UNCHANGED in u["ctx"] for u in unchanged)
    out += ["", f"CTX-014 selected although the query differed canonically from the previous executed one: {changed}."]

    out += ["", "## C. CTX-028 in M4 (supervisor acceptance, table projects_keepers)", "",
            "Step-by-step disclosure: the context applies once the query uses projects_keepers.", ""]
    for c in corrections:
        if c["task"] == "M4" and "CTX-028" in c["ctx"]:
            uses = "projects_keepers" in c["raw"]
            out.append(f"- {c['model']} {c['variant']} r{c['rep']} t{c['turn']}: query "
                       + ("uses projects_keepers" if uses else "does not use projects_keepers (mentor column)")
                       + (", solved in the next turn" if c["next_success"] else ""))
    m4 = [c for c in corrections if c["task"] == "M4" and "CTX-032" in c["prior"] and "projects_keepers" not in c["raw"]
          and "mentor" in c["raw"]]
    out += ["", "M4 corrections after CTX-032 whose query still used the mentor column:", ""]
    for c in m4:
        out.append(f"- {c['model']} {c['variant']} r{c['rep']} t{c['turn']}: {', '.join(sorted(c['ctx']))}")

    groups = {t["model"]: t["model"] in LARGE for t in trials}
    with_corr = [t for t in trials if t["corr"]]
    out += ["", "## D. Overlap of the selected contexts within a configuration (task and prompt variant)", "",
            f"Trials with at least one correction: {len(with_corr)} of {len(trials)} "
            f"(large API models {sum(t['group'] == 'large' for t in with_corr)}, self-deployed "
            f"{sum(t['group'] == 'self' for t in with_corr)}). Mean Jaccard similarity of the context sets of two "
            "trials (CTX-014 excluded).", "",
            "| Pair of trials | Contexts: pairs | Contexts: mean Jaccard | Families: mean Jaccard |", "|---|---|---|---|"]
    ctx_ov, ctx_task = overlap(trials, groups, "ctx")
    fam_ov, _ = overlap(trials, groups, "fam")
    for k in KINDS:
        out.append(f"| {k} | {ctx_ov[k][1]} | {ctx_ov[k][0]:.2f} | {fam_ov[k][0]:.2f} |")
    for level, label in (("ctx", "contexts"), ("fam", "families")):
        obs, ge, m = permutation(trials, level)
        out.append("")
        out.append(f"Permutation test ({label}): within minus across the real groups = {obs:.3f}; "
                   f"{ge} of {m} splits of the models into two groups of four give at least this value (p = {ge / m:.2f}).")
    out += ["", "Per task (pairs of different models; contexts):", "",
            "| Task | Same group | Other group | Contexts used in both groups / in either |", "|---|---|---|---|"]
    for task in sorted(ctx_task):
        sg, nsg, og, nog = ctx_task[task]
        used = {g: set().union(*[t["ctx"] for t in with_corr if t["task"] == task and t["group"] == g] or [set()])
                for g in ("large", "self")}
        out.append(f"| {task} | {sg / nsg if nsg else float('nan'):.2f} | {og / nog if nog else float('nan'):.2f} "
                   f"| {len(used['large'] & used['self'])} / {len(used['large'] | used['self'])} |")

    out += ["", "## E. Intensity of help per correction", "",
            "| Group | Corrections | Contexts per correction | New contexts per correction | CTX-014 alone "
            "| Turn of the first correction |", "|---|---|---|---|---|---|"]
    for g in ("large", "self"):
        rows = [c for c in corrections if c["group"] == g]
        firsts = [t["corr"][0]["turn"] for t in with_corr if t["group"] == g]
        i = intensity(rows)
        out.append(f"| {g} | {i['n']} | {i['ctx']:.2f} | {i['new']:.2f} | {i['alone']} ({100 * i['alone'] / i['n']:.0f}%) "
                   f"| {sum(firsts) / len(firsts):.2f} |")
    cfg = collections.defaultdict(lambda: collections.defaultdict(list))
    for c in corrections:
        cfg[(c["task"], c["variant"])][c["group"]].append(c)
    both = [v for v in cfg.values() if v["large"] and v["self"]]
    out += ["", f"Configurations in which both groups received corrections: {len(both)}. Mean over them:", "",
            "| Group | Contexts per correction | New contexts per correction | Share of corrections with CTX-014 alone |",
            "|---|---|---|---|"]
    for g in ("large", "self"):
        vals = [intensity(v[g]) for v in both]
        out.append(f"| {g} | {sum(x['ctx'] for x in vals) / len(vals):.2f} | {sum(x['new'] for x in vals) / len(vals):.2f} "
                   f"| {100 * sum(x['alone'] / x['n'] for x in vals) / len(vals):.0f}% |")
    out += ["", "Excluding corrections with CTX-014 alone:", "",
            "| Group | Corrections | Contexts per correction | New contexts per correction |", "|---|---|---|---|"]
    for g in ("large", "self"):
        i = intensity([c for c in corrections if c["group"] == g and c["ctx"] != {UNCHANGED}])
        out.append(f"| {g} | {i['n']} | {i['ctx']:.2f} | {i['new']:.2f} |")
    print("\n".join(out))


if __name__ == "__main__":
    main()
