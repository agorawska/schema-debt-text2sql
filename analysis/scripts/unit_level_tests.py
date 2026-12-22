"""Configuration- and task-level tests, a debt-exposure score from the debt inventory,
references to distractor tables, and Bielik's validator rejections.
Usage: python -I analysis/scripts/unit_level_tests.py > analysis/results/unit_level_tests.md"""
import sys, glob, json, re, os, math, collections as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import error_families as E
import sqlglot
from sqlglot import exp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import REPO  # noqa: E402
ROOT = REPO
cf, eng, ann = E.load_maps()
ORDER = ["mistral-large", "devstral", "pllum", "bielik", "eurollm", "alia", "claude", "gemini-flash"]
NAME = {"mistral-large": "Mistral Large", "devstral": "Devstral", "pllum": "PLLuM", "bielik": "Bielik",
        "eurollm": "EuroLLM", "alia": "ALIA", "claude": "Claude Opus 5.5", "gemini-flash": "Gemini 3.8 Flash"}
REF = {"claude", "gemini-flash"}
LARGE = {"mistral-large", "devstral", "claude", "gemini-flash"}

T = []
for f in sorted(glob.glob(ROOT + "/logs/badanie_[EMH]*/state.json")):
    st = json.load(open(f))
    m = re.match(r"badanie_([EMH]\d)_(low|high)_(.+?)_r(\d+)_", os.path.basename(os.path.dirname(f)))
    turns = st["turns"]
    fam = [E.turn_families(t, cf, eng, ann)[0] for t in turns]
    succ = turns[-1].get("compiled") is True and not fam[-1]
    T.append(dict(model=m.group(3), task=m.group(1), var=m.group(2), rep=int(m.group(4)), succ=succ,
                  first=succ and len(turns) == 1, fam=fam, turns=turns))
TASKS = sorted({t["task"] for t in T}, key=lambda x: ("EMH".index(x[0]), x))


def binom_two_sided(k, n):
    """Exact two-sided sign test: P(X <= min(k, n-k)) * 2, capped at 1."""
    if n == 0:
        return 1.0
    lo = min(k, n - k)
    p = sum(math.comb(n, i) for i in range(lo + 1)) / 2 ** n
    return min(1.0, 2 * p)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def rate(model, key, unit):
    """Success share per unit (configuration = task x variant, or task)."""
    d = C.defaultdict(list)
    for t in T:
        if t["model"] == model:
            d[(t["task"], t["var"]) if unit == "config" else t["task"]].append(t[key])
    return {k: sum(v) / len(v) for k, v in d.items()}


out = []
P = out.append
P("# Configuration- and task-level tests\n")
P("## European model vs. reference, final EX, sign test over units\n")
P("Both references solved every trial, so the comparison with either reference is identical. "
  "A unit counts against the European model if its success share is lower than the reference's. "
  "Holm correction over the six European models.\n")
for unit, n_units in [("config", 24), ("task", 12)]:
    rows, ps = [], []
    for m in ORDER[:6]:
        r, ref = rate(m, "succ", unit), rate("claude", "succ", unit)
        worse = sum(r[k] < ref[k] for k in ref); better = sum(r[k] > ref[k] for k in ref)
        p = binom_two_sided(better, worse + better); rows.append((m, worse, better)); ps.append(p)
    adj = holm(ps)
    P(f"### Unit: {unit} (n = {n_units})\n")
    P("| Model | units worse | units better | sign-test p | Holm p |\n|---|---|---|---|---|")
    for (m, w, b), p, a in zip(rows, ps, adj):
        P(f"| {NAME[m]} | {w} | {b} | {p:.3g} | {a:.3g} |")
    P("")

P("## High- vs. low-context prompt, initial EX, sign test\n")
P("Paired units: (model, task); value = share of the three repetitions solved at turn 1. "
  "Also pooled to tasks within a group (12 units).\n")
P("| Group | Unit | high better | low better | p |\n|---|---|---|---|---|")
for gname, g in [("large API", LARGE), ("self-hosted", set(ORDER) - LARGE), ("all", set(ORDER))]:
    hb = lb = 0
    for m in g:
        r = rate(m, "first", "config")
        for k in TASKS:
            hb += r[(k, "high")] > r[(k, "low")]; lb += r[(k, "high")] < r[(k, "low")]
    P(f"| {gname} | model x task | {hb} | {lb} | {binom_two_sided(hb, hb + lb):.3g} |")
    hb = lb = 0
    for k in TASKS:
        h = sum(t["first"] for t in T if t["model"] in g and t["task"] == k and t["var"] == "high")
        l = sum(t["first"] for t in T if t["model"] in g and t["task"] == k and t["var"] == "low")
        hb += h > l; lb += h < l
    P(f"| {gname} | task | {hb} | {lb} | {binom_two_sided(hb, hb + lb):.3g} |")
P("")

# ---------------- debt exposure score from the debt inventory in the paper (tasks column)
# M3 was first counted under "fk"; removed after the inventory was corrected for composite foreign keys, because
# its join columns belong to declared composite keys (with M3 counted, rho was -0.06).
P("## Debt-exposure score vs. first-attempt success\n")
DEBT = {  # debt forms of the paper's debt inventory whose Tasks column names the task ("all" counts for every task)
    "conventions": TASKS, "fk": [], "duplicated": ["M1"], "abandoned": ["H2", "H3", "M1"],
    "stale": ["H1", "H2", "H3", "H4"], "temporal": ["H1"]}
score = {k: sum(k in v for v in DEBT.values()) for k in TASKS}
first = {k: sum(t["first"] for t in T if t["task"] == k) for k in TASKS}


def rank(v):
    s = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[s[j + 1]] == v[s[i]]:
            j += 1
        for q in range(i, j + 1):
            r[s[q]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = rank(a), rank(b); ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return num / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))


def perm_p(a, b, n=100000, seed=1):
    import random
    rnd = random.Random(seed); obs = abs(spearman(a, b)); bb = list(b); hit = 0
    for _ in range(n):
        rnd.shuffle(bb); hit += abs(spearman(a, bb)) >= obs - 1e-12
    return hit / n


a = [score[k] for k in TASKS]; b = [first[k] for k in TASKS]
P("| Task | " + " | ".join(TASKS) + " |\n" + "|---" * (len(TASKS) + 1) + "|")
P("| Debt score | " + " | ".join(str(score[k]) for k in TASKS) + " |")
P("| First attempt (of 48) | " + " | ".join(str(first[k]) for k in TASKS) + " |")
P(f"\nSpearman rho = {spearman(a, b):.2f}, permutation p = {perm_p(a, b):.3f} (100,000 permutations).\n")
grp = [("EMH".index(k[0])) for k in TASKS]
P(f"Group label (E=0, M=1, H=2) vs. first attempt: rho = {spearman(grp, b):.2f}, p = {perm_p(grp, b):.3f}.\n")

# ---------------- distractor tables
P("## References to distractor tables in model queries\n")
EMPTY = "course_price_tiers events_visits facebook_shares hr_favorite_alumns hr_selected_alumns pitch_contest_requests project_leader projects_files schools_ambassadors_stats system_notifications tokens".split()
LEGACY = ("old_files old_prizes old_projects old_projects_meta old_schools old_users projects_history projects_history_members "
          "users_history_prizes virtual_money_history user_partners invitations invitations_usage notification news landings "
          "reason_unsubscribe payments alumn_info projects_members_points feedback email").split()
SUPERSEDED = ["removes", "resignations"]
assert len(EMPTY) == 11 and len(LEGACY) == 22
cnt = C.Counter(); tabs = C.Counter(); trials = C.defaultdict(set); nq = C.Counter()
for t in T:
    for i, tu in enumerate(t["turns"]):
        sql = (tu.get("sql") or "").strip()
        if not sql:
            continue
        nq[t["model"]] += 1
        try:
            names = {x.name.lower() for x in sqlglot.parse_one(sql, read="mysql").find_all(exp.Table)}
        except Exception:
            names = {w.lower() for w in re.findall(r"(?:from|join)\s+`?(\w+)", sql, re.I)}
        for cat, lst in [("legacy", LEGACY), ("empty", EMPTY), ("superseded", SUPERSEDED)]:
            hit = names & set(lst)
            if hit:
                cnt[(t["model"], cat)] += 1; trials[(t["model"], cat)].add((t["task"], t["var"], t["rep"]))
                for h in hit:
                    tabs[(cat, h)] += 1
P("| Model | queries | with legacy table | with empty table | with superseded table |\n|---|---|---|---|---|")
for m in ORDER:
    P(f"| {NAME[m]} | {nq[m]} | {cnt[(m, 'legacy')]} ({len(trials[(m, 'legacy')])} trials) | "
      f"{cnt[(m, 'empty')]} ({len(trials[(m, 'empty')])} trials) | {cnt[(m, 'superseded')]} ({len(trials[(m, 'superseded')])} trials) |")
P("\nTables referenced: " + ", ".join(f"{c}:{h} ({n})" for (c, h), n in tabs.most_common()) + "\n")

# ---------------- Bielik validator rejections
P("## Bielik: validator rejections\n")
REJ = {"multiple_blocks": "several SQL blocks", "ambiguous_answer": "one block with alternative queries",
       "parser_error": "no SQL (text only)", "unclosed_fence": "unclosed code fence", "no_sql": "no SQL"}
rej, glued, first, trace = C.Counter(), C.Counter(), C.Counter(), C.Counter()
for t in T:
    if t["model"] != "bielik":
        continue
    for tu in t["turns"]:
        code = (tu.get("validation") or {}).get("code")
        if code in (None, "select"):
            continue
        rej[code] += 1
        first[code] += tu.get("number") == 1
        trace[code] += "</think>" in (tu.get("response") or "")
        glued[code] += bool(re.search(r"</think>[ \t]*```", tu.get("response") or ""))
P("| Rejection | responses | first responses | fence directly after </think> |\n|---|---|---|---|")
for code, n in rej.most_common():
    P(f"| {REJ.get(code, code)} | {n} | {first[code]} | {glued[code]} |")
P(f"| total | {sum(rej.values())} | {sum(first.values())} | {sum(glued.values())} |")
P("\nThe validator accepts an opening fence placed directly after the stray </think> tag; responses that "
  f"are still rejected contain further SQL blocks (in {trace['multiple_blocks']} of {rej['multiple_blocks']} cases "
  "alongside a leaked reasoning trace), alternative queries or no SQL. No response in the logs is rejected for an unclosed fence.\n")

# ---------------- business filter by variant and group
P("## Business-filter turns by prompt variant\n")
for gname, g in [("large API", LARGE), ("self-hosted", set(ORDER) - LARGE)]:
    v = C.Counter()
    for t in T:
        if t["model"] in g:
            v[t["var"]] += sum("BIZ_FILTER" in f for f in t["fam"])
    P(f"- {gname}: low {v['low']}, high {v['high']}")
print("\n".join(out))
