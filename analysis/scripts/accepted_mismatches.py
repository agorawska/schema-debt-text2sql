"""Breakdown of successful trials accepted by the operator despite an automatic mismatch.

Reads logs/badanie_[EMH]*/state.json, takes the final turn of every trial with
result_evaluation_source == 'operator_after_mismatch' and result_matches True,
and assigns it to one category based on the comparison against the reference CSV.
"""
import ast, csv, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import REPO, RESULTS  # noqa: E402
from collections import Counter

def lit(x):
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)
        except Exception:
            return x
    return x

def is_empty_measure(row):
    # all non-key values are 0 / 0.0 / NULL
    return all(v is None or re.fullmatch(r'0(\.0+)?', str(v)) for v in row[1:]) or row[-1] is None

def categorize(task, c):
    reason = c['reason']
    if reason.startswith('No model column') or reason.startswith('The model returned'):
        if task == 'H4':
            return 'numeric'  # H4: strict planning < execution drops one project with identical timestamps (data error)
        return 'encoding'
    exp, act = int(c['expected_rows']), int(c['actual_rows'])
    miss, extra = lit(c['missing_rows']) or [], lit(c['extra_rows']) or []
    if task == 'E3':
        return 'layout'
    if all(r[0] is None for r in extra) and not miss:
        return 'null_group'
    if all(is_empty_measure(r) for r in extra + miss):
        return 'empty_groups'
    return 'other'

rows = []
for f in sorted(glob.glob(REPO + '/logs/badanie_[EMH]*/state.json')):
    d = os.path.basename(os.path.dirname(f))
    m = re.match(r'badanie_([EMH]\d)_(low|high)_(.+?)_r(\d)', d)
    t = json.load(open(f))['turns'][-1]
    if t.get('result_evaluation_source') == 'operator_after_mismatch' and t.get('result_matches') is True:
        rows.append(dict(task=m.group(1), variant=m.group(2), model=m.group(3), rep=m.group(4),
                         category=categorize(m.group(1), t['comparison']),
                         reason=t['comparison']['reason'], log=d))

with open(RESULTS + '/accepted_mismatches.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

print('total', len(rows))
cat = Counter(r['category'] for r in rows)
print(cat)
models = sorted({r['model'] for r in rows})
print('category'.ljust(14), *[m[:8].rjust(9) for m in models])
for k in cat:
    print(k.ljust(14), *[str(sum(1 for r in rows if r['category'] == k and r['model'] == m)).rjust(9) for m in models])
print('by task', sorted(Counter((r['category'], r['task']) for r in rows).items()))
