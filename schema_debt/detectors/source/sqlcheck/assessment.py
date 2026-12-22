"""Compare SQLCheck detections with the DDL, to show which of them have a basis.

This is not part of SQLCheck. Its rules are text patterns, so this module reads the
definitions of the tables and checks whether each detection agrees with them. Only the
DDL is checked, so the result says nothing about the data or the queries.

The first sentence of each reason is general, and any names follow it, because
schema_debt_summary.py groups the false alarms of a rule by that sentence.
"""
import collections
import re

QUERY = "Query"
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

Table = collections.namedtuple("Table", "columns primary_key foreign_keys text")

NAME = r"([`\"\[\]\w.]+)"
CREATE = re.compile(r"create\s+(?:\w+\s+)*?table\s+(?:if\s+not\s+exists\s+)?" + NAME + r"\s*\(", re.IGNORECASE)
ALTER = re.compile(r"alter\s+table\s+" + NAME + r"([^;]*);", re.IGNORECASE)
PRIMARY = re.compile(r"primary\s+key[^(]*\(([^)]*)\)", re.IGNORECASE)
FOREIGN = re.compile(r"foreign\s+key[^(]*\(([^)]*)\)\s*references\s+" + NAME, re.IGNORECASE)
INLINE_FOREIGN = re.compile(r"\breferences\s+" + NAME, re.IGNORECASE)
# Without quoting, "key varchar(45)" is a column, so an index needs a name in its parentheses.
NOT_A_COLUMN = re.compile(r"constraint\b|check\b|unique\s*\(|(?:unique\s+|fulltext\s+|spatial\s+)?(?:key|index)\s+"
                          r"(?:\S+\s*)?\(\s*[`\"]?[a-z_]", re.IGNORECASE)


def plain(name):
    """Return a name in lower case, without quoting or schema prefix."""
    return re.sub(r"[`\"\[\]]", "", name).split(".")[-1].lower()


def names(text):
    """Return the columns of a key, without index lengths such as a(10)."""
    return [plain(name.split("(")[0].strip()) for name in text.split(",")]


def split_body(text, start):
    """Return the definitions in the parentheses opening at start, and the end of them."""
    parts, depth, current, quoted = [], 0, "", False
    for index in range(start, len(text)):
        char = text[index]
        quoted = quoted != (char == "'")
        depth += not quoted and char == "("
        depth -= not quoted and char == ")"
        if depth == 0 and not quoted:
            break
        if char == "," and depth == 1 and not quoted:
            parts.append(current.strip())
            current = ""
        elif index > start:
            current += char
    parts.append(current.strip())
    return parts, index


def read_tables(ddl_text):
    """Return {table: Table} for all CREATE TABLE statements of a DDL."""
    tables = {}
    for match in CREATE.finditer(ddl_text):
        parts, end = split_body(ddl_text, match.end() - 1)
        columns, primary, foreign = {}, [], []
        for part in parts:
            table_key = PRIMARY.match(re.sub(r"(?i)^constraint\s+\S+\s+", "", part))
            reference = FOREIGN.search(part)
            if table_key:
                primary += names(table_key.group(1))
            elif reference:
                foreign += [(column, plain(reference.group(2))) for column in names(reference.group(1))]
            elif not NOT_A_COLUMN.match(part) and len(part.split()) > 1:
                column = plain(part.split()[0])
                columns[column] = part.split()[1].lower()
                if re.search(r"(?i)\bprimary\s+key\b", part):
                    primary.append(column)
                inline = INLINE_FOREIGN.search(part)
                if inline:
                    foreign.append((column, plain(inline.group(1))))
        tables[plain(match.group(1))] = Table(columns, primary, foreign, ddl_text[match.start():end + 1])

    for name, changes in ALTER.findall(ddl_text):
        table = tables.get(plain(name))
        if table:
            for match in PRIMARY.finditer(changes):
                table.primary_key.extend(names(match.group(1)))
            for match in FOREIGN.finditer(changes):
                table.foreign_keys.extend((column, plain(match.group(2))) for column in names(match.group(1)))
    return tables


def named(columns):
    """Return a sentence with the columns a reason refers to."""
    return "{}: {}.".format("Column" if len(columns) == 1 else "Columns", ", ".join(columns))


def check_generic_key(table, info, match):
    if "id" in info.primary_key:
        return CONFIRMED, "The primary key is a column with the generic name id."
    if "id" in info.columns:
        return FALSE_ALARM, "The table has a column named id, but it is not the primary key."
    return FALSE_ALARM, "The table has no column named id."


def check_multi_valued(table, info, match):
    found = [c for c, kind in info.columns.items() if c.endswith("id") and re.match("varchar|text", kind)]
    keys = set(info.primary_key) | {column for column, _ in info.foreign_keys}
    others = [c for c in found if c not in keys]
    if others:
        return UNCLEAR, "The column is not a key, so only the stored data can show whether it holds a list of " \
                        "values. {}".format(named(others))
    if found:
        return FALSE_ALARM, "A primary or foreign key holds a single value rather than a list. {}".format(named(found))
    return FALSE_ALARM, "The table has no text column with a name ending in id."


def check_recursive(table, info, match):
    targets = sorted({target for _, target in info.foreign_keys})
    if table in targets:
        return CONFIRMED, "The table has a foreign key to itself."
    similar = ", ".join(target for target in targets if target.startswith(table))
    return FALSE_ALARM, "The table has no foreign key to itself. The rule matched {}.".format(similar or "other text")


def check_tribbles(table, info, match):
    # The rule needs a space after the name, so a name in backticks does not count.
    text = info.text.lower()
    numbered = [name for name in [table] + list(info.columns) if re.search(r"\d$", name) and name + " " in text]
    if numbered:
        return CONFIRMED, "The table has numbered names, which suggest repeated attributes. Names: {}.".format(
            ", ".join(numbered))
    return FALSE_ALARM, "The table has no numbered name that is visible to the rule. The rule matched {}.".format(
        match.strip() or "other text")


def check_files(table, info, match):
    found = [c for c, kind in info.columns.items() if c.endswith("path") and kind.startswith("varchar")]
    if found:
        return CONFIRMED, "The name of this text column indicates that it holds a file path. {}".format(named(found))
    return FALSE_ALARM, "The table has no text column with a name ending in path."


def check_attribute_value(table, info, match):
    values = [c for c in info.columns if "value" in c]
    if values:
        return UNCLEAR, "The column may hold attribute values, which only the stored data can show. {}".format(
            named(values))
    return FALSE_ALARM, "The table has no column for values, so it does not store attributes as rows."


def check_imprecise(table, info, match):
    found = [c for c, kind in info.columns.items() if re.match("float|real|double", kind)]
    if found:
        return CONFIRMED, "The column has a floating point type, which stores approximate values. {}".format(named(found))
    return FALSE_ALARM, "The table has no floating point column. The rule matched {}.".format(match.strip() or "other text")


# The check of each rule, and how it works, as shown in the Assessment sheet.
CHECKS = {
    "Generic Primary Key": (check_generic_key, "Confirmed if a column named id belongs to the primary key."),
    "Multi-Valued Attribute": (check_multi_valued, "A false alarm if the matching columns are keys, as a key holds a "
                                                   "single value. Unclear otherwise, as only the stored data can "
                                                   "reveal a list."),
    "Recursive Dependency": (check_recursive, "Confirmed if the table has a foreign key to itself."),
    "Metadata Tribbles": (check_tribbles, "Confirmed if a column or table name ending in a digit is visible to the rule. "
                                          "Otherwise the rule matched something else, such as a character set or the "
                                          "name of a key."),
    "Files Are Not SQL Data Types": (check_files, "Confirmed if a text column has a name ending in path."),
    "Entity-Attribute-Value Pattern": (check_attribute_value, "A false alarm if the table has no column for values, "
                                                              "and unclear otherwise."),
    "Imprecise Data Type": (check_imprecise, "Confirmed if a column has a floating point type."),
}


def assess_row(row, tables):
    """Return the assessment of one detection and the reason for it."""
    rule, category, risk, table, match = row[:5]
    info = tables.get(table.lower())
    if risk == "Hint":
        return NOT_ASSESSED, "SQLCheck reports this as a hint rather than a problem."
    if info is None:
        return NOT_ASSESSED, "The statement does not create a table in this DDL."
    if category == QUERY:
        return FALSE_ALARM, "The rule is designed for queries, and this statement contains none."
    if rule in CHECKS:
        return CHECKS[rule][0](table.lower(), info, match)
    return NOT_ASSESSED, "No verification has been defined for this rule."


def assess(rows, ddl_text):
    """Return the assessment of each detection, in the order of the rows."""
    tables = read_tables(ddl_text)
    return [assess_row(row, tables) for row in rows]


def describe(row):
    """Return how the detections of a rule are assessed, given one of them."""
    rule, category, risk = row[:3]
    if risk == "Hint":
        return "Not assessed, as SQLCheck reports it as a hint rather than a problem."
    if category == QUERY:
        return "A false alarm, as the rule is designed for queries and a CREATE TABLE statement contains none."
    return CHECKS[rule][1] if rule in CHECKS else "Not assessed, as no verification has been defined for this rule."
