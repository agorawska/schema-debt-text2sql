#!/usr/bin/env python3
"""Build schema_debt_summary.md and schema_debt_details.md from the reports of DbDeo and SQLCheck.

Usage:
    python schema_debt_summary.py            build both documents
    python schema_debt_summary.py --check    only check that both documents are up to date

Run it after the tools. All numbers and the findings based on them are computed from
their reports, so they stay correct after a new analysis. The only results of its own are
the structural checks in the section on issues outside the reach of the tools, computed
from the DDL. It uses the Python environment of SQLCheck, which has the library for Excel
files.
"""
import argparse
import collections
import itertools
import json
import re
import subprocess
import sys
from pathlib import Path

# Keep the project free of generated files.
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "source" / "sqlcheck"))

import run_sqlcheck as rs  # noqa: E402
from assessment import (CONFIRMED, CREATE, FALSE_ALARM, MEANINGS, NOT_ASSESSED, UNCLEAR, VERDICTS, plain,  # noqa: E402
                        read_tables, split_body)

SUMMARY = ROOT / "results" / "schema_debt_summary.md"
DETAILS = ROOT / "results" / "schema_debt_details.md"
DETAILS_LINK = "[the detailed tables](schema_debt_details.md)"
DATA = rs.DATA_DIR
DBDEO = ROOT / "results" / "dbdeo"
SQLCHECK = ROOT / "results" / "sqlcheck"
SOURCES = {DBDEO: ROOT / "source" / "dbdeo", SQLCHECK: ROOT / "source" / "sqlcheck"}
NO_VARIANT = "–"
NO_BACKTICKS = " without backticks"
MAX_LISTED_TABLES = 5
GENERIC_KEY = "Generic Primary Key"

# Rules whose check largely repeats their definition, see "How to read the assessment".
REPEATED_DEFINITIONS = ("God Table", "Duplicate Column Names", "Adjacency List", "Generic Primary Key",
                        "Imprecise Data Type", "Files Are Not SQL Data Types")
# The same issue as reported by DbDeo and by SQLCheck.
SHARED_ISSUES = (("numbered columns", "Multicolumn Attribute", "Metadata Tribbles"),
                 ("a foreign key to the same table", "Adjacency List", "Recursive Dependency"))
# Names left out when looking for tables with repeated columns, as they say little.
COMMON_COLUMNS = {"id", "created_at", "updated_at", "deleted_at", "user_id", "name", "status", "description",
                  "project_id", "type", "title"}
MIN_SHARED_COLUMNS = 3
# A pair known from the system: both tables are maintained, and keeping them consistent is difficult.
KNOWN_DUPLICATE = ("projects", "project_data")
FOREIGN_KEY = re.compile(r"foreign\s+key[^(]*\(([^)]*)\)\s*references\s+([`\"\[\]\w.]+)\s*\(([^)]*)\)", re.IGNORECASE)
PREPARATION_COLUMNS = ("Tables read exactly", "Foreign keys read", "God Table", "Obsolete Column Types",
                       "Duplicate Column Names", "Multicolumn Attribute", "Metadata as Data")
REFERENCES = (
    "[1] Tushar Sharma, Marios Fragkoulis, Stamatia Rizou, Magiel Bruntink, and Diomidis Spinellis. 2018. Smelly "
    "relations: measuring and understanding database schema quality. In Proceedings of the 40th International "
    "Conference on Software Engineering: Software Engineering in Practice (ICSE-SEIP '18). ACM, 55–64. "
    "https://doi.org/10.1145/3183519.3183529",
    "[2] Prashanth Dintyala, Arpit Narechania, and Joy Arulraj. 2020. SQLCheck: Automated Detection and Diagnosis of "
    "SQL Anti-Patterns. In Proceedings of the 2020 ACM SIGMOD International Conference on Management of Data "
    "(SIGMOD '20). ACM, 2331–2345. https://doi.org/10.1145/3318464.3389754",
)

Detection = collections.namedtuple("Detection", "rule table column verdict why other")
Run = collections.namedtuple("Run", "schema label detections rules how tables")


def rule_name(name, variant=None):
    """Return the name of a rule, with its variant if it has one."""
    return name if variant in (None, NO_VARIANT) else "{} (variant {})".format(name, variant)


def read_notes(sheet, note_column):
    """Return {rule: text} from a sheet with one row per rule, ending with a Total row."""
    notes, variants = {}, None
    for row in sheet.iter_rows(values_only=True):
        if row[0] == "Total":
            break
        if variants is not None:
            notes[rule_name(row[0], row[1] if variants else None)] = row[note_column]
        elif row[0] in ("Smell", "Rule"):
            variants = row[1] == "Variant"
    return notes


def read_run(schema, label, path):
    """Read one Excel report, and check that the assessment covers all its detections."""
    from openpyxl import load_workbook

    book = load_workbook(path, data_only=True)
    rows = book["Detections"].iter_rows(values_only=True)
    header = next(rows)
    detections = []
    for values in rows:
        row = dict(zip(header, values))
        if row["Assessment"] not in VERDICTS:
            sys.exit("Unknown assessment in {}: {}".format(path, row["Assessment"]))
        detections.append(Detection(rule_name(row.get("Smell") or row.get("Rule"), row.get("Variant")), row["Table"],
                                    row.get("Column") or "", row["Assessment"], row["Why"], row.get("Other table") or ""))
    return Run(schema, label, detections, read_notes(book["Summary"], 3), read_notes(book["Assessment"], 7),
               book["Table coverage"]["B5"].value)


def schema_size(name):
    path = DATA / (name + ".sql")
    return path.stat().st_size if path.exists() else 0


def schema_folders(tool):
    """Return the folders with the results of each schema, the complete schema first, as the largest file."""
    return sorted((path for path in tool.iterdir() if path.is_dir()), key=lambda path: (-schema_size(path.name), path.name))


def read_dbdeo():
    return [read_run(folder.name, folder.name, folder / "report_{}.xlsx".format(folder.name))
            for folder in schema_folders(DBDEO)]


def read_sqlcheck():
    """Return the runs on the unchanged files, and those on the copies without backticks."""
    folders = schema_folders(SQLCHECK)
    unchanged = [read_run(folder.name, folder.name, folder / "report_{}.xlsx".format(folder.name)) for folder in folders]
    copies = [read_run(folder.name, folder.name + NO_BACKTICKS,
                       folder / "no_backticks" / "report_{}_no_backticks.xlsx".format(folder.name)) for folder in folders]
    return unchanged, copies


def count(run, rule=None, verdict=None):
    return sum((rule is None or d.rule == rule) and (verdict is None or d.verdict == verdict) for d in run.detections)


def fired_rules(runs):
    """Return the rules with detections in any of the runs, in the order of the reports."""
    return [rule for rule in runs[0].rules if any(count(run, rule) for run in runs)]


def markdown_table(header, rows):
    def is_number(cell):
        return isinstance(cell, int) or cell == NO_VARIANT or bool(re.fullmatch(r"\d+ / \d+", str(cell)))

    numeric = [bool(rows) and all(is_number(row[index]) for row in rows) for index in range(len(header))]
    lines = ["| {} |".format(" | ".join(header)), "| {} |".format(" | ".join("---:" if n else "---" for n in numeric))]
    lines += ["| {} |".format(" | ".join(str(cell) for cell in row)) for row in rows]
    return lines + [""]


def split_reason(why):
    """Return the parts of a reason: its general sentence, and the label and text of its details."""
    general, _, details = why.rstrip(".").partition(". ")
    label, _, text = details.partition(": ")
    return general + ".", label, text


def place(table, column=""):
    if table.startswith("("):
        return table.strip("()").replace("whole", "the whole")
    return "`{}.{}`".format(table, column) if column else "`{}`".format(table)


def listed_tables(detections):
    tables = sorted({d.table for d in detections})
    if len(tables) > MAX_LISTED_TABLES:
        return "{} tables".format(len(tables))
    return ", ".join(place(table) for table in tables)


def in_words(items):
    """Return a list in a sentence, such as: a, b and c."""
    items = list(items)
    return items[0] if len(items) == 1 else "{} and {}".format(", ".join(items[:-1]), items[-1])


def counts_table(runs):
    """Return a table with the number of detections and of confirmed issues of each rule."""
    rows = [[rule] + ["{} / {}".format(count(run, rule), count(run, rule, CONFIRMED)) for run in runs]
            for rule in fired_rules(runs)]
    rows.append(["**Total**"] + ["{} / {}".format(count(run), count(run, verdict=CONFIRMED)) for run in runs])
    return (["Each cell gives the number of detections and, after the slash, the number of confirmed issues.", ""]
            + markdown_table(["Rule"] + [run.label for run in runs], rows))


def false_alarms_table(runs):
    """Return a table with the false alarms of each rule, with where and why they occur."""
    rows = []
    for rule in fired_rules(runs):
        hits = [d for run in runs for d in run.detections if d.rule == rule and d.verdict == FALSE_ALARM]
        if hits:
            reasons = " ".join(sorted({split_reason(d.why)[0] for d in hits}))
            rows.append([rule] + [count(run, rule, FALSE_ALARM) for run in runs] + [listed_tables(hits), reasons])
    rows.append(["**Total**"] + [count(run, verdict=FALSE_ALARM) for run in runs] + ["", ""])
    return markdown_table(["Rule"] + [run.label for run in runs] + ["Where", "Why"], rows)


def rules_table(runs):
    """Return a table with the definition and the assessment criterion of each rule that fired."""
    rows = [[rule, runs[0].rules[rule], next(run.how[rule] for run in runs if rule in run.how)]
            for rule in fired_rules(runs)]
    return markdown_table(["Rule", "Definition", "Assessment criterion"], rows)


def collect(runs, verdict):
    """Return {rule: {(table, column): [reason, labels of the runs]}} for one assessment."""
    found = collections.OrderedDict()
    for run in runs:
        for d in sorted(run.detections, key=lambda d: (d.table, d.column)):
            if d.verdict == verdict:
                entry = found.setdefault(d.rule, {}).setdefault((d.table, d.column), [d.why, []])
                entry[1].append(run.label)
    return found


def found_note(labels, runs):
    """Return a sentence on where detections were found, if not in all runs."""
    if len(labels) == len(runs):
        return ""
    copies = [run.label for run in runs if run.label.endswith(NO_BACKTICKS)]
    if list(labels) == copies:
        return "Found only in the copies without backticks."
    return "Found only in {}.".format(in_words(labels))


def rule_entry(rule, entries, runs):
    """Return the detections of one rule: a sentence, or a table when each one has its own details."""
    parts = {key: split_reason(why) for key, (why, _) in entries.items()}
    locations = {tuple(labels) for _, labels in entries.values()}
    generals = {part[0] for part in parts.values()}
    title = "**{}: {}.**".format(rule, len(entries))

    if len(generals) > 1 or len(locations) > 1:
        rows = [[place(*key), " ".join(filter(None, [why, found_note(labels, runs)]))]
                for key, (why, labels) in entries.items()]
        return [title, ""] + markdown_table(["Where", "Why"], rows)

    sentence = " ".join(filter(None, [title, generals.pop(), found_note(locations.pop(), runs)]))
    details = [part[2] for part in parts.values()]
    if not any(details):
        return ["{} Where: {}.".format(sentence, ", ".join(place(*key) for key in parts)), ""]
    labels = {part[1] for part in parts.values()}
    label = labels.pop() if len(labels) == 1 else "Details"
    if all(detail.isdigit() for detail in details):
        ordered = sorted(parts.items(), key=lambda item: (-int(item[1][2]), item[0]))
        items = ", ".join("{} ({})".format(place(*key), part[2]) for key, part in ordered)
        return ["{} Where, with the {} in parentheses: {}.".format(sentence, label.lower(), items), ""]
    if len(parts) == 1:
        key, part = next(iter(parts.items()))
        return ["{} Where: {} ({}).".format(sentence, place(*key), part[2]), ""]
    return [sentence, ""] + markdown_table(["Where", label], [[place(*key), part[2]] for key, part in parts.items()])


def detection_list(runs, verdict):
    """Return the detections with one assessment: where each one is, and why it got it."""
    found = collect(runs, verdict)
    lines = []
    for rule in fired_rules(runs):
        if rule in found:
            lines += rule_entry(rule, found[rule], runs)
    return lines or ["None.", ""]


def same_confirmed(runs):
    keys = [{(d.rule, d.table, d.column) for d in run.detections if d.verdict == CONFIRMED} for run in runs]
    return all(key == keys[0] for key in keys)


def overview(tool, runs):
    return [[tool, run.label, count(run)] + [count(run, verdict=verdict) for verdict in VERDICTS] for run in runs]


def confirmed_rules(run):
    counts = sorted(((rule, count(run, rule, CONFIRMED)) for rule in run.rules), key=lambda item: -item[1])
    return in_words("{} ({})".format(rule, value) for rule, value in counts if value)


def share_of_unfounded(runs):
    """Return the share of false alarms and hints in the detections, as a range over the runs."""
    shares = [round(100 * (count(run, verdict=FALSE_ALARM) + count(run, verdict=NOT_ASSESSED)) / max(count(run), 1))
              for run in runs]
    return "{}%".format(shares[0]) if min(shares) == max(shares) else "{}–{}%".format(min(shares), max(shares))


def shared_issues(first, second):
    """Return the confirmed issues that DbDeo and SQLCheck report for the same tables."""
    parts = []
    for issue, one, other in SHARED_ISSUES:
        tables = ({d.table for d in first.detections if d.rule == one and d.verdict == CONFIRMED}
                  & {d.table for d in second.detections if d.rule == other and d.verdict == CONFIRMED})
        if tables:
            parts.append("{} in {}".format(issue, in_words(place(table) for table in sorted(tables))))
    return parts


def tables_with_confirmed(run, skipped=()):
    """Return the tables with a confirmed issue, counting both tables of a duplicate column."""
    return {table for d in run.detections if d.verdict == CONFIRMED and d.rule not in skipped
            for table in (d.table, d.other) if table}


def repeated_columns(one, other):
    """Return the columns of two tables that have the same name, without their primary key."""
    return sorted((set(one.columns) & set(other.columns)) - set(one.primary_key))


def similar_tables(tables):
    """Return pairs of tables with repeated columns: their share in the smaller table, names and columns."""
    pairs = []
    for (first, one), (second, other) in itertools.combinations(sorted(tables.items()), 2):
        left, right = set(one.columns) - COMMON_COLUMNS, set(other.columns) - COMMON_COLUMNS
        shared = sorted(left & right)
        if len(shared) >= MIN_SHARED_COLUMNS:
            pairs.append((round(100 * len(shared) / min(len(left), len(right))), first, second, shared))
    return sorted(pairs, key=lambda pair: (-pair[0], pair[1], pair[2]))


def identical_tables(tables):
    """Return the groups of tables that have exactly the same column names."""
    groups = collections.defaultdict(list)
    for name, table in sorted(tables.items()):
        groups[frozenset(table.columns)].append(name)
    return sorted(group for group in groups.values() if len(group) > 1)


def unlinked_tables(tables):
    """Return the tables that no foreign key connects with another table."""
    linked = {name for source, table in tables.items() for _, target in table.foreign_keys if target != source
              for name in (source, target)}
    return sorted(set(tables) - linked)


def ids_without_key(tables):
    """Return the columns ending in _id that are neither a primary nor a foreign key."""
    found = []
    for name, table in sorted(tables.items()):
        keys = {column for column, _ in table.foreign_keys} | set(table.primary_key)
        found += [(name, column) for column in table.columns if column.endswith("_id") and column not in keys]
    return found


def structural_checks():
    """Return the structural checks of each schema, computed from its DDL."""
    checks = []
    for ddl in sorted(DATA.glob("*.sql"), key=lambda path: (-path.stat().st_size, path.name)):
        text = rs.read_text(ddl)
        tables = read_tables(text)
        checks.append({"schema": ddl.stem, "tables": tables, "text": text, "size": ddl.stat().st_size,
                       "pairs": similar_tables(tables), "identical": identical_tables(tables),
                       "no_key": sorted(name for name, table in tables.items() if not table.primary_key),
                       "old": sorted(name for name in tables if name.startswith("old_")),
                       "unlinked": unlinked_tables(tables), "ids": ids_without_key(tables),
                       "triggers": bool(re.search(r"(?i)\bcreate\s+(?:definer\S*\s+)?trigger\b", text))})
    return checks


def query_structure(text):
    """Return what a query depends on: columns with their types and nullability, and the keys of each table."""
    tables = read_tables(text)
    structure = {}
    for match in CREATE.finditer(text):
        name, columns, foreign = plain(match.group(1)), [], []
        for part in split_body(text, match.end() - 1)[0]:
            key = FOREIGN_KEY.search(part)
            column = plain(part.split()[0]) if part else ""
            if key:
                foreign.append(tuple(re.sub(r"[`\s]", "", value) for value in key.groups()))
            elif column in tables[name].columns:
                definition = re.sub(r"(?is)generated\s+always\s+as.*", "", part)
                columns.append((column, re.sub(r"^(\w*int)\(\d+\)$", r"\1", tables[name].columns[column]),
                                bool(re.search(r"(?i)\bnot\s+null\b", definition))))
        structure[name] = (sorted(columns), sorted(tables[name].primary_key), sorted(foreign))
    return structure


def schema_section(checks):
    """Return a short description of the schemas, and of how the second one was obtained."""
    version = re.search(r"Server version\s+(\S+)", checks[0]["text"])
    system = "MySQL {}".format(version.group(1).split("-")[0]) if version else "MySQL"
    if len(checks) != 2:
        return ["The analyzed database belongs to a legacy system running on {}.".format(system), ""]

    full, compact = checks
    first, second = (query_structure(check["text"]) for check in checks)
    lines = ["The analyzed database belongs to a legacy system running on {}. Its schema is available in two forms:".format(
                 system), "",
             "- `{}.sql` is the complete dump of the schema. Only the details that could reveal the system or its scale "
             "were removed from it: the name of the database, the AUTO_INCREMENT counters of the tables, and the name of "
             "the organization in one default value.".format(full["schema"]),
             "- `{}.sql` is a compact version of it, prepared for the text-to-SQL experiments.".format(compact["schema"]),
             ""]
    lines += ["The compact version was needed so that the schema fits into the context windows of the evaluated LLMs "
              "without losing information about its structure or its technical debt. It is produced by a separate "
              "script, which removes only what describes storage, performance or the behavior of the database when data "
              "change, such as indexes, default values and storage options, and it is {}% shorter than the complete "
              "dump.".format(round(100 * (1 - compact["size"] / full["size"])))]
    if first == second:
        lines[-1] += (" All {} tables, {} columns and {} foreign keys, together with the primary keys, are identical in "
                      "the two files.".format(len(first), sum(len(item[0]) for item in first.values()),
                                              sum(len(item[2]) for item in first.values())))
    return lines + [""]


def known_duplicate(tables):
    """Return the repeated columns of the pair known from the system, if the DDL has it."""
    first, second = KNOWN_DUPLICATE
    return repeated_columns(tables[first], tables[second]) if first in tables and second in tables else []


def table_names(names):
    return ", ".join(place(name) for name in names)


def outside_section(checks):
    """Return the issues that the rules of the tools cannot see."""
    check = checks[0]
    def findings(item):
        return {key: value for key, value in item.items() if key not in ("schema", "tables", "text", "size")}

    same = all(findings(other) == findings(check) for other in checks)
    lines = ["The figures above describe only the schema debt that the rules of the tools can see, so they are a lower",
             "bound. SQLCheck reads one statement at a time and cannot compare tables, and DbDeo compares them only",
             "through the types of columns with the same name and through numbered table names. The checks in this",
             "section were added in this project and are computed from the DDL by the summary script. They are",
             "not results of the tools and are not included in the figures above. They point to candidates, and judging",
             "them requires knowledge of the system.", ""]
    lines += ["The figures come from {}.{}".format(
        check["schema"], " They are the same in the other schema." if same and len(checks) > 1 else ""), ""]

    shared = known_duplicate(check["tables"])
    if shared:
        first, second = (check["tables"][name] for name in KNOWN_DUPLICATE)
        different = [c for c in shared if re.match(r"\w*", first.columns[c]).group(0)
                     != re.match(r"\w*", second.columns[c]).group(0)]
        logic = "" if check["triggers"] else (" The DDL file contains no triggers, so it shows no mechanism that keeps "
                                              "these columns consistent, and this is left to the application.")
        lines += ["**{}.** Both tables have the primary key {} and are in a one-to-one relation, and they repeat {} "
                  "columns: {}. According to the authors' knowledge of the system, the two tables are maintained side by "
                  "side, and keeping them consistent is difficult.{} DbDeo can report only the columns with different "
                  "types ({}), while the other {} have identical types, so no rule of either tool applies to them.".format(
                      " and ".join(place(name) for name in KNOWN_DUPLICATE), first.primary_key[0], len(shared),
                      in_words(shared), logic, in_words(different) if different else "none", len(shared) - len(different)),
                  ""]

    lines += markdown_table(["Issue", "Count", "Details"], [
        ["Groups of tables with identical column names", len(check["identical"]),
         "{}. Some of them may be intended, such as separate lists of categories.".format(
             "; ".join(table_names(group) for group in check["identical"]))],
        ["Pairs of tables with repeated columns", len(check["pairs"]), "Listed in the table below."],
        ["Tables without a primary key", len(check["no_key"]),
         "{}. SQLCheck has a rule for this, but it can never fire.".format(table_names(check["no_key"]))],
        ["Legacy tables with the prefix old_", len(check["old"]), "{}.".format(table_names(check["old"]))],
        ["Tables not linked to another table by a foreign key", len(check["unlinked"]),
         "Some of them may stand alone by design."],
        ["Columns ending in _id without a foreign key", len(check["ids"]),
         "They occur in {} tables. Some of them hold external identifiers, so this is an upper bound.".format(
             len({table for table, _ in check["ids"]}))],
    ])
    lines += ["The next table lists the pairs of tables that share at least {} columns, not counting common names such as "
              "id, project_id or created_at. The share refers to the smaller table of a pair. Some pairs may be "
              "intended, such as a history table or a table with the prefix old_.".format(MIN_SHARED_COLUMNS), ""]
    lines += markdown_table(["Tables", "Repeated columns", "Share of the smaller table", "Columns"],
                            [["{}, {}".format(place(first), place(second)), len(shared), "{}%".format(share),
                              ", ".join(shared)] for share, first, second, shared in check["pairs"]])
    return lines


def share(part, whole):
    return "{}%".format(round(100 * part / max(whole, 1)))


def affected_tables(dbdeo, copies):
    """Return a table with the number of tables that have a confirmed issue."""
    first, second = tables_with_confirmed(dbdeo[0]), tables_with_confirmed(copies[0])
    without_key = first | tables_with_confirmed(copies[0], (GENERIC_KEY,))
    total = dbdeo[0].tables
    rows = [[label, len(tables), share(len(tables), total)] for label, tables in (
        ("DbDeo", first), ("SQLCheck on the copy without backticks", second), ("Either tool", first | second),
        ("Either tool, without {}".format(GENERIC_KEY), without_key))]
    return (["The measure of schema debt used in this document is the number of tables with at least one confirmed "
             "issue. Both tables of a duplicate column are counted.", ""]
            + markdown_table(["Source", "Tables with confirmed issues", "Share of all {} tables".format(total)], rows))


def key_findings(dbdeo, unchanged, copies, checks):
    same = same_confirmed(dbdeo) and same_confirmed(unchanged) and same_confirmed(copies)
    scope = "in both schemas" if same and len(dbdeo) == 2 else "in {}".format(dbdeo[0].schema)
    first = tables_with_confirmed(dbdeo[0])
    every, without_key = first | tables_with_confirmed(copies[0]), first | tables_with_confirmed(copies[0], (GENERIC_KEY,))
    total = dbdeo[0].tables
    lines = ["- According to the rules of the two tools, confirmed issues affect at least {} of the {} tables ({}) {}. "
             "Without {}, which reflects only the common convention of naming a key id, the figure is {} tables ({}).".format(
                 len(every), total, share(len(every), total), scope, GENERIC_KEY, len(without_key),
                 share(len(without_key), total))]
    repeated = known_duplicate(checks[0]["tables"])
    if repeated:
        lines += ["- These figures are a lower bound, because the tools cannot compare tables. For example, they do not "
                  "report that {} repeat {} columns. The schema also has {} tables without a primary key and {} legacy "
                  "tables, as described in the section on issues outside the reach of the tools.".format(
                      " and ".join(place(name) for name in KNOWN_DUPLICATE), len(repeated), len(checks[0]["no_key"]),
                      len(checks[0]["old"]))]
    if len(dbdeo) > 1:
        schemas = in_words(run.schema for run in dbdeo)
        if same:
            lines += ["- The confirmed issues are identical in {}, so the compact version keeps all the schema debt that "
                      "could be confirmed. All differences between the two files are false alarms, hints or unclear "
                      "detections.".format(schemas)]
        else:
            lines += ["- The confirmed issues differ between {}.".format(schemas)]
    lines += ["- False alarms and hints make up {} of the detections of DbDeo and {} of those of SQLCheck, so the raw "
              "totals of the tools greatly overstate the issues present in the DDL.".format(
                  share_of_unfounded(dbdeo), share_of_unfounded(unchanged + copies))]
    shared = shared_issues(dbdeo[0], copies[0])
    if shared:
        lines += ["- Both tools independently report {}.".format(", and ".join(shared))]
    return lines + [""]


def limited_meaning(dbdeo, copies):
    """Return the paragraph on what a confirmation does and does not show."""
    def repeated(run):
        return sum(count(run, rule, CONFIRMED) for rule in REPEATED_DEFINITIONS)

    return ["A confirmation counts a structure that the rules of the tools regard as schema debt, and it does not judge "
            "how serious that structure is. For {}, the check largely repeats the definition of the rule, so it mainly "
            "shows that the tool read the DDL correctly. This applies to {} of the {} confirmed issues of DbDeo and to {} "
            "of the {} confirmed issues of SQLCheck on a copy without backticks. The check adds more information for "
            "Multicolumn Attribute, Metadata Tribbles and Recursive Dependency, where it separates real cases from "
            "accidental matches.".format(in_words(REPEATED_DEFINITIONS), repeated(dbdeo[0]),
                                         count(dbdeo[0], verdict=CONFIRMED), repeated(copies[0]),
                                         count(copies[0], verdict=CONFIRMED)), ""]


def preparation_section():
    """Return what DbDeo reads at each stage of the input preparation, from each ablation.xlsx."""
    from openpyxl import load_workbook

    rows, reference = [], None
    for folder in schema_folders(DBDEO):
        values = list(load_workbook(folder / "ablation.xlsx", data_only=True)["Overview"].iter_rows(values_only=True))
        reference = re.search(r"Reference: (\d+) tables, (\d+) foreign keys", values[1][0]).groups()
        start = next(index for index, row in enumerate(values) if row[0] == "Variant")
        for row in values[start + 1:]:
            if row[0]:
                record = dict(zip(values[start], row))
                rows.append([folder.name, record["Variant"]] + [record.get(name, NO_VARIANT)
                                                                for name in PREPARATION_COLUMNS])
    lines = ["DbDeo cannot read a MySQL dump directly, so each DDL is prepared for it. The table shows what DbDeo reads at",
             "each stage, compared with the {} tables and {} foreign keys in the DDL, and how the counts change.".format(
                 *reference),
             "The preparation neither adds nor removes tables or columns, but the results depend on it. The effect of",
             "each individual change is shown in the file `ablation.xlsx` of each schema. A dash means that DbDeo stopped",
             "with an error on that input.", ""]
    return lines + markdown_table(["Schema", "Stage"] + list(PREPARATION_COLUMNS), rows)


def method_notes(dbdeo):
    """Return what is needed to read the numbers correctly."""
    whole = ["{} of the {} false alarms in {}".format(
        sum(count(run, rule, FALSE_ALARM) for rule in run.how if run.how[rule].startswith("The whole rule")),
        count(run, verdict=FALSE_ALARM), run.schema) for run in dbdeo]
    return [
        "- **Assessment criteria.** The criteria were defined by the authors, and the assessment is fully automatic. Some "
        "of them rely on names: for example, a column for values is recognized by the word value in its name.",
        "- **Rules judged as a whole.** In DbDeo, {} come from rules judged as a whole rather than from a check of each "
        "detection. These judgements apply to MySQL with InnoDB, the system of the analyzed schema.".format(
            in_words(whole)),
        "- **Counts in SQLCheck.** Primary Key Does Not Exist and Foreign Key Does Not Exist can never fire in this "
        "version of the tool, so a count of 0 for these rules carries no information. NULL Usage and NOT NULL Usage are "
        "hints rather than problems, so they are not assessed.", ""]


def environment(folder):
    """Return the versions recorded in the README.md of a run."""
    text = (folder / "README.md").read_text(encoding="utf-8")
    return dict(re.findall(r"(?m)^- (Tool|Python|sqlparse|openpyxl|System|DbDeo sources SHA-256|Program SHA-256): (.+)$",
                           text))


def recorded_outputs(tool):
    """Return the recorded inputs, and how many of the recorded outputs match their hashes."""
    recorded = json.loads((SOURCES[tool] / "tests" / "expected_results.json").read_text(encoding="utf-8"))
    results = tool
    matching = sum((results / name).exists() and rs.file_hash(results / name) == digest
                   for name, digest in recorded["outputs"].items())
    return recorded["ddl"], matching, len(recorded["outputs"])


def reproducibility():
    dbdeo_inputs, dbdeo_matching, dbdeo_total = recorded_outputs(DBDEO)
    sqlcheck_inputs, sqlcheck_matching, sqlcheck_total = recorded_outputs(SQLCHECK)
    hashes = {Path(name).name: values["sha256"] for name, values in sqlcheck_inputs.items()}
    if hashes != {Path(name).name: values["sha256"] for name, values in dbdeo_inputs.items()}:
        sys.exit("The tools analyzed different DDL files.")

    first = environment(schema_folders(DBDEO)[0])
    second = environment(schema_folders(SQLCHECK)[0])
    lines = ["All results can be rebuilt from the DDL files with one command. The tools and all libraries are part of the",
             "package, so no internet connection is needed, and the only requirement is Python 3.13. The command takes",
             "one to two minutes on the machine listed further on. On Linux and macOS, it is usually `python3.13`.", "",
             "```", "python reproduce_all.py", "```", ""]
    lines += ["The command runs both tools on all schemas and then their automated tests, which compare every output byte",
              "for byte with the SHA-256 hashes recorded in `tests/expected_results.json` in the source of each tool. Only the",
              "`README.md` files of the runs are left out, as they record the time of a run. Finally, the command checks",
              "that this document and the detailed tables agree with the reports.", ""]
    lines += ["When this document was built, {} of the {} recorded outputs of DbDeo and {} of the {} recorded outputs of".format(
                  dbdeo_matching, dbdeo_total, sqlcheck_matching, sqlcheck_total),
              "SQLCheck matched their hashes. The recorded run was made on {}.".format(first["System"]),
              "The same outputs were reproduced on Windows 11 and macOS. The programs for Linux have not been run yet.", ""]
    lines += markdown_table(["Input", "SHA-256"], [["`{}`".format(name), "`{}`".format(digest)]
                                                   for name, digest in sorted(hashes.items())])
    lines += markdown_table(["Component", "Version"], [
        ["DbDeo", first["Tool"].split(", ")[1]],
        ["DbDeo sources", "SHA-256 `{}`".format(first["DbDeo sources SHA-256"])],
        ["SQLCheck", second["Tool"].split(", ")[1]],
        ["SQLCheck program", "SHA-256 `{}`".format(second["Program SHA-256"])],
        ["Python", first["Python"]],
        ["sqlparse", first["sqlparse"]],
        ["openpyxl", first["openpyxl"]],
        ["System", first["System"]],
    ])
    return lines


def report_links(tool, folders, suffix=""):
    return ["- [{0}{1}]({2}/{0}/{3}report_{0}{4}.xlsx)".format(
        folder.name, NO_BACKTICKS if suffix else "", tool.name, "no_backticks/" if suffix else "", suffix)
        for folder in folders]


def without_machine(text):
    """Leave out the lines that describe the computer of a run, which differ even if all results are the same."""
    machine = ("| Python |", "| System |", "| SQLCheck program |", "SQLCheck matched their hashes. The recorded run")
    return [line for line in (text or "").splitlines() if not line.startswith(machine)]


def finish(lines):
    return "\n".join(lines).rstrip("\n") + "\n"


def build_summary(dbdeo, unchanged, copies, checks):
    """Return the main document, which can be read on its own."""
    lines = ["# Technical debt of the database schema: summary", ""]
    lines += ["This document summarizes the analysis of the database schema used in the study with two tools, DbDeo [1]",
              "and SQLCheck [2]. Both detect schema debt, that is, database problems related to technical debt and to",
              "incorrect design or development of a schema. The analysis is a supporting part of the study: its purpose",
              "is to quantify the schema debt of this schema reliably, so that the schema can be described.", ""]
    lines += ["The figures below are backed by {}. Both documents are generated by".format(DETAILS_LINK),
              "`source/summary/schema_debt_summary.py` from the Excel reports of the tools, so they should be rebuilt after each new",
              "analysis rather than edited by hand.", ""]

    lines += ["## Key findings", ""]
    lines += key_findings(dbdeo, unchanged, copies, checks)

    lines += ["## Analyzed legacy database schemas", ""]
    lines += schema_section(checks)
    lines += ["Both tools read the DDL, so the analysis describes the structure of the schema.", ""]
    lines += ["- **DbDeo** was run on a prepared copy of each DDL, because it cannot read all of the MySQL syntax. The",
              "  preparation is described in [its README](../source/dbdeo/README.md).",
              "- **SQLCheck** was run twice on each DDL: on the unchanged file, which shows how the tool behaves on the",
              "  original dump, and on a copy without the backticks around names. The figures on the affected tables",
              "  use the copy, because backticks prevent the rules based on names from matching. The details are given",
              "  in [its README](../source/sqlcheck/README.md).", ""]

    lines += ["## How to read the assessment", ""]
    lines += ["A rule is a check made by a tool, and a detection is one report of a rule, that is, a possible schema debt",
              "issue found in the DDL. DbDeo calls its rules smells, and SQLCheck calls them anti-patterns. The assessment",
              "of the detections is not part of the tools. It was added in this project by a script, `assessment.py` in",
              "the code of each tool, which compares each detection with the table definitions in the DDL and therefore",
              "gives the same result on every run. The criteria of each rule are given in {}.".format(DETAILS_LINK), ""]
    lines += markdown_table(["Assessment", "Meaning"], [list(item) for item in MEANINGS])
    lines += limited_meaning(dbdeo, copies)
    lines += ["The raw totals of the tools combine confirmed issues with false alarms and hints, so the schema debt is",
              "measured here by the confirmed issues and by the tables they affect.", ""]

    lines += ["## Overview", ""]
    lines += markdown_table(["Tool", "Run", "Detections"] + list(VERDICTS),
                            overview("DbDeo", dbdeo) + overview("SQLCheck", unchanged + copies))
    lines += affected_tables(dbdeo, copies)
    lines += ["The counts of each rule, the false alarms by type and the list of confirmed issues are given in",
              "{}.".format(DETAILS_LINK), ""]

    lines += ["## Issues outside the reach of the tools", ""]
    lines += outside_section(checks)

    lines += ["## Notes on the method", ""]
    lines += method_notes(dbdeo)

    lines += ["## Reproducibility", ""]
    lines += reproducibility()

    lines += ["## References", ""]
    for reference in REFERENCES:
        lines += [reference, ""]
    return finish(lines)


def build_details(dbdeo, unchanged, copies):
    """Return the tables behind the summary."""
    sqlcheck = unchanged + copies
    all_runs_note = ["Each issue below was found in all runs of the tool, unless stated otherwise.", ""]

    lines = ["# Technical debt of the database schema: detailed tables", ""]
    lines += ["This document holds the tables behind [the summary](schema_debt_summary.md), which explains the schemas,",
              "the terms and the assessment. It is generated by `source/summary/schema_debt_summary.py` from the Excel reports of the",
              "tools, so it should be rebuilt with that script after each new analysis rather than edited by hand.", ""]

    lines += ["## DbDeo", "", "### Detections", ""]
    lines += counts_table(dbdeo)
    lines += ["### False alarms by type", ""]
    lines += false_alarms_table(dbdeo)
    lines += ["### Confirmed issues", ""] + all_runs_note
    lines += detection_list(dbdeo, CONFIRMED)
    lines += ["### Unclear detections", ""]
    lines += detection_list(dbdeo, UNCLEAR)
    lines += ["### Effect of the input preparation", ""]
    lines += preparation_section()

    lines += ["## SQLCheck", ""]
    lines += ["Backticks hide most of the issues from SQLCheck: in {}, it confirms {} detections in the unchanged file and"
              " {} in the copy without backticks.".format(unchanged[0].schema, count(unchanged[0], verdict=CONFIRMED),
                                                          count(copies[0], verdict=CONFIRMED)), ""]
    lines += ["### Detections", ""]
    lines += counts_table(sqlcheck)
    lines += ["### False alarms by type", ""]
    lines += false_alarms_table(sqlcheck)
    lines += ["### Confirmed issues", ""] + all_runs_note
    lines += detection_list(sqlcheck, CONFIRMED)
    lines += ["### Unclear detections", ""]
    lines += detection_list(sqlcheck, UNCLEAR)

    lines += ["## Rules and assessment criteria", "", "### DbDeo", ""]
    lines += rules_table(dbdeo)
    lines += ["### SQLCheck", ""]
    lines += rules_table(sqlcheck)

    lines += ["## Excel reports", "", "DbDeo:", ""]
    lines += report_links(DBDEO, schema_folders(DBDEO))
    lines += ["", "SQLCheck:", ""]
    lines += report_links(SQLCHECK, schema_folders(SQLCHECK))
    lines += report_links(SQLCHECK, schema_folders(SQLCHECK), "_no_backticks")
    return finish(lines)


def main():
    parser = argparse.ArgumentParser(description="Build the documents with the results of DbDeo and SQLCheck.")
    parser.add_argument("--check", action="store_true", help="only check that the documents are up to date")
    args = parser.parse_args()

    dbdeo = read_dbdeo()
    unchanged, copies = read_sqlcheck()
    documents = {SUMMARY: build_summary(dbdeo, unchanged, copies, structural_checks()),
                 DETAILS: build_details(dbdeo, unchanged, copies)}
    for target, text in documents.items():
        if args.check:
            current = target.read_bytes().decode("utf-8") if target.exists() else None
            if without_machine(current) != without_machine(text):
                sys.exit("{} is out of date. Run this script without --check.".format(target.name))
            print("{} is up to date.".format(target.name))
        else:
            target.write_bytes(text.encode("utf-8"))
            print("Written: {}".format(target))


if __name__ == "__main__":
    # When started with the system Python, restart in the environment of SQLCheck.
    if Path(sys.prefix).resolve() != rs.VENV_DIR.resolve():
        rs.ensure_environment()
        sys.exit(subprocess.call([str(rs.VENV_PY), str(Path(__file__).resolve())] + sys.argv[1:]))
    main()
