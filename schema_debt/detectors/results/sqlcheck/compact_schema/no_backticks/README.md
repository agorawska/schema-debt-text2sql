# SQLCheck run without backticks: compact_schema.sql

This folder repeats the analysis on a copy of `compact_schema.sql` with the backticks around
names removed. Nothing else was changed. The run on the unchanged file is in the folder above.

The rules of SQLCheck are patterns on plain text, so backticks prevent several of them from
matching. The figures on affected tables in the summary therefore come from this run. The raw
counts here are not a measure of debt, as some matches are accidental. The sheet
`Without backticks` in the report in the folder above compares both runs.

| File | Content |
| --- | --- |
| `no_backticks_compact_schema.sql` | Copy of the DDL, the input of this run |
| `sqlcheck_output_no_backticks.txt` | Raw SQLCheck output |
| `report_compact_schema_no_backticks.xlsx` | Excel report |

