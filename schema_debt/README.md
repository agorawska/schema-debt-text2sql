# Schema debt

Schema debt in the 133 tables, as inventoried in the paper (table "Inventory of schema debt"). Which task meets which debt is
shown on the [task pages](../docs/tasks/README.md) and in
[task_difficulty](../analysis/results/performance/task_difficulty.md).

| Debt form in the paper | Source |
|---|---|
| Empty tables; `old_*` tables; identifier columns without a foreign key; attributes duplicated in `projects` and `project_data` | [ddl_inventory.md](inventory/ddl_inventory.md) |
| Abandoned, added or unused columns (44 of 357) | [column_usage.md](inventory/column_usage.md) |
| Legacy and superseded tables, stale or misleading attributes, duplicated project metrics | [production_queries.sql](inventory/production_queries.sql), with the results in comments |
| Relation only via temporal ranges, undocumented rules | identified by the domain expert; see the task pages |

## Detections of published tools

DbDeo and SQLCheck were run on the DDL that the models received, and each detection was checked against the DDL.

| File | Content |
|---|---|
| [schema_debt_summary.md](detectors/results/schema_debt_summary.md) | findings, method and limits; start here |
| [schema_debt_details.md](detectors/results/schema_debt_details.md) | detections by rule, false alarms, confirmed issues, criteria |
| [detections.csv](detections.csv) | every detection with its assessment and the reason, written by `detections.py` |
| [detectors/](detectors/README.md) | the complete analysis: raw outputs, reports, scripts, both tools |

The analysis reads `harness/simplified_ddl.sql`. To reproduce it offline with Python 3.13 (this creates `~/DbDeoRunner` and `~/SqlCheckRunner`):

```bash
python3.13 schema_debt/detectors/reproduce_all.py
```

Confirmed detections affect 62 of the 133 tables, or **39 without Generic Primary Key**, the number in the paper.

The summary counts 22 identifier columns without a foreign key, the paper 25. The summary takes only names that end in `_id`;
the paper also counts `old_files.file_id_last_year`, `old_files.file_id_now` and `users.user_id_fb`.

## How the inventory was made

- `inventory/ddl_inventory.py` reads the DDL and an export of row counts of the production database.
- `inventory/column_usage_sql.py` writes the queries that count filled values. They ran on the production database; their
  counts are in `inventory/column_usage_counts.csv`, which `inventory/column_usage.py` classifies.
- `inventory/production_queries.sql` holds the remaining queries.

Only aggregate counts of the production database are published. `column_usage.py` can be re-run from this repository; the
others need the production database.
