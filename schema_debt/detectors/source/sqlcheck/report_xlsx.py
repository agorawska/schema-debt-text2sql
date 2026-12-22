"""Build a readable Excel report from SQLCheck output. Used by run_sqlcheck.py."""
import collections
import datetime
import re
import zipfile
from xml.sax.saxutils import escape

from openpyxl import Workbook
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

from assessment import CONFIRMED, FALSE_ALARM, MEANINGS, NOT_ASSESSED, QUERY, UNCLEAR, VERDICTS, assess, describe

LOGICAL, PHYSICAL, APPLICATION = "Logical design", "Physical design", "Application"
NO_TABLE = "(no table)"
ON_QUERIES = "The rule is designed for queries, so a match in a DDL is accidental."

# Rule, category and how it works in the SQLCheck source code, in the order of the Summary sheet.
RULES = (
    ("Multi-Valued Attribute", LOGICAL, "The rule matches the text 'id varchar', 'id text' or 'id regexp', so it fires on any text column with a name ending in id."),
    ("Recursive Dependency", LOGICAL, "The rule matches a foreign key to a name starting with the table name. Without backticks it therefore also matches other tables, such as course_stage for course. It misses a multi-line CREATE TABLE with the parenthesis on the next line."),
    ("Primary Key Does Not Exist", LOGICAL, "The rule is meant to report a CREATE statement without 'primary key'. It can never fire in this version, because of a condition in CheckPattern (checker.cpp), so a count of 0 carries no information."),
    ("Generic Primary Key", LOGICAL, "The rule matches a column named id in any role, not only in a primary key."),
    ("Foreign Key Does Not Exist", LOGICAL, "The rule is meant to report a CREATE statement without 'foreign key'. It can never fire in this version, because of a condition in CheckPattern (checker.cpp), so a count of 0 carries no information."),
    ("Entity-Attribute-Value Pattern", LOGICAL, "The rule matches the word 'attribute' in a table name."),
    ("Metadata Tribbles", LOGICAL, "The rule matches any word that ends in a digit and is followed by a space. It therefore also matches character sets such as utf8 and the names of keys, and fires on tables without numbered columns."),
    ("Imprecise Data Type", PHYSICAL, "The rule matches the text 'float', 'real' or 'double precision'. The MySQL type DOUBLE alone does not match."),
    ("Values In Definition", PHYSICAL, "The rule matches the text ' enum' or ' in ('."),
    ("Files Are Not SQL Data Types", PHYSICAL, "The rule matches the text 'path varchar' or a call to unlink."),
    ("Too Many Indexes", PHYSICAL, "The rule is based on the word 'index' in a CREATE statement."),
    ("Index Attribute Order", PHYSICAL, "The rule matches any CREATE INDEX statement, as a reminder to check the column order."),
    ("Readable Passwords", APPLICATION, "The rule matches the text 'password varchar', 'password text', 'pwd varchar' or 'pwd text'."),
    ("NULL Usage", QUERY, "The rule matches the word null, so it fires on every nullable column. It is a hint rather than a problem."),
    ("NOT NULL Usage", QUERY, "The rule matches the text 'not null' in a CREATE statement. It is a hint rather than a problem."),
    ("SELECT *", QUERY, ON_QUERIES),
    ("JOIN Without Equality Check", QUERY, ON_QUERIES),
    ("String Concatenation", QUERY, ON_QUERIES),
    ("GROUP BY Usage", QUERY, ON_QUERIES),
    ("ORDER BY RAND Usage", QUERY, ON_QUERIES),
    ("Pattern Matching Usage", QUERY, ON_QUERIES),
    ("Spaghetti Query Alert", QUERY, "The rule depends only on the length of a statement, so a long CREATE TABLE matches."),
    ("Reduce Number of JOINs", QUERY, ON_QUERIES),
    ("Eliminate Unnecessary DISTINCT Conditions", QUERY, ON_QUERIES),
    ("Implicit Column Usage", QUERY, ON_QUERIES),
    ("HAVING Clause Usage", QUERY, ON_QUERIES),
    ("Nested sub queries", QUERY, ON_QUERIES),
    ("OR Usage", QUERY, ON_QUERIES),
    ("UNION Usage", QUERY, ON_QUERIES),
    ("DISTINCT & JOIN Usage", QUERY, ON_QUERIES),
)
CATEGORIES = {"LOGICAL_DATABASE_DESIGN": LOGICAL, "PHYSICAL_DATABASE_DESIGN": PHYSICAL,
              "QUERY": QUERY, "APPLICATION": APPLICATION}
RISKS = {"HIGH RISK": "High", "MEDIUM RISK": "Medium", "LOW RISK": "Low", "HINTS": "Hint"}

STATEMENT = re.compile(r"^SQL Statement at line (\d+): (.*)$")
FINDING = re.compile(r"^\[[^\]]+\]: \((.+?)\) \((\w+) ANTI-PATTERN\) (.+)$")
MATCH = re.compile(r"^\[Matching Expression: (.*) at lines? ([\d, ]+)\]$")
TABLE = re.compile(r"\b(?:create\s+(?:\w+\s+)*?table\s+(?:if\s+not\s+exists\s+)?|alter\s+table\s+|\bon\s+)([`\"\[\]\w.]+)",
                   re.IGNORECASE)

FONT = "Arial"
NAVY = "1F3864"
PALE = "DCE6F1"
GRID = Side(style="thin", color="BFBFBF")
BORDER = Border(left=GRID, right=GRID, top=GRID, bottom=GRID)
FIXED_TIME = datetime.datetime(2000, 1, 1)
VERDICT_COLORS = {CONFIRMED: "C6E0B4", FALSE_ALARM: "F8CBAD", UNCLEAR: "FFE699", NOT_ASSESSED: "E7E6E6"}
ADDED = "2E75B6"  # headers of the columns added by this project


def table_name(sql):
    """Return the table a statement belongs to, without quoting or schema prefix."""
    match = TABLE.search(sql)
    return re.sub(r"[`\"\[\]]", "", match.group(1)).split(".")[-1] if match else NO_TABLE


def list_tables(ddl_text):
    """Return the names of all tables created in a DDL, in order."""
    pattern = r"(?im)^\s*(create\s+(?:\w+\s+)*?table\s+(?:if\s+not\s+exists\s+)?[`\"\[\]\w.]+)"
    return list(dict.fromkeys(table_name(match) for match in re.findall(pattern, ddl_text)))


def matching_text(lines, index):
    """Return the "Matching Expression" entry at a line, which SQLCheck can wrap over several lines."""
    if index >= len(lines) or not lines[index].startswith("[Matching Expression:"):
        return ""
    text = lines[index]
    while not text.endswith("]") and index + 1 < len(lines):
        index += 1
        text += " " + lines[index]
    return text


def parse_output(text):
    """Turn SQLCheck output into rows (rule, category, risk, table, match, lines, statement line)."""
    rows, statement, number, reading = [], "", "", False
    lines = text.splitlines()
    for index, line in enumerate(lines):
        started = STATEMENT.match(line)
        finding = FINDING.match(line)
        if started:
            number, statement, reading = int(started.group(1)), started.group(2), True
        elif finding:
            reading = False
            risk, category, rule = finding.groups()
            match = MATCH.match(matching_text(lines, index + 1))
            rows.append((rule, CATEGORIES.get(category, category), RISKS.get(risk, risk), table_name(statement),
                         match.group(1) if match else "", match.group(2) if match else "", number))
        elif reading:
            statement += " " + line
    return rows


def parse_summary(text):
    """Return the totals SQLCheck prints at the end of its output."""
    found = re.findall(r"(All Anti-Patterns and Hints|High Risk|Medium Risk|Low Risk|Hints)\s*::\s*(\d+)", text)
    return {name: int(value) for name, value in found}


def new_workbook():
    """Return a workbook that remembers the values of its formulas."""
    workbook = Workbook()
    workbook.cached_values = {}
    return workbook


def put_formula(sheet, row, column, formula, value):
    """Write a formula together with its value, which save_workbook stores in the file."""
    cell = sheet.cell(row=row, column=column, value=formula)
    sheet.parent.cached_values[(sheet.title, cell.coordinate)] = value


def store_values(xml, values):
    """Insert the values of formulas into the XML of one sheet."""
    def insert(match):
        value = values[match.group(1)]
        kind = ' t="str"' if isinstance(value, str) else ""
        text = escape(value) if isinstance(value, str) else repr(value)
        return '<c r="{}"{}{}>{}<v>{}</v></c>'.format(match.group(1), match.group(2), kind, match.group(3), text)

    return re.sub(r'<c r="([A-Z]+\d+)"([^>]*)>(<f>.*?</f>)<v\s*/></c>', insert, xml)


def save_workbook(workbook, path):
    """Save a workbook with formula values, in a form that does not depend on the system.

    openpyxl writes formulas without their values, so previews and Excel's Protected
    View would show them as empty. There is no compression, as the output of zlib can
    differ between systems, and all timestamps are fixed.
    """
    workbook.calculation.fullCalcOnLoad = True
    workbook.properties.created = FIXED_TIME
    workbook.save(path)

    sheets = {"xl/worksheets/sheet{}.xml".format(index): sheet.title
              for index, sheet in enumerate(workbook.worksheets, start=1)}
    with zipfile.ZipFile(path) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    for name, title in sheets.items():
        values = {cell: value for (sheet, cell), value in workbook.cached_values.items() if sheet == title}
        files[name] = store_values(files[name].decode("utf-8"), values).encode("utf-8")
    core = files["docProps/core.xml"].decode("utf-8")
    stamp = FIXED_TIME.strftime("%Y-%m-%dT%H:%M:%SZ")
    files["docProps/core.xml"] = re.sub(r"(<dcterms:modified[^>]*>)[^<]*", r"\g<1>" + stamp, core).encode("utf-8")

    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=FIXED_TIME.timetuple()[:6])
            info.create_system = 0
            info.external_attr = 0
            archive.writestr(info, files[name])


def style_header(sheet, row, last_column):
    for index in range(1, last_column + 1):
        cell = sheet.cell(row=row, column=index)
        cell.font = Font(name=FONT, size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER


def style_body(sheet, first_row, last_row, last_column, centered=()):
    for row in sheet.iter_rows(min_row=first_row, max_row=last_row, max_col=last_column):
        for cell in row:
            cell.font = Font(name=FONT, size=10)
            cell.border = BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=True,
                                       horizontal="center" if cell.column in centered else None)


def set_widths(sheet, widths):
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width


def set_page(sheet):
    sheet.sheet_view.showGridLines = False
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0
    sheet.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)


def add_title(sheet, title, subtitle):
    sheet["A1"] = title
    sheet["A1"].font = Font(name=FONT, size=14, bold=True, color=NAVY)
    sheet["A2"] = subtitle
    sheet["A2"].font = Font(name=FONT, size=10, color="595959")


def build_summary(sheet, ddl_name, rows, last_row):
    counts = collections.Counter(row[0] for row in rows)
    add_title(sheet, "Database schema anti-patterns – SQLCheck results", "File: {}".format(ddl_name))
    header = 4
    for index, text in enumerate(("Rule", "Category", "Detections", "How the rule works"), start=1):
        sheet.cell(row=header, column=index, value=text)
    style_header(sheet, header, 4)
    first = header + 1
    for offset, (rule, category, note) in enumerate(RULES):
        row = first + offset
        sheet.cell(row=row, column=1, value=rule)
        sheet.cell(row=row, column=2, value=category)
        put_formula(sheet, row, 3, "=COUNTIF(Detections!$A$2:$A${},A{})".format(last_row, row), counts[rule])
        sheet.cell(row=row, column=4, value=note)
    total = first + len(RULES)
    sheet.cell(row=total, column=1, value="Total")
    put_formula(sheet, total, 3, "=SUM(C{}:C{})".format(first, total - 1), sum(counts[r[0]] for r in RULES))
    style_body(sheet, first, total, 4, centered=(3,))
    for index in range(1, 5):
        sheet.cell(row=total, column=index).font = Font(name=FONT, size=10, bold=True)
        sheet.cell(row=total, column=index).fill = PatternFill("solid", fgColor=PALE)
    set_widths(sheet, (38, 16, 12, 90))
    sheet.freeze_panes = sheet.cell(row=first, column=1)
    set_page(sheet)


def build_coverage(sheet, tables, rows, last_row):
    add_title(sheet, "Table coverage", "How many tables are affected. Query rules and hints are separate, "
                                        "as they say little about a schema.")

    def values(table):
        own = [r for r in rows if r[3] == table]
        schema = [r for r in own if r[1] != QUERY]
        serious = [r for r in schema if r[2] in ("High", "Medium")]
        label = ("High or medium risk" if serious else "Low risk only" if schema
                 else "Query rules or hints only" if own else "No detections")
        return len(own), len(schema), len(serious), label

    data = {table: values(table) for table in tables}
    ordered = sorted(tables, key=lambda t: (-data[t][2], -data[t][1], -data[t][0], t))
    summary_first, list_header = 5, 12
    first, last = list_header + 1, list_header + len(ordered)
    span = {letter: "${0}${1}:${0}${2}".format(letter, first, last) for letter in "ABCD"}

    for index, text in enumerate(("Measure", "Tables", "Share of all tables"), start=1):
        sheet.cell(row=summary_first - 1, column=index, value=text)
    style_header(sheet, summary_first - 1, 3)
    measures = (
        ("All tables", "=COUNTA({A})", len(ordered)),
        ("With any SQLCheck detection", '=COUNTIF({B},">0")', sum(v[0] > 0 for v in data.values())),
        ("With a schema rule (not a query rule or hint)", '=COUNTIF({C},">0")', sum(v[1] > 0 for v in data.values())),
        ("With a high or medium risk schema rule", '=COUNTIF({D},">0")', sum(v[2] > 0 for v in data.values())),
        ("Without any schema rule", "=COUNTIF({C},0)", sum(v[1] == 0 for v in data.values())),
        ("Without any detection", "=COUNTIF({B},0)", sum(v[0] == 0 for v in data.values())),
    )
    for offset, (label, formula, value) in enumerate(measures):
        row = summary_first + offset
        sheet.cell(row=row, column=1, value=label)
        put_formula(sheet, row, 2, formula.format(**span), value)
        put_formula(sheet, row, 3, "=B{}/$B${}".format(row, summary_first), value / max(len(ordered), 1))
    style_body(sheet, summary_first, summary_first + len(measures) - 1, 3, centered=(2, 3))
    for row in range(summary_first, summary_first + len(measures)):
        sheet.cell(row=row, column=3).number_format = "0.0%"

    headers = ("Table", "All detections", "Schema rules", "High or medium risk schema rules", "Status")
    for index, text in enumerate(headers, start=1):
        sheet.cell(row=list_header, column=index, value=text)
    style_header(sheet, list_header, 5)
    sheet.row_dimensions[list_header].height = 44
    table_range = "Detections!$D$2:$D${}".format(last_row)
    category_range = "Detections!$B$2:$B${}".format(last_row)
    risk_range = "Detections!$C$2:$C${}".format(last_row)
    for row, table in enumerate(ordered, start=first):
        count, schema, serious, label = data[table]
        sheet.cell(row=row, column=1, value=table)
        put_formula(sheet, row, 2, "=COUNTIF({},$A{})".format(table_range, row), count)
        put_formula(sheet, row, 3, '=COUNTIFS({0},$A{1},{2},"<>Query")'.format(table_range, row, category_range), schema)
        put_formula(sheet, row, 4, '=COUNTIFS({0},$A{1},{2},"<>Query",{3},"High")+COUNTIFS({0},$A{1},{2},"<>Query",{3},"Medium")'
                    .format(table_range, row, category_range, risk_range), serious)
        put_formula(sheet, row, 5, '=IF(D{0}>0,"High or medium risk",IF(C{0}>0,"Low risk only",'
                                   'IF(B{0}>0,"Query rules or hints only","No detections")))'.format(row), label)
    style_body(sheet, first, last, 5, centered=(2, 3, 4, 5))
    set_widths(sheet, (48, 12, 14, 16, 26))
    sheet.auto_filter.ref = "A{}:E{}".format(list_header, last)
    sheet.freeze_panes = sheet.cell(row=first, column=2)
    set_page(sheet)


def build_detections(sheet, rows, verdicts):
    headers = ("Rule", "Category", "Risk", "Table", "Matched text", "Lines", "Statement line", "Assessment", "Why")
    sheet.append(headers)
    for row, verdict in zip(rows, verdicts):
        sheet.append(tuple(row) + tuple(verdict))
    style_header(sheet, 1, len(headers))
    style_body(sheet, 2, len(rows) + 1, len(headers), centered=(3, 7, 8))
    for column in (8, 9):
        sheet.cell(row=1, column=column).fill = PatternFill("solid", fgColor=ADDED)
    for row, verdict in enumerate(verdicts, start=2):
        sheet.cell(row=row, column=8).fill = PatternFill("solid", fgColor=VERDICT_COLORS[verdict[0]])
    set_widths(sheet, (34, 16, 9, 40, 30, 22, 11, 13, 60))
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = "A1:I{}".format(max(len(rows) + 1, 2))
    set_page(sheet)


def build_by_table(sheet, rows, last_row):
    schema = [r for r in rows if r[1] != QUERY and r[3] != NO_TABLE]
    names = [rule[0] for rule in RULES if any(r[0] == rule[0] for r in schema)]
    counts = collections.Counter((r[3], r[0]) for r in schema)
    tables = sorted({r[3] for r in schema}, key=lambda t: (-sum(counts[(t, n)] for n in names), t))

    sheet.append(["Table"] + names + ["Total"])
    total_column = len(names) + 2
    style_header(sheet, 1, total_column)
    sheet.row_dimensions[1].height = 56
    for row, table in enumerate(tables, start=2):
        sheet.cell(row=row, column=1, value=table)
        for column, name in enumerate(names, start=2):
            put_formula(sheet, row, column, "=COUNTIFS(Detections!$D$2:$D${0},$A{1},Detections!$A$2:$A${0},{2}$1)".format(
                last_row, row, get_column_letter(column)), counts[(table, name)])
        put_formula(sheet, row, total_column, "=SUM(B{0}:{1}{0})".format(row, get_column_letter(total_column - 1)),
                    sum(counts[(table, name)] for name in names))
    last = len(tables) + 1
    style_body(sheet, 2, last, total_column, centered=tuple(range(2, total_column + 1)))
    for row in sheet.iter_rows(min_row=2, max_row=last, min_col=2, max_col=total_column):
        for cell in row:
            cell.number_format = "0;-0;;@"  # show zeros as blanks so the counts stand out
        row[-1].font = Font(name=FONT, size=10, bold=True)
    if tables:
        letter = get_column_letter(total_column)
        sheet.conditional_formatting.add("{0}2:{0}{1}".format(letter, last), ColorScaleRule(
            start_type="min", start_color="FFFFFF", end_type="max", end_color="F4B183"))
    set_widths(sheet, [40] + [13] * len(names) + [9])
    sheet.freeze_panes = "B2"
    sheet.auto_filter.ref = "A1:{}{}".format(get_column_letter(total_column), max(last, 2))
    set_page(sheet)


def build_comparison(sheet, rows, variant_rows, last_row):
    """Compare the detections for the original file with those for a copy without backticks."""
    add_title(sheet, "Effect of removing backticks", "Same schema, backticks around names removed. "
                                                      "Details: the no_backticks folder.")
    original = collections.Counter(row[0] for row in rows)
    changed = collections.Counter(row[0] for row in variant_rows)
    rules = [rule for rule in RULES if original[rule[0]] or changed[rule[0]]]
    header = 4
    for index, text in enumerate(("Rule", "Category", "Original file", "Without backticks", "Change"), start=1):
        sheet.cell(row=header, column=index, value=text)
    style_header(sheet, header, 5)
    first = header + 1
    for row, (rule, category, _) in enumerate(rules, start=first):
        sheet.cell(row=row, column=1, value=rule)
        sheet.cell(row=row, column=2, value=category)
        put_formula(sheet, row, 3, "=COUNTIF(Detections!$A$2:$A${},A{})".format(last_row, row), original[rule])
        sheet.cell(row=row, column=4, value=changed[rule])
        put_formula(sheet, row, 5, "=D{0}-C{0}".format(row), changed[rule] - original[rule])
    total = first + len(rules)
    last = total - 1
    sheet.cell(row=total, column=1, value="Total")
    sums = (sum(original[r[0]] for r in rules), sum(changed[r[0]] for r in rules))
    put_formula(sheet, total, 3, "=SUM(C{}:C{})".format(first, last), sums[0])
    put_formula(sheet, total, 4, "=SUM(D{}:D{})".format(first, last), sums[1])
    put_formula(sheet, total, 5, "=D{0}-C{0}".format(total), sums[1] - sums[0])
    style_body(sheet, first, total, 5, centered=(3, 4, 5))
    for index in range(1, 6):
        sheet.cell(row=total, column=index).font = Font(name=FONT, size=10, bold=True)
        sheet.cell(row=total, column=index).fill = PatternFill("solid", fgColor=PALE)
    set_widths(sheet, (38, 16, 12, 14, 10))
    sheet.freeze_panes = sheet.cell(row=first, column=1)
    set_page(sheet)


def build_assessment(sheet, rows, verdicts, last_row):
    """Count the assessments of each rule, from the columns added to the Detections sheet."""
    add_title(sheet, "Assessment of the detections", "This assessment was added in this project and is not part of "
                                                      "SQLCheck. A script compares each detection with the DDL, and "
                                                      "the result for each one is shown in the Detections sheet.")
    for row, (verdict, meaning) in enumerate(MEANINGS, start=4):
        cell = sheet.cell(row=row, column=1, value=verdict)
        cell.font = Font(name=FONT, size=10, bold=True)
        cell.fill = PatternFill("solid", fgColor=VERDICT_COLORS[verdict])
        cell.alignment = Alignment(vertical="top")
        cell.border = BORDER
        text = sheet.cell(row=row, column=2, value=meaning)
        text.font = Font(name=FONT, size=10)
        text.alignment = Alignment(vertical="top", wrap_text=True)
        sheet.merge_cells(start_row=row, start_column=2, end_row=row, end_column=8)
        sheet.row_dimensions[row].height = 28

    header = 4 + len(MEANINGS) + 1
    for index, text in enumerate(("Rule", "Category", "Detections") + VERDICTS + ("How it is assessed",), start=1):
        sheet.cell(row=header, column=index, value=text)
    style_header(sheet, header, 8)
    counts = collections.Counter((row[0], verdict[0]) for row, verdict in zip(rows, verdicts))
    fired = [rule for rule in RULES if any(row[0] == rule[0] for row in rows)]
    span = "Detections!${0}$2:${0}$" + str(last_row)
    first = header + 1
    for row, (rule, category, _) in enumerate(fired, start=first):
        sheet.cell(row=row, column=1, value=rule)
        sheet.cell(row=row, column=2, value=category)
        put_formula(sheet, row, 3, "=COUNTIF({},$A{})".format(span.format("A"), row),
                    sum(counts[(rule, verdict)] for verdict in VERDICTS))
        for column, verdict in enumerate(VERDICTS, start=4):
            put_formula(sheet, row, column, "=COUNTIFS({},$A{},{},{}${})".format(
                span.format("A"), row, span.format("H"), get_column_letter(column), header), counts[(rule, verdict)])
        sheet.cell(row=row, column=8, value=describe(next(r for r in rows if r[0] == rule)))

    total, share = first + len(fired), first + len(fired) + 1
    sheet.cell(row=total, column=1, value="Total")
    sheet.cell(row=share, column=1, value="Share of all detections")
    sums = [sum(counts[(rule[0], verdict)] for rule in fired for verdict in VERDICTS)]
    sums += [sum(counts[(rule[0], verdict)] for rule in fired) for verdict in VERDICTS]
    for column, value in enumerate(sums, start=3):
        letter = get_column_letter(column)
        put_formula(sheet, total, column, "=SUM({0}{1}:{0}{2})".format(letter, first, total - 1), value)
        put_formula(sheet, share, column, "=IF($C{0}=0,0,{1}{0}/$C{0})".format(total, letter), value / max(sums[0], 1))
        sheet.cell(row=share, column=column).number_format = "0.0%"
    style_body(sheet, first, share, 8, centered=(3, 4, 5, 6, 7))
    for row in (total, share):
        for index in range(1, 9):
            sheet.cell(row=row, column=index).font = Font(name=FONT, size=10, bold=True)
            sheet.cell(row=row, column=index).fill = PatternFill("solid", fgColor=PALE)
    set_widths(sheet, (38, 16, 11, 11, 11, 11, 11, 80))
    sheet.freeze_panes = sheet.cell(row=first, column=1)
    set_page(sheet)


def build_method(sheet, info):
    add_title(sheet, "Method and notes", "How these results were produced")
    row = 4
    for section, items in info:
        sheet.cell(row=row, column=1, value=section)
        sheet.cell(row=row, column=2)
        style_header(sheet, row, 2)
        sheet.cell(row=row, column=1).alignment = Alignment(horizontal="left")
        row += 1
        start = row
        for label, text in items:
            sheet.cell(row=row, column=1, value=label)
            sheet.cell(row=row, column=2, value=text)
            row += 1
        style_body(sheet, start, row - 1, 2)
        for index in range(start, row):
            sheet.cell(row=index, column=1).font = Font(name=FONT, size=10, bold=True)
        row += 1
    set_widths(sheet, (30, 100))
    set_page(sheet)


def build_report(path, ddl_name, ddl_text, output, sqlcheck_commit, variant_output=None,
                 input_changes="None. SQLCheck reads the DDL file as it is."):
    rows = parse_output(output)
    tables = list_tables(ddl_text)
    verdicts = assess(rows, ddl_text)
    last_row = max(len(rows) + 1, 2)

    workbook = new_workbook()
    summary = workbook.active
    summary.title = "Summary"
    build_coverage(workbook.create_sheet("Table coverage"), tables, rows, last_row)
    build_detections(workbook.create_sheet("Detections"), rows, verdicts)
    build_by_table(workbook.create_sheet("By table"), rows, last_row)
    if variant_output is not None:
        build_comparison(workbook.create_sheet("Without backticks"), rows, parse_output(variant_output), last_row)
    build_assessment(workbook.create_sheet("Assessment"), rows, verdicts, last_row)
    build_summary(summary, ddl_name, rows, last_row)
    build_method(workbook.create_sheet("Method"), (
        ("Run", (
            ("Input file", ddl_name),
            ("Tool", "SQLCheck, github.com/jarulraj/sqlcheck, commit {}".format(sqlcheck_commit)),
            ("Paper", "Dintyala, Narechania, Arulraj. SQLCheck: Automated Detection and Diagnosis of SQL "
                      "Anti-Patterns. SIGMOD 2020. https://doi.org/10.1145/3318464.3389754"),
            ("Input changes", input_changes),
            ("Options", "All risk levels, plain output. Raw output is in sqlcheck_output.txt."),
        )),
        ("Notes on the rules", (
            ("Text patterns", "Each rule is a regular expression applied to one statement, so rules do not "
                              "see relations between tables and can match by accident. The Assessment sheet compares the "
                              "detections with the DDL."),
            ("Public version", "This is the public tool. The paper also describes data analysis, "
                               "so its results may differ."),
            ("Errors in the tool", "Primary Key Does Not Exist and Foreign Key Does Not Exist can never fire, and "
                                   "Recursive Dependency misses multi-line CREATE TABLE. See the Summary sheet. "
                                   "The tool was not changed."),
            ("Query rules", "Most rules are meant for queries. A DDL has none, so their matches are accidental."),
            ("Quoted names", "Backticks around names stop several rules from matching, such as Generic Primary "
                             "Key, Multi-Valued Attribute, Metadata Tribbles on column names, and Files Are Not "
                             "SQL Data Types. A 0 for these rules in a dump with backticks says nothing. "
                             "Each run therefore also analyzes a copy without backticks."),
            ("Matched text", "SQLCheck prints only the last match in a statement, and all of its lines. "
                             "The Detections sheet shows the same."),
            ("Hints", "NULL Usage and NOT NULL Usage are hints, not problems."),
            ("By table", "The By table sheet shows schema rules only. Table coverage shows all of them."),
            ("Assessment", "The Assessment sheet and the last two columns of Detections are added by this project. "
                           "A script compares the detections with the DDL, so the data and the queries are not "
                           "checked. Confirmed means that the issue reported by the tool is actually present in the "
                           "DDL, which alone does not prove a design flaw."),
        )),
    ))
    save_workbook(workbook, path)
    return len(rows)
