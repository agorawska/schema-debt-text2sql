"""Write a result file: Markdown to read, CSV to compute with.

Every result starts with the question it answers, the trials it covers, the place in the paper it supports and the
script that wrote it. A script analysis/scripts/<theme>/<topic>.py writes analysis/results/<theme>/<topic>.md and,
for its main tables, <topic>.csv or <topic>__<table>.csv.
"""
import csv
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from common.names import REPO, RESULTS

DIAGNOSTIC = "576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models)"


def fixed(x, digits=2):
    """Decimal notation with halves rounded up, as in the paper."""
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-digits), ROUND_HALF_UP))


def percent(k, n, digits=0):
    return f"{fixed(100 * k / n, digits)}%" if n else "-"


def share(k, n, digits=0):
    """`k/n (p%)`"""
    return f"{k}/{n} ({percent(k, n, digits)})" if n else "-"


class Report:
    def __init__(self, script, title, question, paper, data=DIAGNOSTIC, folder=None):
        script = Path(script).resolve()
        self.topic = script.stem
        self.folder = folder or RESULTS / script.parent.name
        self.head = [f"# {title}", "", f"- **Question:** {question}", f"- **Data:** {data}.",
                     f"- **In the paper:** {paper}.", f"- **Script:** `{script.relative_to(REPO).as_posix()}`"]
        self.body, self.files = [], []

    def section(self, title, text=None, level=2):
        self.body += ["", "#" * level + " " + title]
        if text:
            self.text(text)

    def text(self, text):
        self.body += ["", text.strip("\n")]

    def bullets(self, items):
        self.body += [""] + [f"- {x}" for x in items]

    def table(self, head, rows, csv_name=None):
        """Markdown table; with csv_name ("" for the main table of the topic) the same rows are written as CSV."""
        esc = lambda x: str(x).replace("|", "\\|")
        self.body += ["", "| " + " | ".join(map(esc, head)) + " |", "|" + "---|" * len(head)]
        self.body += ["| " + " | ".join(map(esc, r)) + " |" for r in rows]
        if csv_name is not None:
            self.csv(head, rows, csv_name)

    def csv(self, head, rows, name=""):
        path = self.folder / (self.topic + (f"__{name}" if name else "") + ".csv")
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(head)
            w.writerows(rows)
        self.files.append(path.name)

    def save(self):
        head = list(self.head)
        if self.files:
            head.append("- **As CSV:** " + ", ".join(f"[`{f}`]({f})" for f in self.files))
        path = self.folder / f"{self.topic}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(head + self.body) + "\n", encoding="utf-8")
        print(f"written: {path.relative_to(REPO)}")
