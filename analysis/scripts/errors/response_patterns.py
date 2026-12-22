"""Recurring patterns in the text of the responses, found with regular expressions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re  # noqa: E402
from collections import Counter  # noqa: E402

from common.names import HARNESS, MODELS  # noqa: E402
from common.report import Report  # noqa: E402
from common.trials import diagnostic, sql_of  # noqa: E402

POLISH = re.compile(r"[ąćęłńóśźż]|\b(jest|nie|oraz|tabeli|zapytanie|kolumn[aey]|projekt[óy]w|który|które|dla|się|należy)\b", re.I)
POLISH_LITERAL = re.compile(r"[ąćęłńóśźż]|realiz|planow|zako[nń]cz|nauczyc|ucze[nń]|finali|wojew|edycj|aktywn|zgłosz|projekt\b|szkoł", re.I)
MISSING = re.compile(
    r"(does not|doesn't|do not|don't|is not|isn't) (exist|have|contain|appear|include)[^.]{0,80}(column|table|field|schema|DDL)"
    r"|not (present|available|defined|found) in the (schema|DDL|provided)|no (such )?(column|table|field)[^.]{0,40}(in|exists)"
    r"|(schema|DDL) (does not|doesn't) (contain|include|have|define)", re.I)
NO_OP = re.compile(r"(?:[Cc]orrected|[Cc]hanged|[Uu]pdated|[Ff]ixed)[^.\n]{0,40}?(?:from )?`?([\w.]+)`? (?:to|with|instead of) "
                   r"`?([\w.]+)`?(?: instead of `?([\w.]+)`?)?")
prose = lambda x: re.sub(r"```.*?```", "", x.get("response") or "", flags=re.S)  # noqa: E731


def text(pattern, flags=re.I):
    """Search the prose of a response, i.e. the text outside code blocks."""
    rx = re.compile(pattern, flags)
    return lambda x, prev: rx.search(prose(x))


def no_op(x, prev):
    return next((m for m in NO_OP.finditer(prose(x)) if m[1] == m[2] or (m[3] and m[2] == m[3])), None)


def same_response(x, prev):
    return prev is not None and (x.get("response") or "").strip() and x["response"].strip() == (prev.get("response") or "").strip()


# name -> (what is searched for, test of a turn and its predecessor)
PATTERNS = {
    "says that something is missing in the schema": ("any statement of this kind, true or false (see below)",
                                                     lambda x, prev: MISSING.search(prose(x))),
    "apology": ("apologize, sorry, przepraszam", text(r"\b(apologi[sz]e|sorry|przepraszam)")),
    "states an assumption": ("assume, assuming, assumption", text(r"\bassum(e|ing|ption)")),
    "mentions another SQL dialect": ("Postgres, SQLite, window function, CTE and others", text(
        r"postgres|sqlite|sql server|t-sql|oracle|ILIKE|::date|window function|CTE|common table expression")),
    "mentions MySQL 5.7": ("\"5.7\" in the text", text(r"5\.7")),
    "invents a rule of MySQL 5.7": ("\"MySQL 5.7 requires\", \"does not allow\" and similar", text(
        r"MySQL 5\.7 (requires|does not allow|doesn't allow|needs|enforces|is strict)")),
    "corrects itself": ("but wait, hmm", text(r"\bbut wait\b|\bwait,|\bhmm\b")),
    "leaked reasoning tag": ("`<think>`, `</think>` or `<reasoning>`",
                             lambda x, prev: re.search(r"<think>|</think>|<reasoning>", x.get("response") or "")),
    "asks the user to clarify": ("could you clarify, please provide more", text(
        r"(could|can) you (please )?(clarify|provide|confirm|specify)|please (clarify|provide more)|proszę o doprecyzowanie|czy możesz")),
    "rejects the feedback": ("\"already includes\", \"feedback is incorrect\"", text(
        r"(already (includes|filters|uses|applied|accounts)|the (previous|current) query already|feedback (is|seems) "
        r"(incorrect|wrong)|nie rozumiem)")),
    "says that no query was provided": ("\"no SQL query was provided\"", text(
        r"no (actual )?SQL query (was )?provided|provide the SQL query|haven't provided|did not provide")),
    "claims a change that is none": ("\"changed x to x\"", no_op),
    "invents query results": ("result values or an output table", text(
        r"(the result (is|will be) \d|returns? \d+ (rows|projects|teachers|students)|\| *\d+ *\|.*\| *\d+ *\||output:|result:\s*\n?\s*\|)")),
    "prose in Polish": ("at least three Polish words or letters", lambda x, prev: len(POLISH.findall(prose(x))) >= 3),
    "Polish literal in the SQL": ("a string constant with a Polish word", lambda x, prev: any(
        POLISH_LITERAL.search(v) for v in re.findall(r"'([^'\n]{2,40})'", sql_of(x)))),
    "same response as in the previous turn": ("identical text, including the prose", same_response),
}

T = diagnostic()
r = Report(__file__, "Patterns in the responses", "What else is noticeable in the answers besides the errors?",
           "the claims of absence in section \"Qualitative Analysis of Failure Modes\"; the other patterns are background")
r.text("**These are raw hits of regular expressions, not verified findings.** They show where to look in the logs. The only "
       "pattern checked by hand is the false claim that a schema element is missing (last section).")
n, hits = Counter(), []
for t in T:
    for i, x in enumerate(t.turns):
        for name, (_, test) in PATTERNS.items():
            if found := test(x, t.turns[i - 1] if i else None):
                n[name, t.model] += 1
                m = found if isinstance(found, re.Match) else None
                excerpt = m.string[max(0, m.start() - 80):m.end() + 80] if m else prose(x)[:160]
                hits.append([name, t.label, i + 1, re.sub(r"\s+", " ", excerpt).strip(), t.name])
r.section("Turns with a pattern, by model")
r.table(["Pattern", "Searched for"] + list(MODELS.values()) + ["All"],
        [[k, v[0]] + [n[k, m] for m in MODELS] + [sum(n[k, m] for m in MODELS)] for k, v in PATTERNS.items()])
r.csv(["pattern", "trial", "turn", "excerpt", "log"], sorted(hits, key=lambda h: list(PATTERNS).index(h[0])))
r.text("Not found in any response: output cut off at a length limit, quoted `CREATE TABLE` statements.")
r.section("Length of the text around the SQL", "Characters outside code blocks per response.")
rows = []
for m in MODELS:
    size = sorted(len(prose(x)) for t in T if t.model == m for x in t.turns)
    rows.append([MODELS[m], size[len(size) // 2], size[-1]])
r.table(["Model", "Median", "Maximum"], rows)

# explicit statements that a table or column does not exist, compared with the DDL
COLUMNS = {}
for block in re.split(r"(?=CREATE TABLE)", (HARNESS / "simplified_ddl.sql").read_text(encoding="utf-8"))[1:]:
    COLUMNS[re.match(r"CREATE TABLE `?(\w+)`?", block)[1]] = set(re.findall(r"^\s*`(\w+)`\s+\w", block, re.M))
ANY_COLUMN = set().union(*COLUMNS.values())
NOT = r"(?:does not|doesn't|do not|don't|is not|isn't|not)"
CLAIMS = [  # (pattern, group with the table or None, group with the missing element)
    (r"`(\w+)` table " + NOT + r" (?:have|contain|include) (?:a |an |any )?(?:column )?(?:named |called )?`(\w+)`", 1, 2),
    (r"the table `(\w+)` " + NOT + r" (?:have|contain|include) (?:a |an )?(?:column )?(?:named )?`(\w+)`", 1, 2),
    (r"(?:column )?`(?:\w+\.)?(\w+)`(?: column)? " + NOT
     + r" (?:exist|present|available|defined|found)(?: directly)? in (?:the )?`(\w+)`", 2, 1),
    (r"`(?:\w+\.)?(\w+)`(?: column| table| field)? (?:is |are )?(?:not|does not|doesn't) "
     r"(?:exist|present|available|defined|found|appear)[^.`]{0,25}(?:schema|DDL)", None, 1),
    (r"(?:schema|DDL) (?:does not|doesn't) (?:have|contain|include|define) (?:a |an |any )?(?:column |table |field )?"
     r"(?:named )?`(\w+)`", None, 1),
    (r"(?:there is |there's )?no `(\w+)` (?:column|table|field)", None, 1)]
claims = []
for t in T:
    for i, x in enumerate(t.turns):
        for pattern, table, element in CLAIMS:
            for m in re.finditer(pattern, prose(x), re.I):
                name, where = m[element], m[table] if table else None
                exists = name in COLUMNS[where] if where in COLUMNS else name in ANY_COLUMN or name in COLUMNS
                if exists:
                    context = prose(x)[max(0, m.start() - 150):m.end() + 150]
                    claims.append([t.label, i + 1, where or "", name, re.sub(r"\s+", " ", context).strip(), t.name])
r.section("Claims that an existing schema element is missing")
by_model = Counter(c[0].split(" ", 1)[1].rsplit(" ", 1)[0] for c in claims)
r.text(f"Explicit statements that a table or column is missing although a table or column of this name exists in the DDL: "
       f"{len(claims)} candidates in {len({c[-1] for c in claims})} trials ("
       + ", ".join(f"{m} {k}" for m, k in by_model.most_common()) + "), listed in "
       "`response_patterns__missing_element_claims.csv`. Reading them in context left **15 false claims in 9 trials**, the "
       "number given in the paper; the decisions are in `false_schema_denials_check.md`.")
r.csv(["trial", "turn", "table", "element", "context", "log"], claims, "missing_element_claims")
r.save()
