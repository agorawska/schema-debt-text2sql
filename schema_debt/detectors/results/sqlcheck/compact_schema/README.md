# SQLCheck run: compact_schema.sql

This file records the latest run of SQLCheck on this DDL: when it took place, how long each stage took, the results and the versions used.

## Run

- Started: 2026-11-09T17:51:17+01:00
- Finished: 2026-11-09T17:51:19+01:00
- Total time: 2.1 s

## Stages

| Stage | Seconds |
| --- | ---: |
| Run SQLCheck | 0.7 |
| Run SQLCheck without backticks | 0.6 |
| Build the Excel reports | 0.5 |

## Input

- File: data/compact_schema.sql
- Size: 52678 bytes
- SHA-256: fdfc23310e9607a3081f516757632d22f046ca6487e2f730282c0ba6a6a9c8c2

## Results

| SQLCheck summary | Count |
| --- | ---: |
| All Anti-Patterns and Hints | 292 |
| High Risk | 2 |
| Medium Risk | 6 |
| Low Risk | 28 |
| Hints | 256 |

| Rule | Detections |
| --- | ---: |
| NULL Usage | 128 |
| NOT NULL Usage | 128 |
| Spaghetti Query Alert | 28 |
| Entity-Attribute-Value Pattern | 3 |
| Imprecise Data Type | 3 |
| Recursive Dependency | 1 |
| JOIN Without Equality Check | 1 |

## Results without backticks

| SQLCheck summary | Count |
| --- | ---: |
| All Anti-Patterns and Hints | 341 |
| High Risk | 54 |
| Medium Risk | 11 |
| Low Risk | 20 |
| Hints | 256 |

| Rule | Detections |
| --- | ---: |
| NULL Usage | 128 |
| NOT NULL Usage | 128 |
| Generic Primary Key | 31 |
| Spaghetti Query Alert | 20 |
| Multi-Valued Attribute | 16 |
| Recursive Dependency | 6 |
| Metadata Tribbles | 4 |
| Entity-Attribute-Value Pattern | 3 |
| Imprecise Data Type | 3 |
| Files Are Not SQL Data Types | 1 |
| JOIN Without Equality Check | 1 |

## Environment

- Tool: SQLCheck, commit cb672ff4c9a1120e259ec358674ab843876521a1
- Program: sqlcheck-windows-x86_64.exe
- Program SHA-256: e473af3750cb4b35f94e672e189c2d5bed0efb8416c6443260c9a51242e054d4
- Python: 3.13.17
- openpyxl: 3.1.5
- System: Windows 11

## Files

- `sqlcheck_output.txt`: raw SQLCheck output
- `report_compact_schema.xlsx`: Excel report
- `no_backticks/`: the second run, on a copy of the DDL without backticks

