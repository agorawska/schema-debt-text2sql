"""Compare DbDeo detections with the DDL, to show which of them have a basis.

This is not part of DbDeo. Some rules can be checked for each detection, by reading the
definitions of the tables. Others can only be judged as a whole, because they depend on
the database system or on queries. The analyzed schemas come from MySQL with InnoDB, and
only the DDL is checked, so the result says nothing about the data or the queries.

The first sentence of each reason is general, and any names follow it, because
schema_debt_summary.py groups the false alarms of a rule by that sentence.
"""
import collections
import re

CONFIRMED, FALSE_ALARM, UNCLEAR, NOT_ASSESSED = "Confirmed", "False alarm", "Unclear", "Not assessed"
VERDICTS = (CONFIRMED, FALSE_ALARM, UNCLEAR, NOT_ASSESSED)
MEANINGS = (
    (CONFIRMED, "The schema debt issue reported by the tool is actually present in the DDL. The schema contains the "
                "structure described by the rule, although this alone does not prove a design flaw."),
    (FALSE_ALARM, "The reported issue is not present in the DDL, or the rule does not apply to it. For example, a text "
                  "pattern may match an unrelated part of a statement, or the rule may have been designed for queries "
                  "or for another database system."),
    (UNCLEAR, "The DDL alone is not sufficient to decide whether the reported issue is present, because the answer "
              "depends on the stored data or on information missing from the file."),
    (NOT_ASSESSED, "The detection was not evaluated, either because the tool reports it as a hint rather than a "
                   "problem, or because no verification has been defined for the rule."),
)
GOD_TABLE_LIMIT = 10


def base_type(kind):
    """Return a column type without its size, such as varchar for varchar(255)."""
    return re.match(r"\w*", kind).group(0)


def check_god_table(row, tables):
    count = len(tables[row[2]][0])
    if count > GOD_TABLE_LIMIT:
        return CONFIRMED, "The table has more than {} columns. Number of columns: {}.".format(GOD_TABLE_LIMIT, count)
    return FALSE_ALARM, "The table has no more than {} columns. Number of columns: {}.".format(GOD_TABLE_LIMIT, count)


def check_duplicate(row, tables):
    _, _, table, column, _, other = row
    here = tables[table][0].get(column)
    there = tables.get(other, ({}, []))[0].get(column)
    if not here or not there:
        return NOT_ASSESSED, "The column could not be found in both tables."
    if base_type(here) != base_type(there):
        return CONFIRMED, "The column has different base types in the two tables. Types: {} here and {} in {}.".format(
            here, there, other)
    return FALSE_ALARM, "The column has the same base type in both tables."


def check_multicolumn(row, tables):
    groups = collections.defaultdict(list)
    for column in tables[row[2]][0]:
        if re.search(r"\d", column):
            groups[re.sub(r"\d+", "#", column)].append(column)
    numbered = [column for group in groups.values() if len(group) > 1 for column in group]
    if numbered:
        return CONFIRMED, "The column names differ only by a number, which suggests repeated attributes. " \
                          "Columns: {}.".format(", ".join(numbered))
    return FALSE_ALARM, "No column names in this table differ only by a number. The rule matched a prefix with a digit."


def check_adjacency(row, tables):
    if any(target == row[2] for _, target in tables[row[2]][1]):
        return CONFIRMED, "The table has a foreign key to itself."
    return FALSE_ALARM, "The table has no foreign key to itself."


def check_metadata(row, tables):
    values = [column for column in tables[row[2]][0] if "value" in column.lower()]
    if values:
        return UNCLEAR, "The column may hold attribute values, which only the stored data can show. " \
                        "Columns: {}.".format(", ".join(values))
    return FALSE_ALARM, "The table has no column for values, so it does not store attributes as rows."


# The check of each smell, and how it works, as shown in the Assessment sheet.
CHECKS = {
    "God Table": (check_god_table, "Each detection is confirmed if the table has more than 10 columns. The "
                                   "limit comes from DbDeo and is low, so a confirmed table is not necessarily too large."),
    "Duplicate Column Names": (check_duplicate, "Each detection is confirmed if the two columns have different "
                                                "base types. The same name may still refer to different things in the "
                                                "two tables."),
    "Multicolumn Attribute": (check_multicolumn, "Each detection is confirmed if at least two columns differ "
                                                 "only by a number."),
    "Adjacency List": (check_adjacency, "Each detection is confirmed if the table has a foreign key to itself."),
    "Metadata as Data": (check_metadata, "Each detection is a false alarm if the table has no column for "
                                         "values, and unclear otherwise."),
}
# Rules judged as a whole: the assessment, the reason for a detection, and how it works.
WHOLE_RULES = {
    ("Obsolete Column Types", None): (
        FALSE_ALARM, "This is a regular, non-deprecated type in MySQL, while the rule originates from SQL Server.",
        "The whole rule is treated as a false alarm, because it originates from SQL Server and these types are not "
        "deprecated in MySQL."),
    ("Index Shotgun", 1): (
        UNCLEAR, "The file contains no CREATE INDEX statement, but indexes may have been left out of it.",
        "The whole rule is treated as unclear, because the file contains no CREATE INDEX statement, but indexes may "
        "have been left out of it."),
    ("Index Shotgun", 2): (
        FALSE_ALARM, "InnoDB requires an index on a column referenced by a foreign key, so the index exists.",
        "The whole rule is treated as a false alarm, because DbDeo checks the column referenced by a foreign key, and "
        "InnoDB requires an index on it."),
    ("Index Shotgun", 3): (
        FALSE_ALARM, "The rule requires queries, which a DDL file does not contain.",
        "The whole rule is treated as a false alarm, because it requires queries, which a DDL file does not contain."),
}


def whole_rule(name, variant):
    return WHOLE_RULES.get((name, variant if name == "Index Shotgun" else None))


def assess_row(row, tables):
    """Return the assessment of one detection and the reason for it."""
    name, variant, table = row[:3]
    rule = whole_rule(name, variant)
    if rule:
        return rule[:2]
    if name in CHECKS and table in tables:
        return CHECKS[name][0](row, tables)
    return NOT_ASSESSED, "No verification has been defined for this rule."


def assess(rows, tables, renamed):
    """Return the assessment of each detection, in the order of the rows.

    The rows hold the original names of tables, and the tables those of the flattened DDL.
    """
    originals = {name + "_tbl": name for name in renamed}
    known = {originals.get(name, name): (columns, [(column, originals.get(target, target)) for column, target in keys])
             for name, (columns, keys) in tables.items()}
    return [assess_row(row, known) for row in rows]


def describe(name, variant):
    """Return how the detections of a smell are assessed."""
    rule = whole_rule(name, variant)
    if rule:
        return rule[2]
    return CHECKS[name][1] if name in CHECKS else "Not assessed, as no verification has been defined for this rule."
