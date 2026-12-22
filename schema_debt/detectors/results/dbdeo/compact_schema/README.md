# DbDeo run: compact_schema.sql

This file records the latest run of DbDeo on this DDL: when it took place, how long each stage took, the results and the versions used.

## Run

- Started: 2026-12-30T23:39:59+01:00
- Finished: 2026-12-30T23:40:36+01:00
- Total time: 36.3 s

## Stages

| Stage | Seconds |
| --- | ---: |
| Flatten the DDL | 0.4 |
| Run DbDeo | 1.1 |
| Build the Excel report | 0.5 |
| Ablation | 33.5 |

## Input

- File: data/compact_schema.sql
- Size: 52678 bytes
- SHA-256: fdfc23310e9607a3081f516757632d22f046ca6487e2f730282c0ba6a6a9c8c2
- Renamed tables (SQL keywords, suffix _tbl added): session

| Passed to DbDeo | Statements |
| --- | ---: |
| CREATE TABLE | 133 |

| Skipped (not supported by DbDeo) | Statements |
| --- | ---: |
| SET FOREIGN_KEY_CHECKS=0 | 1 |

## Results

| Smell | Detections |
| --- | ---: |
| Index Shotgun (variant 2) | 43 |
| Obsolete Column Types | 41 |
| God Table | 21 |
| Duplicate Column Names | 14 |
| Multicolumn Attribute | 4 |
| Metadata as Data | 1 |
| Index Shotgun (variant 1) | 1 |
| Adjacency List | 1 |
| Total | 126 |

## Environment

- Tool: DbDeo, commit 35381514eec29c2149c760b1cbce9323104c37e7
- DbDeo sources SHA-256: 7f84d67782b87a12348bb1d36a936d9f419d874d724cc976bb969d1d08060b8e
- Python: 3.13.17
- sqlparse: 0.6.1
- openpyxl: 3.1.5
- System: Windows 11

## Files

- `report_compact_schema.xlsx`: Excel report
- `flatten_compact_schema.sql`: flattened DDL, i.e. what DbDeo actually read
- `ablation.xlsx`: effect of each input change on the results
- `dbSmellsData/`: raw DbDeo output

