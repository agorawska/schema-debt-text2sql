"""The detector results belong to the published DDL and give the number of tables in the paper."""
import csv
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "schema_debt"))

import detections  # noqa: E402

DETECTORS = REPO / "schema_debt" / "detectors"


def test_detectors_ran_on_the_ddl_of_the_study():
    ddl = (REPO / "harness/simplified_ddl.sql").read_bytes().replace(b"\r\n", b"\n")
    for tool in ("dbdeo", "sqlcheck"):
        recorded = json.loads((DETECTORS / "source" / tool / "tests/expected_results.json").read_text(encoding="utf-8"))
        assert recorded["ddl"]["compact_schema.sql"]["sha256"] == hashlib.sha256(ddl).hexdigest()


def test_recorded_outputs_are_unchanged():
    for tool in ("dbdeo", "sqlcheck"):
        recorded = json.loads((DETECTORS / "source" / tool / "tests/expected_results.json").read_text(encoding="utf-8"))
        for name, digest in recorded["outputs"].items():
            assert hashlib.sha256((DETECTORS / "results" / tool / name).read_bytes()).hexdigest() == digest, name


def test_number_of_affected_tables():
    rows = detections.detections()
    assert len(detections.affected_tables(rows)) == 62
    assert len(detections.affected_tables(rows, ["Generic Primary Key"])) == 39
    with open(REPO / "schema_debt/detections.csv", encoding="utf-8", newline="") as fh:
        assert list(csv.reader(fh)) == [detections.HEAD] + rows
