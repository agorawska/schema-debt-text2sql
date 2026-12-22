"""Task identifiers used in the article: C1-C4 (control queries, added after the main runs), E1-E4 (domain interpretation, easy), M1-M4 (data joining, medium),
H1-H4 (misleading columns, hard). Each task has a _low and a _high context variant (e.g. E1_low).

The study was run with T01-T12; OLD_TO_NEW maps those identifiers (used before the renaming, e.g. in old
archives) to the current ones. logs_rename_tasks.py applies the mapping to log directories.
"""
import re

OLD_TO_NEW = {
    "T01": "E1", "T02": "E2", "T03": "E3", "T04": "E4",
    "T09": "M1", "T10": "M2", "T11": "M3", "T12": "M4",
    "T05": "H1", "T06": "H2", "T07": "H3", "T08": "H4",
}
ORDER = ["C1", "C2", "C3", "C4", "E1", "E2", "E3", "E4", "M1", "M2", "M3", "M4", "H1", "H2", "H3", "H4"]
GROUPS = {"C": "Control queries", "E": "Domain interpretation (easy)", "M": "Data joining (medium)", "H": "Misleading columns (hard)"}
VARIANTS = ["low", "high"]
TASK_ID = re.compile(r"^(?P<base>[CEMH][1-4])_(?P<variant>low|high)$")


def base_id(task):
    """'M2_high' -> 'M2'."""
    return task.split("_", 1)[0]


def task_sort_key(task):
    """Article order C1..C4, E1..E4, M1..M4, H1..H4, low before high; unknown names at the end."""
    base, _, variant = task.partition("_")
    rank = ORDER.index(base) if base in ORDER else len(ORDER)
    return (rank, VARIANTS.index(variant) if variant in VARIANTS else len(VARIANTS), task)


def normalize_task_filter(value):
    """'m2', 'M2' -> 'M2'; 'm2_HIGH' -> 'M2_high'. Old identifiers are accepted: 'T10', 't10', '10' -> 'M2'."""
    base, _, variant = value.strip().partition("_")
    base = base.upper()
    digits = base.lstrip("T")
    if digits.isdigit():
        base = OLD_TO_NEW.get(f"T{int(digits):02d}", base)
    return f"{base}_{variant.lower()}" if variant else base
