"""Responses of Bielik that the validator rejected because of their format."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re  # noqa: E402
from collections import Counter  # noqa: E402

from common.report import Report  # noqa: E402
from common.trials import diagnostic  # noqa: E402

REASONS = {"multiple_blocks": "several SQL blocks", "ambiguous_answer": "one block with alternative queries",
           "parser_error": "no SQL (text only)", "unclosed_fence": "unclosed code fence", "no_sql": "no SQL"}
T = [t for t in diagnostic() if t.model == "bielik"]
code = lambda x: (x.get("validation") or {}).get("code")  # noqa: E731
text = lambda x: x.get("response") or ""  # noqa: E731
rejected = [x for t in T for x in t.turns if code(x) not in (None, "select")]
glued = lambda x: bool(re.search(r"</think>[ \t]*```", text(x)))  # noqa: E731

r = Report(__file__, "Format rejections of Bielik", "Why did the validator reject responses of Bielik, and how much could that matter?",
           "the paragraph on the answer format in section \"Valid SQL Rate and Syntactic Adherence\", and the row \"Code "
           "fence not recognized\" of the table of continued trials", "72 diagnostic trials of Bielik")
r.section("Rejected responses")
rows = [[REASONS.get(k, k), n, sum(x.get("number") == 1 for x in rejected if code(x) == k),
         sum(glued(x) for x in rejected if code(x) == k)] for k, n in Counter(map(code, rejected)).most_common()]
r.table(["Reason", "Responses", "of these, first responses", "of these, code fence directly after `</think>`"],
        rows + [["all"] + [sum(x[i] for x in rows) for i in (1, 2, 3)]], "")
several = [x for x in rejected if code(x) == "multiple_blocks"]
r.text(f"The validator accepts a code fence placed directly after the stray `</think>` tag. Responses that are still rejected "
       f"contain further SQL blocks (in {sum('</think>' in text(x) for x in several)} of {len(several)} cases next to a "
       "leaked reasoning trace), alternative queries or no SQL. No response is rejected for an unclosed fence.")
first = [t.turns[0] for t in T]
several = [x for x in first if code(x) == "multiple_blocks"]
blocks = lambda x: {re.sub(r"\s+", " ", q).strip().rstrip("; ").lower()  # noqa: E731
                    for q in re.findall(r"```sql\s*(.*?)```", text(x), re.S | re.I)}
later = [x for t in T for x in t.turns[1:]]
r.section("First responses")
r.bullets([f"With a closing `</think>` tag: {sum('</think>' in text(x) for x in first)} of {len(first)} (later responses: "
           f"{sum('</think>' in text(x) for x in later)} of {len(later)}).",
           f"Rejected: {sum(code(x) != 'select' for x in first)}.",
           f"Rejected for several SQL blocks: {len(several)}; all blocks contain the same query in "
           f"{sum(len(blocks(x)) == 1 for x in several)} of them."])
r.section("Correction of the validator during the study", """
An earlier version of the validator did not recognize a code fence on the same line as the leaked `</think>` tag and
rejected 35 first responses as an unclosed fence. These trials were continued from the first response after the fix, and
all reported results come from the continuations: 5 failures became successes and 1 success became a failure, so the
solved trials rose from 27 to 31. Every continued trial is listed in `analysis/data/repairs.csv`; the results with the
original versions are in `analysis/results/robustness/results_without_repairs.md`.

That the endpoint used the published chat template was checked by hand: `bielik_template_check.md`, which also derives the
upper bound of 49 solved trials.""")
r.save()
