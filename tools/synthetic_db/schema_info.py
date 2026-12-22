"""Parse full_schema.sql: columns, types, nullability, defaults, generated columns, PKs, FKs, unique keys."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def parse(path=ROOT / "tools" / "ddl" / "full_schema.sql"):
    s = path.read_text(encoding="utf-8")
    tables = {}
    for m in re.finditer(r"CREATE TABLE `(\w+)` \((.*?)\n\) ENGINE", s, re.S):
        name, body = m.group(1), m.group(2)
        cols, pk, fks, uniq = [], [], [], []
        for line in body.split("\n"):
            line = line.strip().rstrip(",")
            cm = re.match(r"`(\w+)` (\w+)(\(([^)]*)\))?(.*)", line)
            if cm:
                rest = cm.group(5)
                cols.append(dict(
                    name=cm.group(1), type=cm.group(2).lower(), args=cm.group(4),
                    unsigned="unsigned" in rest, notnull="NOT NULL" in rest,
                    generated="GENERATED ALWAYS" in rest, auto="AUTO_INCREMENT" in rest,
                    default=(re.search(r"DEFAULT ('([^']*)'|NULL|CURRENT_TIMESTAMP)", rest) or [None])[0],
                    enum=re.findall(r"'([^']*)'", cm.group(4) or "") if cm.group(2).lower() in ("enum", "set") else None))
            elif line.startswith("PRIMARY KEY"):
                pk = re.findall(r"`(\w+)`", line)
            elif line.startswith("UNIQUE KEY"):
                uniq.append(re.findall(r"`(\w+)`", line)[1:])
            elif "FOREIGN KEY" in line:
                fm = re.search(r"FOREIGN KEY \(([^)]*)\) REFERENCES `(\w+)` \(([^)]*)\)", line)
                fks.append((re.findall(r"`(\w+)`", fm.group(1)), fm.group(2), re.findall(r"`(\w+)`", fm.group(3))))
        tables[name] = dict(cols=cols, pk=pk, fks=fks, uniq=uniq)
    return tables
