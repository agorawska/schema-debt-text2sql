"""Provide the DDL of the study to both tools.

The analyzed schema is the DDL that the models received, harness/simplified_ddl.sql in the main folder of the repository.
It is copied to data/ as compact_schema.sql, the name under which the results were recorded. The copy is not in Git.
"""
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
ORIGINAL = Path(__file__).resolve().parents[3] / "harness" / "simplified_ddl.sql"
COPY = DATA / "compact_schema.sql"


def prepare_data():
    """Copy the DDL to data/ if the copy is missing or not current, and return the data folder."""
    if not ORIGINAL.is_file():
        sys.exit("{} is missing. It is the DDL that this analysis reads.".format(ORIGINAL))
    # Git may check the original out with Windows line endings, which would change the hashes.
    ddl = ORIGINAL.read_bytes().replace(b"\r\n", b"\n")
    if not COPY.is_file() or COPY.read_bytes() != ddl:
        DATA.mkdir(exist_ok=True)
        COPY.write_bytes(ddl)
    return DATA
