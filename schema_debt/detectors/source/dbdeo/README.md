# Technical debt analysis of database schemas with DbDeo

This folder holds the code that analyzes a database schema, given as a DDL file, with
[DbDeo](https://github.com/tushartushar/DbDeo). The analysis is a supporting part of the study
described in [the main README](../../README.md): its purpose is to quantify the schema debt of the schema used in the
study, so that the schema can be described reliably. The results of both tools are brought together
in [the summary](../../results/schema_debt_summary.md).

DbDeo cannot read a typical MySQL dump directly. This project therefore prepares the DDL for it, runs
the unmodified tool, and turns its output into readable reports. It also measures how each
preparation step affects the results.

Paths in this file are given from the main folder of the project.

## How to run

The whole analysis, with both tools and the summary, is run with one command, which is described in
[the main README](../../README.md). The commands below run only this tool, in the folder
`source/dbdeo`. They need Python 3.13, and on Linux and macOS the command is usually `python3.13`
rather than `python`.

To analyze a single schema, run:

```
python run_dbdeo.py ../../data/<file>.sql
```

To reproduce the results of all schemas and compare them byte for byte with the recorded ones, run:

```
python reproduce.py
```

To run only the tests, run:

```
python run_tests.py
```

The first run creates a virtual environment in `~/DbDeoRunner`, or in the folder named by the
`DBDEO_RUNNER_HOME` environment variable. DbDeo and all libraries are in `vendor/`, so no internet
connection is needed. The Excel reports must be closed before a run, because a file open in Excel
cannot be replaced. In that case the previous results stay in place, and the script says where the
new ones are.

## Scope of the analysis

The analysis covers database problems related to technical debt and to incorrect design or
development of a schema, which DbDeo calls database smells. The tool is available on
[GitHub](https://github.com/tushartushar/DbDeo) and is described in this paper:

> Tushar Sharma, Marios Fragkoulis, Stamatia Rizou, Magiel Bruntink, and Diomidis Spinellis.
> 2018. Smelly relations: measuring and understanding database schema quality. In Proceedings
> of the 40th International Conference on Software Engineering: Software Engineering in
> Practice (ICSE-SEIP '18). ACM, 55–64. https://doi.org/10.1145/3183519.3183529

According to its documentation, DbDeo can detect the problems listed below. The list describes what
the tool can report, not the results.

- Compound Attribute
- Adjacency List
- God Table
- Values in Column Definition
- Metadata as Data
- Multicolumn Attribute
- Clone Tables
- Duplicate Column Names
- Index Shotgun
- Obsolete Column Types

The list comes from the DbDeo documentation, a copy of which is in `vendor/dbdeo/README.md`. The
documentation gives only the names, so the `Summary` sheet of each Excel report describes how each
rule works, based on the DbDeo source code. Problems that these rules cannot see are described in
[the summary](../../results/schema_debt_summary.md).

## What comes from where

| Part | Origin |
| --- | --- |
| Detection: parsing, all rules, counting | **DbDeo**, unmodified, in `vendor/dbdeo` |
| Python libraries | **Third parties**, in `vendor/python_libs` |
| Preparing the DDL for DbDeo | **Added by us** |
| Running DbDeo in a repeatable way | **Added by us** |
| Excel reports, statistics of each run | **Added by us** |
| Assessment of the detections against the DDL | **Added by us** |
| Measuring the effect of the preparation | **Added by us** |

We did not change the rules of DbDeo, so all detections come from the tool. Our code only changes
what the tool reads and how its output is presented.

## What the scripts do

All scripts are in `source/dbdeo/`.

| Script | What it does |
| --- | --- |
| `run_dbdeo.py` | The main script. It takes one DDL and produces all results for it, in the steps below. |
| `report_xlsx.py` | It builds the Excel files from the output of DbDeo. |
| `assessment.py` | It compares the detections with the DDL, for the report. |
| `ablation_dbdeo.py` | It runs DbDeo on 17 variants of the DDL: the original, the flattened file, the file with all fixes, each fix alone, and all fixes but one. It is called by `run_dbdeo.py`, and it can also be run on its own. |
| `reproduce.py` | It runs everything for all schemas, and then the tests. |
| `run_tests.py` | It runs the automated tests in `tests/`. |

`run_dbdeo.py` works in these steps:

1. It creates a virtual environment from `vendor/`, and checks DbDeo against a hash.
2. It prepares the DDL, as described in the next section, and reports what was left out.
3. It runs DbDeo on the prepared file, in a temporary folder outside OneDrive.
4. It removes the absolute path and the time from the DbDeo log.
5. It builds the Excel report.
6. It runs `ablation_dbdeo.py`.
7. It writes the statistics of the run and copies everything to the folder of the schema.

## How the DDL is prepared

The source file is never modified. DbDeo reads a prepared copy with these changes:

| Change | Reason |
| --- | --- |
| Each statement is placed on one line. | DbDeo treats each line of the file as a separate statement. |
| Comments, identifier quoting and schema prefixes are removed. | They disturb the parser, which returns the schema name for `schema.table`. |
| Only the statements that DbDeo understands are kept. | DbDeo ignores the others, so they are counted and left out. |
| `IF NOT EXISTS` is removed. | These words are not part of the table name, but DbDeo does not expect them. |
| Indexes inside `CREATE TABLE` are moved to `CREATE INDEX` statements. | DbDeo reads only `CREATE INDEX`. |
| `CONSTRAINT` names on keys are removed. | Otherwise the key is read as a column called `constraint`. |
| `UNIQUE` constraints are removed. | DbDeo does not use them and can read them as columns. |
| Table-level `PRIMARY KEY` definitions are removed. | DbDeo does not recognize them and can read them as columns, and no rule uses primary keys. |
| `ON UPDATE` and `ON DELETE` are removed. | These words end up in the column list of the key, and `UPDATE` contains `DATE`. |
| `CHARSET` and `COLLATE` are removed. | `CHARSET` contains `CHAR`, which changes the detected type. |
| `JSON` is replaced with `CLOB`. | DbDeo drops columns of unknown types. |
| Tables named with SQL keywords get the suffix `_tbl`. | DbDeo would otherwise take the opening parenthesis as the name. |

`ablation.xlsx` shows what happens without each MySQL fix, and more details are given in the comments
of `source/dbdeo/run_dbdeo.py`.

## Results

A summary of both tools is in `results/schema_debt_summary.md`, and its tables, with the false alarms
and the confirmed issues, are in `results/schema_debt_details.md`.

The analyzed schema is `harness/simplified_ddl.sql` of this repository, which the scripts copy to
`data/compact_schema.sql`. It is the preprocessed DDL of the production schema
described in the paper, with 133 tables and 178 declared foreign keys. The paper reports that the
confirmed detections affect 39 of the 133 tables when Generic Primary Key is left out. This figure is
in the row "Either tool, without Generic Primary Key" of the table of affected tables in
`results/schema_debt_summary.md`, and the confirmed issues behind it are listed in
`results/schema_debt_details.md`.

The analyzed schemas are the `.sql` files in `data/`. Each of them has its own folder in
`results/dbdeo/`, which holds only the latest run:

| File in `results/dbdeo/<schema>/` | Content | Produced by |
| --- | --- | --- |
| `flatten_<name>.sql` | The prepared DDL, that is, what DbDeo actually read | `run_dbdeo.py` |
| `dbSmellsData/ddl.txt` | All detections, with the full statements | **DbDeo** |
| `dbSmellsData/aggregated_results.csv` | The number of detections per rule | **DbDeo** |
| `dbSmellsData/dbdeo_log.txt` | The log of the run | **DbDeo**, with the path and time removed by `run_dbdeo.py` |
| `report_<name>.xlsx` | A readable report of the detections | `report_xlsx.py`, from DbDeo output |
| `ablation.xlsx` | The effect of each preparation step | `ablation_dbdeo.py`, with counts from DbDeo |
| `README.md` | The time of the run, the duration of each stage, the versions and the results | `run_dbdeo.py` |

The name `ddl.txt` is always the same, as DbDeo gets a working file called `ddl.sql`. In
`aggregated_results.csv`, the row `ddl.txt` holds the results, and the row `dbdeo_log.txt` is always
zero, because DbDeo treats its own log as a results file.

The Excel report has these sheets:

| Sheet | Content |
| --- | --- |
| Summary | The number of detections per rule, with an explanation of each rule |
| Table coverage | How many tables are affected, and the status of each table |
| Detections | All detections, with table, column and details, and the assessment of each |
| By table | Tables ranked by the number of detections |
| Assessment | How many detections of each rule are confirmed, false alarms or unclear, and how this is decided |
| Method | The input, the versions, the changes to the DDL and notes on the rules |

The assessment comes from us, not from DbDeo. `assessment.py` compares the detections with the
definitions in the DDL, so it gives the same result on every run. Some rules are checked for each
detection, and others are judged as a whole, because they depend on MySQL or on queries. Confirmed
means that the issue reported by the tool is actually present in the DDL, which alone does not prove
a design flaw.

`ablation.xlsx` has these sheets:

| Sheet | Content |
| --- | --- |
| Overview | The original file, the flattened file and the final input, side by side |
| Without one fix | All fixes except one, with the changed values highlighted |
| Only one fix | Flattening plus one fix, with the changed values highlighted |
| Legend | How to read the file |

## Notes on the rules

- **Compound Attribute and Index Shotgun (variant 3)** need queries, so they give no meaningful result
  on a DDL.
- **Index Shotgun (variant 2)** checks the column a foreign key refers to, on which MySQL requires an
  index anyway, and it counts only `CREATE INDEX` statements, so its detections are false alarms.
- **Obsolete Column Types** comes from SQL Server. `TEXT` and `FLOAT` are regular types in MySQL, so
  its detections are false alarms.
- **Multicolumn Attribute** also matches prefixes containing a digit, such as `p24_`. The assessment
  separates these cases from real ones.
- **`ALTER TABLE`** statements are not read by DbDeo, so keys added in that way are not analyzed. The
  script reports how many such statements were skipped.
- **Duplicate Column Names** reports each conflicting column once, as one pair of tables.
- **Prepared input.** The results come from the prepared DDL, so they can differ from what other
  studies report for DbDeo. `ablation.xlsx` shows the effect of each change.

## Reproducibility

- DbDeo is included at commit `35381514eec29c2149c760b1cbce9323104c37e7`, and its sources are
  checked against a hash before each run. The details are in `vendor/README.md`.
- Libraries are installed offline from `vendor/python_libs`, with their hashes checked by pip.
- DbDeo runs with a fixed hash seed, as it collects its results in a set.
- The hashes of all results are recorded in `source/dbdeo/tests/expected_results.json`, and the tests
  compare every new result with them.

## License

The code in this folder is available under the MIT License, see [LICENSE](../../../../LICENSE). DbDeo is
available under its own license, as described in `vendor/README.md`.
