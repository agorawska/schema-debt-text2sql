"""Re-score executed queries with explicit equivalence rules.

The harness accepts a result automatically only if it matches a reference file
(sqlstudy/compare.py). Results that matched no reference were adjudicated by the
evaluator. This script turns the criteria behind the evaluator's acceptances into
explicit rules and applies them to every executed turn, so that the agreement
between the rules and the evaluator can be measured in both directions
(acceptances reproduced, and rejected results that a rule would have accepted).

Rules, each tried against every reference file of the task (the first column of a
multi-column reference is its grouping key, the remaining columns are measures):
  R1 relabel   - the grouping key is encoded differently (names instead of
                 identifiers, labels instead of 0/1 flags): measures match row by
                 row and the model returns a key-like column with distinct values;
  R2 empty     - rows whose measures are all 0 or NULL are ignored on both sides
                 (groups added by an outer join or omitted by an inner join);
  R3 null key  - model rows with a NULL grouping key are ignored;
  R4 layout    - the same values are returned in one row instead of several rows
                 (or vice versa);
  R5 tolerance - a single numeric value differs by at most 0.1% (relative).
R2 and R3 may be combined with R1.

Usage: uv run python analysis/scripts/equivalence_rules.py [--logs logs] [--out analysis/results/equivalence_rules.md]
"""
import argparse
import collections
import glob
import json
import os
import re
import sys
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paths import REPO, HARNESS, RESULTS  # noqa: E402
ROOT = HARNESS
sys.path.insert(0, ROOT)
from sqlstudy.compare import decimals, load_actual, load_expected, rounded  # noqa: E402

ZERO = Decimal(0)


def is_empty(v):
    return v is None or (isinstance(v, Decimal) and v == ZERO)


def match(exp_rows, act_rows, measures_only=False):
    """Multiset match of expected rows against the model rows, columns matched by values.

    With measures_only, the first expected column (key) is not compared; instead a
    model column with distinct values (a key) must remain unused.
    """
    if not exp_rows:
        return not act_rows
    k = len(exp_rows[0])
    cols = list(range(1, k)) if measures_only else list(range(k))
    if not act_rows or len(exp_rows) != len(act_rows):
        return False
    m = len(act_rows[0])
    places = {g: decimals(r[g] for r in exp_rows) for g in cols}
    target = collections.Counter(tuple(rounded(r[g], places[g]) for g in cols) for r in exp_rows)
    exp_col = {g: collections.Counter(rounded(r[g], places[g]) for r in exp_rows) for g in cols}
    cand = {g: [c for c in range(m)
                if collections.Counter(rounded(r[c], places[g]) for r in act_rows) == exp_col[g]]
            for g in cols}
    if not all(cand.values()):
        return False

    def ok(mapping):
        proj = collections.Counter(tuple(rounded(r[c], places[g]) for g, c in zip(cols, mapping))
                                   for r in act_rows)
        if proj != target:
            return False
        if measures_only:
            rest = [c for c in range(m) if c not in mapping]
            return any(len({r[c] for r in act_rows}) == len(act_rows) for c in rest)
        return True

    def search(i, used, mapping):
        if i == len(cols):
            return ok(mapping)
        return any(search(i + 1, used | {c}, mapping + [c]) for c in cand[cols[i]] if c not in used)

    return search(0, frozenset(), [])


def key_like(rows, c):
    vals = [r[c] for r in rows]
    return len(set(vals)) == len(vals)


def rules(exp_cols, exp, act):
    """Return the list of rules (or combinations) under which the result is equivalent."""
    found = []
    k = len(exp_cols)
    wide = len(exp) == 1 and k > 1 and not any(isinstance(v, str) for v in exp[0])
    keyed = k > 1 and not wide

    def drop_empty_expected(rows):
        return [r for r in rows if not all(is_empty(v) for v in r[1:])] if keyed else rows

    def drop_empty_actual(rows):
        if not rows:
            return rows
        keys = {c for c in range(len(rows[0])) if key_like(rows, c)}
        return [r for r in rows if not all(is_empty(v) for c, v in enumerate(r) if c not in keys)]

    def drop_null_key(rows):
        if not rows:
            return rows
        keys = [c for c in range(len(rows[0])) if key_like(rows, c)
                and any(isinstance(r[c], str) for r in rows)]
        return [r for r in rows if not any(r[c] is None for c in keys)]

    if keyed and match(exp, act, measures_only=True):
        found.append("R1")
    if keyed:
        e2, a2 = drop_empty_expected(exp), drop_empty_actual(act)
        if (e2, a2) != (exp, act):
            if match(e2, a2):
                found.append("R2")
            elif match(e2, a2, measures_only=True):
                found.append("R1+R2")
        a3 = drop_null_key(act)
        if len(a3) != len(act):
            if match(exp, a3):
                found.append("R3")
            elif match(exp, a3, measures_only=True):
                found.append("R1+R3")
    # R4: one row <-> several rows
    nums = lambda row: sorted(v for v in row if isinstance(v, Decimal))  # noqa: E731
    if wide and len(act) == k and act:
        exp_vals = nums(exp[0])
        if any(sorted(r[c] for r in act) == exp_vals for c in range(len(act[0]))
               if all(isinstance(r[c], Decimal) for r in act)):
            found.append("R4")
    if keyed and len(act) == 1 and len(exp) > 1:
        if nums(act[0]) == sorted(r[-1] for r in exp if isinstance(r[-1], Decimal)) and k == 2:
            found.append("R4")
    # R5: single numeric value within 0.1%
    if len(exp) == 1 and k == 1 and len(act) == 1:
        e = exp[0][0]
        for v in act[0]:
            if isinstance(e, Decimal) and isinstance(v, Decimal) and e != 0 and abs(v - e) / abs(e) <= Decimal("0.001"):
                found.append("R5")
                break
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=os.path.join(REPO, "logs"))
    ap.add_argument("--out", default=os.path.join(RESULTS, "equivalence_rules.md"))
    args = ap.parse_args()
    tasks = json.load(open(os.path.join(ROOT, "tasks.json"), encoding="utf-8"))

    cells = collections.Counter()   # (evaluator decision, rule decision)
    by_rule = collections.Counter()
    disagreements = []
    for path in sorted(glob.glob(os.path.join(args.logs, "badanie_[EMH]*", "state.json"))):
        name = os.path.basename(os.path.dirname(path))
        m = re.match(r"badanie_([EMH]\d_(?:low|high))_(.+?)_r(\d)", name)
        task = m.group(1)
        refs = [os.path.join(ROOT, p) for p in tasks[task]["expected_result_files"]]
        for t in json.load(open(path, encoding="utf-8"))["turns"]:
            if t.get("compiled") is not True:
                continue
            src = t.get("result_evaluation_source")
            accepted = t.get("result_matches") is True
            if src == "expected_result":
                cells[("auto match", "-")] += 1
                continue
            result_file = (t.get("execution") or {}).get("result_file")
            result_file = os.path.join(os.path.dirname(path), os.path.basename(result_file))
            _, act = load_actual(result_file)
            hit = []
            for ref in refs:
                exp_cols, exp = load_expected(ref)
                hit += rules(exp_cols, exp, act)
            decision = "accepted" if accepted else "rejected"
            rule_ok = bool(hit)
            cells[(decision, "rule accepts" if rule_ok else "no rule")] += 1
            if rule_ok:
                by_rule[(decision, hit[0])] += 1
            if rule_ok != accepted:
                disagreements.append((name, t.get("number"), decision, hit))

    out = ["# Explicit equivalence rules vs. evaluator", "",
           "| Evaluator | Rule accepts | No rule |", "|---|---|---|"]
    for d in ("accepted", "rejected"):
        out.append(f"| {d} | {cells[(d, 'rule accepts')]} | {cells[(d, 'no rule')]} |")
    out += ["", f"Automatic matches (not re-scored): {cells[('auto match', '-')]}", "",
            "## First rule that applied", "", "| Evaluator | Rule | Turns |", "|---|---|---|"]
    for (d, r), n in sorted(by_rule.items()):
        out.append(f"| {d} | {r} | {n} |")
    out += ["", "## Disagreements", "", "| Log | Turn | Evaluator | Rules |", "|---|---|---|---|"]
    for name, num, d, hit in disagreements:
        out.append(f"| {name} | {num} | {d} | {', '.join(hit) or '-'} |")
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
