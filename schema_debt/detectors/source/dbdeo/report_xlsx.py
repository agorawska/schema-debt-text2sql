"""Build a readable Excel report from DbDeo output. Used by run_dbdeo.py."""
import collections
import datetime
import re
import zipfile
from xml.sax.saxutils import escape

from openpyxl import Workbook
from openpyxl.formatting.rule import ColorScaleRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

from assessment import CONFIRMED, FALSE_ALARM, MEANINGS, NOT_ASSESSED, UNCLEAR, VERDICTS, assess, describe

NO_VARIANT = "–"
WHOLE_SCHEMA = "(whole schema)"

# Smell, variant and rule description, in the row order of the Summary sheet.
RULES = (
    ("God Table", NO_VARIANT, "The table has more than 10 columns (threshold hard-coded in DbDeo)."),
    ("Obsolete Column Types", NO_VARIANT,
     "Types TEXT, NTEXT, FLOAT, REAL. The rule comes from SQL Server; in MySQL these are ordinary, non-deprecated types."),
    ("Duplicate Column Names", NO_VARIANT, "A column name has a different type in another table."),
    ("Multicolumn Attribute", NO_VARIANT,
     "Columns whose names differ only by a number, e.g. agree1, agree2. "
     "The rule also matches prefixes containing a digit (e.g. p24_), so a match alone is not conclusive."),
    ("Adjacency List", NO_VARIANT, "A foreign key points to the same table."),
    ("Metadata as Data", NO_VARIANT, "The table has 3 columns, at least 2 of them VARCHAR."),
    ("Clone Tables", NO_VARIANT, "Tables whose names differ only by a number."),
    ("Values in Column Definition", NO_VARIANT, "CHECK or ENUM in a column definition."),
    ("Index Shotgun", 1,
     "The file contains no CREATE INDEX. If indexes were removed from the DDL, this says nothing about the real database."),
    ("Index Shotgun", 2,
     "A column referenced by a foreign key has no CREATE INDEX. DbDeo checks the referenced column, not the key "
     "column, and MySQL (InnoDB) requires an index there anyway, so these are probably false positives."),
    ("Index Shotgun", 3, "An index not used in any SELECT. Requires queries, so it is not meaningful on DDL alone."),
    ("Compound Attribute", 1, "Checks WHERE conditions. Always 0 on DDL alone."),
    ("Compound Attribute", 2, "Checks INSERT statements. Always 0 on DDL alone."),
    ("Compound Attribute", 3, "Checks UPDATE statements. Always 0 on DDL alone."),
)
ENTRY = re.compile(r"Detected: (" + "|".join(sorted({r[0] for r in RULES})) + r")(?: Variant: (\d))?")

FONT = "Arial"
NAVY = "1F3864"
PALE = "DCE6F1"
GRID = Side(style="thin", color="BFBFBF")
BORDER = Border(left=GRID, right=GRID, top=GRID, bottom=GRID)
VERDICT_COLORS = {CONFIRMED: "C6E0B4", FALSE_ALARM: "F8CBAD", UNCLEAR: "FFE699", NOT_ASSESSED: "E7E6E6"}
ADDED = "2E75B6"  # headers of the columns added by this project


# Fixed time stored in the files, so that the same input gives identical bytes.
FIXED_TIME = datetime.datetime(2000, 1, 1)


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
    """Save a workbook with formula values, readable without recalculation.

    openpyxl writes formulas without their values, so previews and Excel's Protected
    View would show them as empty. The values are added to the saved file, which is
    also rewritten in a fixed form. The same input then gives the same bytes on every
    system.
    Excel still recalculates every formula when the file is opened for editing.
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

    # No compression, as the output of zlib can differ between systems. The system
    # marker is fixed too, because Python sets it to the current system by default.
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=FIXED_TIME.timetuple()[:6])
            info.create_system = 0
            info.external_attr = 0
            archive.writestr(info, files[name])


def split_definitions(body):
    """Split the body of CREATE TABLE at top-level commas, ignoring those inside strings."""
    parts, depth, current, in_string = [], 0, "", False
    for char in body:
        in_string = in_string != (char == "'")
        depth += char == "(" and not in_string
        depth -= char == ")" and not in_string
        if char == "," and depth == 0 and not in_string:
            parts.append(current.strip())
            current = ""
        else:
            current += char
    parts.append(current.strip())
    return parts


def load_tables(sql_path):
    """Return {table: (columns {name: type}, foreign keys [(column, target table)])}."""
    tables = {}
    for line in sql_path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"create\s+(?:\w+\s+)*?table\s+(?:if\s+not\s+exists\s+)?(\S+)\s*\((.*)\)[^)]*;$", line, re.I)
        if not match:
            continue
        columns, keys = {}, []
        for definition in split_definitions(match.group(2)):
            foreign = re.match(r"foreign\s+key\s*\(([^)]*)\)\s*references\s+(\S+)", definition, re.I)
            if foreign:
                keys.append((foreign.group(1).strip(), foreign.group(2)))
            elif not re.match(r"(primary\s+key|unique|key|index|check)\b", definition, re.I):
                column = re.match(r"(\S+)\s+(\w+(?:\s*\([^)]*\))?)", definition)
                if column:
                    # The flattened DDL has CLOB in place of JSON (see normalize_mysql).
                    kind = column.group(2).lower()
                    columns[column.group(1)] = "json" if kind == "clob" else kind
        tables[match.group(1)] = (columns, keys)
    return tables


def parse_entry(chunk, tables):
    """Turn one entry of ddl.txt into a row (smell, variant, table, column, details, other table)."""
    name, variant = ENTRY.match(chunk).groups()
    variant = int(variant) if variant else NO_VARIANT
    table_match = re.search(r"create\s+(?:\w+\s+)*?table\s+(?:if\s+not\s+exists\s+)?(\S+)", chunk, re.I)
    table = table_match.group(1) if table_match else WHOLE_SCHEMA
    columns, keys = tables.get(table, ({}, []))
    column_match = re.search(r"in following column (\S+)", chunk)
    column = column_match.group(1) if column_match else ""
    details = ""
    other = ""

    if name == "God Table":
        details = "columns: {}".format(len(columns))
    elif name == "Obsolete Column Types":
        details = "type: {}".format(columns.get(column, "?"))
    elif name == "Duplicate Column Names":
        # DbDeo reports a conflicting pair once, so the second table is kept separately.
        other = re.search(r"of table (\S+)", chunk).group(1)
        details = "here: {}; in table {}: {}".format(
            columns.get(column, "?"), other, tables.get(other, ({}, []))[0].get(column, "?"))
    elif name == "Multicolumn Attribute":
        details = "columns with a digit: " + ", ".join(c for c in columns if re.search(r"\d", c))
    elif name == "Adjacency List":
        column = ", ".join(c for c, target in keys if target == table)
        details = "foreign key to the same table"
    elif name == "Metadata as Data":
        details = ", ".join("{} {}".format(c, t) for c, t in columns.items())
    elif name == "Index Shotgun" and variant in (2, 3):
        key = re.search(r"[\[(]'([^']+)', '([^']+)'[\])]", chunk)
        if key:
            table, column = key.groups()
        details = "no CREATE INDEX" if variant == 2 else "index not used in SELECT"
    elif name == "Index Shotgun":
        details = "the file contains no CREATE INDEX"
    return name, variant, table, column, details, other


def read_entries(result_file, tables, renamed):
    """Read all detections from ddl.txt, with the original table names restored."""
    text = result_file.read_text(encoding="utf-8", errors="ignore") if result_file.exists() else ""
    # A DbDeo entry can span several lines, so split at each "Detected:" instead of by line.
    rows = [parse_entry(chunk, tables) for chunk in re.split(r"(?m)^(?=Detected: )", text) if ENTRY.match(chunk)]
    originals = {name + "_tbl": name for name in renamed}

    def restore(value):
        for working, original in originals.items():
            value = re.sub(r"\b{}\b".format(re.escape(working)), original, value)
        return value

    rows = [(n, v, restore(t), c, restore(d), restore(o)) for n, v, t, c, d, o in rows]
    return sorted(rows, key=lambda r: (r[0], str(r[1]), r[2], r[3]))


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


def set_page(sheet, repeat_rows=None):
    sheet.sheet_view.showGridLines = False
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0
    sheet.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    if repeat_rows:
        sheet.print_title_rows = repeat_rows


def add_title(sheet, title, subtitle):
    sheet["A1"] = title
    sheet["A1"].font = Font(name=FONT, size=14, bold=True, color=NAVY)
    sheet["A2"] = subtitle
    sheet["A2"].font = Font(name=FONT, size=10, color="595959")


def build_summary(sheet, ddl_name, rows, last_entry_row):
    counts = collections.Counter((row[0], row[1]) for row in rows)
    add_title(sheet, "Database schema technical debt – DbDeo results", "File: {}".format(ddl_name))
    header_row = 4
    for index, text in enumerate(("Smell", "Variant", "Detections", "Meaning and how to read it"), start=1):
        sheet.cell(row=header_row, column=index, value=text)
    style_header(sheet, header_row, 4)

    first = header_row + 1
    for offset, (name, variant, note) in enumerate(RULES):
        row = first + offset
        sheet.cell(row=row, column=1, value=name)
        sheet.cell(row=row, column=2, value=variant)
        put_formula(sheet, row, 3, "=COUNTIFS(Detections!$A$2:$A${0},A{1},Detections!$B$2:$B${0},B{1})".format(
            last_entry_row, row), counts[(name, variant)])
        sheet.cell(row=row, column=4, value=note)
    last = first + len(RULES) - 1
    total = last + 1
    sheet.cell(row=total, column=1, value="Total")
    put_formula(sheet, total, 3, "=SUM(C{}:C{})".format(first, last),
                sum(counts[(name, variant)] for name, variant, _ in RULES))
    style_body(sheet, first, total, 4, centered=(2, 3))
    for index in range(1, 5):
        cell = sheet.cell(row=total, column=index)
        cell.font = Font(name=FONT, size=10, bold=True)
        cell.fill = PatternFill("solid", fgColor=PALE)
    set_widths(sheet, (30, 10, 12, 90))
    sheet.freeze_panes = sheet.cell(row=first, column=1)
    set_page(sheet)


def build_entries(sheet, rows, verdicts):
    headers = ("Smell", "Variant", "Table", "Column", "Details", "Other table", "Assessment", "Why")
    sheet.append(headers)
    for row, verdict in zip(rows, verdicts):
        sheet.append(tuple(row) + tuple(verdict))
    style_header(sheet, 1, len(headers))
    style_body(sheet, 2, len(rows) + 1, len(headers), centered=(2, 7))
    for column in (7, 8):
        sheet.cell(row=1, column=column).fill = PatternFill("solid", fgColor=ADDED)
    for row, verdict in enumerate(verdicts, start=2):
        sheet.cell(row=row, column=7).fill = PatternFill("solid", fgColor=VERDICT_COLORS[verdict[0]])
    set_widths(sheet, (28, 13, 36, 34, 70, 36, 13, 60))
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = "A1:H{}".format(max(len(rows) + 1, 2))
    set_page(sheet, "1:1")


def build_assessment(sheet, rows, verdicts, last_entry_row):
    """Count the assessments of each smell, from the columns added to the Detections sheet."""
    add_title(sheet, "Assessment of the detections", "This assessment was added in this project and is not part of "
                                                      "DbDeo. A script compares the detections with the DDL, and the "
                                                      "result for each one is shown in the Detections sheet.")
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
    for index, text in enumerate(("Smell", "Variant", "Detections") + VERDICTS + ("How it is assessed",), start=1):
        sheet.cell(row=header, column=index, value=text)
    style_header(sheet, header, 8)
    counts = collections.Counter((row[0], row[1], verdict[0]) for row, verdict in zip(rows, verdicts))
    fired = [rule[:2] for rule in RULES if any(row[:2] == rule[:2] for row in rows)]
    span = "Detections!${0}$2:${0}$" + str(last_entry_row)
    first = header + 1
    for row, (name, variant) in enumerate(fired, start=first):
        sheet.cell(row=row, column=1, value=name)
        sheet.cell(row=row, column=2, value=variant)
        put_formula(sheet, row, 3, "=COUNTIFS({0},$A{2},{1},$B{2})".format(span.format("A"), span.format("B"), row),
                    sum(counts[(name, variant, verdict)] for verdict in VERDICTS))
        for column, verdict in enumerate(VERDICTS, start=4):
            put_formula(sheet, row, column, "=COUNTIFS({0},$A{3},{1},$B{3},{2},{4}${5})".format(
                span.format("A"), span.format("B"), span.format("G"), row, get_column_letter(column), header),
                counts[(name, variant, verdict)])
        sheet.cell(row=row, column=8, value=describe(name, variant))

    total, share = first + len(fired), first + len(fired) + 1
    sheet.cell(row=total, column=1, value="Total")
    sheet.cell(row=share, column=1, value="Share of all detections")
    sums = [sum(counts[(name, variant, verdict)] for name, variant in fired for verdict in VERDICTS)]
    sums += [sum(counts[(name, variant, verdict)] for name, variant in fired) for verdict in VERDICTS]
    for column, value in enumerate(sums, start=3):
        letter = get_column_letter(column)
        put_formula(sheet, total, column, "=SUM({0}{1}:{0}{2})".format(letter, first, total - 1), value)
        put_formula(sheet, share, column, "=IF($C{0}=0,0,{1}{0}/$C{0})".format(total, letter), value / max(sums[0], 1))
        sheet.cell(row=share, column=column).number_format = "0.0%"
    style_body(sheet, first, share, 8, centered=(2, 3, 4, 5, 6, 7))
    for row in (total, share):
        for index in range(1, 9):
            sheet.cell(row=row, column=index).font = Font(name=FONT, size=10, bold=True)
            sheet.cell(row=row, column=index).fill = PatternFill("solid", fgColor=PALE)
    set_widths(sheet, (30, 10, 11, 11, 11, 11, 11, 80))
    sheet.freeze_panes = sheet.cell(row=first, column=1)
    set_page(sheet)


def build_by_table(sheet, rows, last_entry_row):
    counts = {}
    for name, _, table, _, _, _ in rows:
        if table != WHOLE_SCHEMA:
            counts.setdefault(table, {}).setdefault(name, 0)
            counts[table][name] += 1
    names = [n for n in dict.fromkeys(rule[0] for rule in RULES) if any(n in c for c in counts.values())]
    ordered = sorted(counts, key=lambda t: (-sum(counts[t].values()), t))

    sheet.append(["Table"] + names + ["Total"])
    total_column = len(names) + 2
    style_header(sheet, 1, total_column)
    sheet.row_dimensions[1].height = 42
    for row_index, table in enumerate(ordered, start=2):
        sheet.cell(row=row_index, column=1, value=table)
        for column_index, name in enumerate(names, start=2):
            letter = get_column_letter(column_index)
            put_formula(sheet, row_index, column_index,
                        "=COUNTIFS(Detections!$C$2:$C${0},$A{1},Detections!$A$2:$A${0},{2}$1)".format(
                            last_entry_row, row_index, letter), counts[table].get(name, 0))
        put_formula(sheet, row_index, total_column, "=SUM(B{0}:{1}{0})".format(
            row_index, get_column_letter(total_column - 1)), sum(counts[table].values()))
    last_row = len(ordered) + 1
    style_body(sheet, 2, last_row, total_column, centered=tuple(range(2, total_column + 1)))
    for row in sheet.iter_rows(min_row=2, max_row=last_row, min_col=2, max_col=total_column):
        for cell in row:
            cell.number_format = "0;-0;;@"  # show zeros as blanks so the counts stand out
        row[-1].font = Font(name=FONT, size=10, bold=True)
    if ordered:
        total_letter = get_column_letter(total_column)
        sheet.conditional_formatting.add(
            "{0}2:{0}{1}".format(total_letter, last_row),
            ColorScaleRule(start_type="min", start_color="FFFFFF", end_type="max", end_color="F4B183"))
    set_widths(sheet, [36] + [13] * len(names) + [9])
    sheet.freeze_panes = "B2"
    sheet.auto_filter.ref = "A1:{}{}".format(get_column_letter(total_column), max(last_row, 2))
    set_page(sheet, "1:1")


def table_links(tables, ddl_text, renamed):
    """Return {table: (foreign keys out, references from other tables)}.

    Foreign keys added with ALTER TABLE are read from the source DDL, because they
    are not in the flattened file. A table pointing to itself is not a link.
    """
    originals = {name + "_tbl": name for name in renamed}
    plain = lambda name: originals.get(name, name)
    edges = [(plain(table), plain(target)) for table, (_, keys) in tables.items() for _, target in keys]
    pattern = r"alter\s+table\s+(\S+)[^;]*?foreign\s+key\s*\([^)]*\)\s*references\s+(\S+)"
    for table, target in re.findall(pattern, ddl_text, re.I):
        edges.append((table.split(".")[-1].strip("`\""), target.split(".")[-1].strip("`\"")))
    links = {plain(table): [0, 0] for table in tables}
    for table, target in edges:
        if table in links:
            links[table][0] += 1
        if target in links and target != table:
            links[target][1] += 1
    return links, {table for table, target in edges if table != target} | {
        target for table, target in edges if table != target}


def build_coverage(sheet, tables, rows, ddl_text, renamed, last_entry_row):
    add_title(sheet, "Table coverage", "How many tables are affected, counting both tables of each Duplicate Column "
                                        "Names pair. Index Shotgun is separate, as it is not reliable on DDL alone.")
    originals = {name + "_tbl": name for name in renamed}
    columns = {originals.get(name, name): len(value[0]) for name, value in tables.items()}
    links, linked = table_links(tables, ddl_text, renamed)

    def rank(table):
        hits = [r[0] for r in rows if table in (r[2], r[5])]
        firm = sum(h not in ("Index Shotgun", "Obsolete Column Types") for h in hits)
        return -firm, -sum(h != "Index Shotgun" for h in hits), -len(hits), table

    def status(table):
        """Return the values of the columns All detections to Status for one table."""
        smells = [r[0] for r in rows if r[2] == table]
        other = sum(r[5] == table for r in rows)
        without_index = len(smells) + other - smells.count("Index Shotgun")
        firm = without_index - smells.count("Obsolete Column Types")
        label = ("Other smells" if firm > 0 else "Obsolete types only" if without_index > 0
                 else "Index Shotgun only" if smells else "No detections")
        return len(smells), other, without_index, firm, label

    ordered = sorted(columns, key=rank)
    values = {table: status(table) for table in ordered}
    summary_first = 5
    list_header = summary_first + 10
    first, last = list_header + 1, list_header + len(ordered)
    ranges = {letter: "${0}${1}:${0}${2}".format(letter, first, last) for letter in "AEFGHI"}

    for index, text in enumerate(("Measure", "Tables", "Share of all tables"), start=1):
        sheet.cell(row=summary_first - 1, column=index, value=text)
    style_header(sheet, summary_first - 1, 3)
    untouched = sum(v[0] == 0 and v[1] == 0 for v in values.values())
    measures = (
        ("All tables", "=COUNTA({A})", len(ordered)),
        ("With any DbDeo detection", "=B{all}-COUNTIFS({F},0,{G},0)", len(ordered) - untouched),
        ("With any detection other than Index Shotgun", '=COUNTIF({H},">0")', sum(v[2] > 0 for v in values.values())),
        ("With any detection other than Index Shotgun and Obsolete Column Types", '=COUNTIF({I},">0")',
         sum(v[3] > 0 for v in values.values())),
        ("Without any DbDeo detection", "=COUNTIFS({F},0,{G},0)", untouched),
        ("Without any detection other than Index Shotgun", "=COUNTIF({H},0)", sum(v[2] == 0 for v in values.values())),
        ("Not linked to another table by a foreign key", '=COUNTIF({E},"No")', sum(t not in linked for t in ordered)),
        ("Not linked and without detections other than Index Shotgun", '=COUNTIFS({E},"No",{H},0)',
         sum(t not in linked and values[t][2] == 0 for t in ordered)),
    )
    for offset, (label, formula, value) in enumerate(measures):
        row = summary_first + offset
        sheet.cell(row=row, column=1, value=label)
        put_formula(sheet, row, 2, formula.format(all=summary_first, **ranges), value)
        put_formula(sheet, row, 3, "=B{}/$B${}".format(row, summary_first), value / max(len(ordered), 1))
    style_body(sheet, summary_first, summary_first + len(measures) - 1, 3, centered=(2, 3))
    for row in range(summary_first, summary_first + len(measures)):
        sheet.cell(row=row, column=3).number_format = "0.0%"

    headers = ("Table", "Columns", "Foreign keys out", "Referenced by other tables", "Linked to another table",
               "All detections", "Other table of a duplicate", "Without Index Shotgun",
               "Without Index Shotgun and Obsolete Column Types", "Status")
    for index, text in enumerate(headers, start=1):
        sheet.cell(row=list_header, column=index, value=text)
    style_header(sheet, list_header, len(headers))
    sheet.row_dimensions[list_header].height = 56

    table_range = "Detections!$C$2:$C${}".format(last_entry_row)
    smell_range = "Detections!$A$2:$A${}".format(last_entry_row)
    other_range = "Detections!$F$2:$F${}".format(last_entry_row)
    for row, table in enumerate(ordered, start=first):
        out_keys, in_keys = links.get(table, (0, 0))
        sheet.cell(row=row, column=1, value=table)
        sheet.cell(row=row, column=2, value=columns[table])
        sheet.cell(row=row, column=3, value=out_keys)
        sheet.cell(row=row, column=4, value=in_keys)
        sheet.cell(row=row, column=5, value="Yes" if table in linked else "No")
        detected, other, without_index, firm, label = values[table]
        put_formula(sheet, row, 6, "=COUNTIF({},$A{})".format(table_range, row), detected)
        put_formula(sheet, row, 7, "=COUNTIF({},$A{})".format(other_range, row), other)
        put_formula(sheet, row, 8, '=F{0}+G{0}-COUNTIFS({1},$A{0},{2},"Index Shotgun")'.format(
            row, table_range, smell_range), without_index)
        put_formula(sheet, row, 9, '=H{0}-COUNTIFS({1},$A{0},{2},"Obsolete Column Types")'.format(
            row, table_range, smell_range), firm)
        put_formula(sheet, row, 10, '=IF(I{0}>0,"Other smells",IF(H{0}>0,"Obsolete types only",'
                                    'IF(F{0}>0,"Index Shotgun only","No detections")))'.format(row), label)
    style_body(sheet, first, last, len(headers), centered=tuple(range(2, 11)))
    set_widths(sheet, (62, 10, 12, 13, 12, 12, 12, 12, 16, 20))
    sheet.auto_filter.ref = "A{}:J{}".format(list_header, last)
    sheet.freeze_panes = sheet.cell(row=first, column=2)
    set_page(sheet)


def build_method(sheet, info, title="Method and notes", subtitle="How these results were produced"):
    add_title(sheet, title, subtitle)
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
    set_widths(sheet, (34, 100))
    set_page(sheet)


# Readable names for the ablation results, in display order.
ABLATION_FIXES = (
    ("constraint_names", "Constraint names removed", "Lets DbDeo recognize keys written as CONSTRAINT x FOREIGN KEY."),
    ("table_primary_keys", "Table-level PRIMARY KEY removed", "Stops DbDeo from counting it as a column."),
    ("referential_actions", "ON UPDATE / ON DELETE removed", "Keeps these words out of the key's column list."),
    ("json_type", "JSON replaced with CLOB", "Stops DbDeo from dropping JSON columns, as it does not know this type."),
    ("charsets", "CHARSET and COLLATE removed", "Stops TEXT columns from being detected as CHAR."),
    ("unique_constraints", "UNIQUE constraints removed", "Stops DbDeo from counting some of them as columns."),
    ("keyword_tables", "Keyword table names changed", "Stops DbDeo from losing tables named with SQL keywords, e.g. session."),
)
ABLATION_COLUMNS = (
    ("tables_named", "Tables named correctly"), ("tables_exact", "Tables read exactly"),
    ("fks_read", "Foreign keys read"), ("fks_clean", "Foreign keys clean"),
    ("GodTable", "God Table"), ("ObsoleteColumnTypes", "Obsolete Column Types"),
    ("DuplicateColumnNames", "Duplicate Column Names"), ("MulticolumnAttribute", "Multicolumn Attribute"),
    ("AdjacencyList", "Adjacency List"), ("MetadataAsData", "Metadata as Data"), ("CloneTables", "Clone Tables"),
    ("ValuesInColDef", "Values in Column Definition"), ("IndexShotgun1", "Index Shotgun 1"),
    ("IndexShotgun2", "Index Shotgun 2"), ("IndexShotgun3", "Index Shotgun 3"),
)


def build_ablation_sheet(sheet, title, subtitle, entries, columns, compare):
    """Write one comparison table. With compare, values differing from the first row are highlighted."""
    add_title(sheet, title, subtitle)
    header_row = 4
    first_value = 3
    headers = ["Variant", "Status"] + [label for _, label in columns] + (["Values changed"] if compare else [])
    for index, text in enumerate(headers, start=1):
        sheet.cell(row=header_row, column=index, value=text)
    style_header(sheet, header_row, len(headers))
    sheet.row_dimensions[header_row].height = 56

    last_value = first_value + len(columns) - 1
    start, end = get_column_letter(first_value), get_column_letter(last_value)
    base = header_row + 1
    for offset, (label, entry) in enumerate(entries):
        row = base + offset
        sheet.cell(row=row, column=1, value=label)
        sheet.cell(row=row, column=2, value="OK" if entry["status"] == "ok" else "DbDeo failed")
        for index, (key, _) in enumerate(columns, start=first_value):
            value = entry.get(key)
            sheet.cell(row=row, column=index, value=NO_VARIANT if value in ("", None) else value)
        if compare and offset:
            changed = sum(entry.get(key) != entries[0][1].get(key) for key, _ in columns)
            put_formula(sheet, row, last_value + 1, "=SUMPRODUCT(--({0}{1}:{2}{1}<>{0}${3}:{2}${3}))".format(
                start, row, end, base), changed)
    last_row = base + len(entries) - 1
    style_body(sheet, base, last_row, len(headers), centered=tuple(range(2, len(headers) + 1)))
    if compare:
        for index in range(1, len(headers) + 1):
            sheet.cell(row=base, column=index).fill = PatternFill("solid", fgColor=PALE)
            sheet.cell(row=base, column=index).font = Font(name=FONT, size=10, bold=True)
        sheet.conditional_formatting.add(
            "{0}{1}:{2}{3}".format(start, base + 1, end, last_row),
            FormulaRule(formula=["{0}{1}<>{0}${2}".format(start, base + 1, base)],
                        fill=PatternFill("solid", bgColor="F8CBAD")))
    set_widths(sheet, [44, 12] + [13] * len(columns) + ([10] if compare else []))
    sheet.freeze_panes = sheet.cell(row=base, column=2)
    set_page(sheet)


def build_ablation_report(path, ddl_name, rows, table_count, key_count):
    """Build ablation.xlsx from the rows measured by ablation_dbdeo.py."""
    by_name = {row["variant"]: row for row in rows}
    # A smell that is 0 in every variant says nothing here, so it is left out.
    columns = [(key, label) for key, label in ABLATION_COLUMNS
               if any(row.get(key) not in ("", None, 0) for row in rows)]
    hidden = [label for key, label in ABLATION_COLUMNS if (key, label) not in columns]
    reference = "File: {}. Reference: {} tables, {} foreign keys.".format(ddl_name, table_count, key_count)

    workbook = new_workbook()
    overview = workbook.active
    overview.title = "Overview"
    build_ablation_sheet(overview, "What each stage of input preparation gives", reference, (
        ("Original file", by_name["raw"]),
        ("Flattened, no MySQL fixes", by_name["flatten_only"]),
        ("Flattened, all fixes (final input)", by_name["all_fixes"]),
    ), columns, compare=False)
    build_ablation_sheet(
        workbook.create_sheet("Without one fix"), "Is each fix needed?",
        "All fixes except one, compared with the final input. Highlighted values differ from the first row.",
        [("All fixes (final input)", by_name["all_fixes"])]
        + [("Without: " + label, by_name["without:" + key]) for key, label, _ in ABLATION_FIXES], columns, compare=True)
    build_ablation_sheet(
        workbook.create_sheet("Only one fix"), "What does each fix do alone?",
        "Flattening plus one fix, compared with flattening alone. Highlighted values differ from the first row.",
        [("Flattened, no MySQL fixes", by_name["flatten_only"])]
        + [("Only: " + label, by_name["only:" + key]) for key, label, _ in ABLATION_FIXES], columns, compare=True)
    build_method(workbook.create_sheet("Legend"), (
        ("Measures of how well DbDeo read the schema", (
            ("Tables named correctly", "Tables whose name DbDeo read correctly."),
            ("Tables read exactly", "Tables whose set of columns DbDeo read exactly."),
            ("Foreign keys read", "Foreign keys recognized as constraints. Keys added with ALTER TABLE are not included."),
            ("Foreign keys clean", "Recognized foreign keys with no stray words in their column list."),
            ("Reference", "The definitions in the fully prepared file, read by the parser of this report, not a live database."),
        )),
        ("Fixes", tuple((label, text) for _, label, text in ABLATION_FIXES)),
        ("Notes", (
            ("Smell columns", "Number of DbDeo detections of each smell."),
            ("Not shown", "Always 0, so left out: {}.".format(", ".join(hidden)) if hidden else "All measures are shown."),
            ("DbDeo failed", "DbDeo stopped with an error on this input, so there are no values."),
            ("Values changed", "How many values in the row differ from the first row. 0 means no effect on this DDL."),
        )),
    ), title="Legend", subtitle="How to read this file")
    save_workbook(workbook, path)


def build_report(path, ddl_name, ddl_text, sql_path, result_file, renamed, kept_counts, skipped_counts,
                 sqlparse_version, dbdeo_commit):
    tables = load_tables(sql_path)
    rows = read_entries(result_file, tables, renamed)
    verdicts = assess(rows, tables, renamed)
    last_entry_row = max(len(rows) + 1, 2)

    workbook = new_workbook()
    summary = workbook.active
    summary.title = "Summary"
    build_coverage(workbook.create_sheet("Table coverage"), tables, rows, ddl_text, renamed, last_entry_row)
    build_entries(workbook.create_sheet("Detections"), rows, verdicts)
    build_by_table(workbook.create_sheet("By table"), rows, last_entry_row)
    build_assessment(workbook.create_sheet("Assessment"), rows, verdicts, last_entry_row)
    build_summary(summary, ddl_name, rows, last_entry_row)

    skipped = ", ".join("{}: {}".format(k, v) for k, v in skipped_counts.most_common()) or "none"
    kept = ", ".join("{}: {}".format(k, v) for k, v in kept_counts.most_common())
    rename_note = ("Tables named with SQL keywords get the suffix _tbl in the flattened DDL ({}). "
                   "This report shows their original names.".format(", ".join(renamed))) if renamed else "No such tables."
    build_method(workbook.create_sheet("Method"), (
        ("Run", (
            ("Input file", ddl_name),
            ("Tool", "DbDeo, github.com/tushartushar/DbDeo, commit {}".format(dbdeo_commit)),
            ("sqlparse library", sqlparse_version),
            ("Passed to DbDeo", kept),
            ("Skipped statements", skipped + ". DbDeo does not read ALTER TABLE, so keys added that way are not included."),
        )),
        ("Changes in the flattened DDL (the source file stays unchanged)", (
            ("File layout", "One statement per line, without comments, identifier quoting or schema prefixes."),
            ("Constraints", "CONSTRAINT names on keys removed, along with UNIQUE constraints and table-level PRIMARY KEY definitions, which DbDeo could read as columns."),
            ("Foreign keys", "ON UPDATE and ON DELETE actions removed."),
            ("Column attributes", "CHARSET, CHARACTER SET and COLLATE removed, as they changed the detected column type."),
            ("JSON type", "Replaced with CLOB in the flattened DDL, because DbDeo drops columns of unknown types. This report shows JSON."),
            ("Table names", rename_note),
        )),
        ("Notes on the rules", (
            ("Rules for queries", "Compound Attribute and Index Shotgun (variant 3) need queries, so they give no meaningful result on a DDL."),
            ("Name-based matching", "DbDeo's rules rely on names and simple patterns, so a match alone is not conclusive. The Assessment sheet compares the detections with the DDL."),
            ("Duplicate Column Names", "DbDeo reports each conflicting column once, as one pair of tables. Table coverage "
                                       "counts both tables of that pair; the number of detections stays as reported."),
            ("Assessment", "The Assessment sheet and the last two columns of Detections are added by this project. "
                           "A script compares the detections with the DDL, so the data and the queries are not "
                           "checked. Confirmed means that the issue reported by the tool is actually present in the "
                           "DDL, which alone does not prove a design flaw."),
        )),
    ))
    save_workbook(workbook, path)
    return len(rows)
