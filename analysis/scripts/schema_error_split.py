"""Splits unknown-column errors (1054) by whether the column name exists anywhere in the DDL, and counts
next-turn repetitions of the same invalid reference. Usage: python3 -I analysis/scripts/schema_error_split.py"""
import collections, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import REPO  # noqa: E402
ROOT = REPO
LARGE = {"mistral-large", "devstral", "claude", "gemini-flash"}
files = sorted(glob.glob(ROOT + "/logs/badanie_[EMH]*/state.json"))
ddl = json.load(open(files[0]))["system_prompt"]
columns = {m.lower() for m in re.findall(r"(?m)^\s+`([^`]+)` ", ddl)}
total, per_model, nxt = collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter()
for f in files:
    model = re.match(r"badanie_\w\d_(?:low|high)_(.+?)_r\d+_", os.path.basename(os.path.dirname(f)))[1]
    group, prev = "large" if model in LARGE else "self-hosted", None
    for t in json.load(open(f))["turns"]:
        e, ref = t.get("execution") or {}, None
        code, msg = str(e.get("error_code")), str(e.get("error"))
        if code == "1054":
            ref = re.search(r"Unknown column '([^']*)'", msg)[1]
            kind = "misplaced column" if ref.split(".")[-1].lower() in columns else "non-existent column"
        elif code == "1146":
            ref, kind = re.search(r"Table '([^']*)'", msg)[1], "non-existent table"
        if ref:
            total[kind] += 1
            per_model[model][kind] += 1
        if prev:
            nxt[group, "same reference" if ref == prev else "other schema error" if ref else "no schema error"] += 1
        prev = ref
print(dict(total))
for m, c in sorted(per_model.items()):
    print(m, dict(c))
for k, v in sorted(nxt.items()):
    print("after a schema error:", *k, v)
