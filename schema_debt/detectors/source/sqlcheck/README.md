# Technical debt analysis of database schemas with SQLCheck

This folder holds the code that analyzes a database schema, given as a DDL file, with
[SQLCheck](https://github.com/jarulraj/sqlcheck). The analysis is a supporting part of the study
described in [the main README](../../README.md): its purpose is to quantify the schema debt of the schema used in the
study, so that the schema can be described reliably. The results of both tools are brought together
in [the summary](../../results/schema_debt_summary.md).

SQLCheck reads a DDL file as it is. This project compiles the unmodified tool, runs it, and turns its
text output into readable reports. Each DDL is analyzed twice: as it is, and as a copy without the
backticks around names, because backticks prevent several rules from matching.

Paths in this file are given from the main folder of the project.

## How to run

The whole analysis, with both tools and the summary, is run with one command, which is described in
[the main README](../../README.md). The commands below run only this tool, in the folder
`source/sqlcheck`. They need Python 3.13, and on Linux and macOS the command is usually `python3.13`
rather than `python`.

To analyze a single schema, run:

```
python run_sqlcheck.py ../../data/<file>.sql
```

To reproduce the results of all schemas and compare them byte for byte with the recorded ones, run:

```
python reproduce.py
```

To run only the tests, run:

```
python run_tests.py
```

The first run creates a virtual environment in `~/SqlCheckRunner`, or in the folder named by the
`SQLCHECK_RUNNER_HOME` environment variable. SQLCheck and all libraries are in `vendor/`, so no
internet connection is needed. The Excel reports must be closed before a run, because a file open in
Excel cannot be replaced. In that case the previous results stay in place, and the script says where
the new ones are.

The compiled programs are not signed, so antivirus software may warn about them. To repeat their
build, run:

```
python -m pip install ziglang==0.17.1
python build_sqlcheck.py
```

## Scope of the analysis

The analysis covers database problems related to technical debt and to incorrect design or
development of a schema, which SQLCheck calls SQL anti-patterns. The tool is available on
[GitHub](https://github.com/jarulraj/sqlcheck) and is described in this paper:

> Prashanth Dintyala, Arpit Narechania, and Joy Arulraj. 2020. SQLCheck: Automated Detection and
> Diagnosis of SQL Anti-Patterns. In Proceedings of the 2020 ACM SIGMOD International Conference on
> Management of Data (SIGMOD '20). ACM, 2331–2345. https://doi.org/10.1145/3318464.3389754

According to its documentation, SQLCheck can detect the problems listed below. The list describes
what the tool can report, not the results.

| Category | Rules |
| --- | --- |
| Logical database design | Multi-Valued Attribute, Recursive Dependency, Primary Key Does Not Exist, Generic Primary Key, Foreign Key Does Not Exist, Entity-Attribute-Value Pattern, Metadata Tribbles |
| Physical database design | Imprecise Data Type, Values In Definition, Files Are Not SQL Data Types, Too Many Indexes, Index Attribute Order |
| Application development | Readable Passwords |

SQLCheck also has 16 rules for queries, such as SELECT * and GROUP BY Usage. A DDL contains no
queries, so these rules say little about a schema, and they are listed in the copy of the SQLCheck
documentation in `vendor/sqlcheck/README.md`. The source code has one more rule that the
documentation does not list, JOIN Without Equality Check.

The `Summary` sheet of each Excel report describes how each rule works, based on the SQLCheck source
code. Problems that these rules cannot see are described in
[the summary](../../results/schema_debt_summary.md).

## What comes from where

| Part | Origin |
| --- | --- |
| Detection: all rules, counting, text output | **SQLCheck**, unmodified sources in `vendor/sqlcheck` |
| Python libraries | **Third parties**, in `vendor/python_libs` |
| Compiled programs in `vendor/sqlcheck/bin` | **Built by us** from the SQLCheck sources, as its release has no program for Windows |
| Small replacement for the gflags library, in `source/sqlcheck/gflags_shim` | **Added by us**. It only reads the command line, and it lets the sources compile with one command. |
| Running SQLCheck in a repeatable way | **Added by us** |
| Second run on a copy without backticks | **Added by us** |
| Excel reports, statistics of each run | **Added by us** |
| Assessment of the detections against the DDL | **Added by us** |

We did not change the rules of SQLCheck, so all detections come from the tool.

## What the scripts do

All scripts are in `source/sqlcheck/`.

| Script | What it does |
| --- | --- |
| `run_sqlcheck.py` | The main script. It takes one DDL and produces all results for it, in the steps below. |
| `report_xlsx.py` | It reads the output of SQLCheck and builds the Excel reports. |
| `assessment.py` | It compares each detection with the DDL, for the report. |
| `reproduce.py` | It runs everything for all schemas, and then the tests. |
| `run_tests.py` | It runs the automated tests in `tests/`. |
| `build_sqlcheck.py` | It compiles SQLCheck for all systems, and it is needed only to verify or repeat the build. |

`run_sqlcheck.py` works in these steps:

1. It creates a virtual environment from `vendor/`.
2. It picks the compiled SQLCheck for the current system, and checks it against a hash.
3. It runs SQLCheck on the unchanged DDL, with all risk levels and plain output.
4. It saves the raw output, with Unix line endings, in a temporary folder outside OneDrive.
5. It runs SQLCheck again on a copy of the DDL with the backticks around names removed, and keeps this
   run in the subfolder `no_backticks`.
6. It builds both Excel reports, and checks that the number of detections read from each output equals
   the total printed by SQLCheck.
7. It writes the statistics of the run and copies everything to the folder of the schema.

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

The two runs have different roles. The run on the unchanged file shows how the tool behaves on the
original dump. The second run differs only by the removed backticks, and the figures on affected
tables in the summary come from it, because only there can the rules based on names match.

The analyzed schemas are the `.sql` files in `data/`. Each of them has its own folder in
`results/sqlcheck/`, which holds only the latest run:

| File in `results/sqlcheck/<schema>/` | Content | Produced by |
| --- | --- | --- |
| `sqlcheck_output.txt` | All detections, with the statements and a summary | **SQLCheck**, with line endings unified by `run_sqlcheck.py` |
| `report_<name>.xlsx` | A readable report of the detections | `report_xlsx.py`, from SQLCheck output |
| `README.md` | The time of the run, the duration of each stage, the versions and the results | `run_sqlcheck.py` |
| `no_backticks/` | The second run, described below | `run_sqlcheck.py` |

The second run has its own subfolder, so that the two runs stay apart:

| File in `results/sqlcheck/<schema>/no_backticks/` | Content | Produced by |
| --- | --- | --- |
| `README.md` | What the folder holds | `run_sqlcheck.py` |
| `no_backticks_<name>.sql` | A copy of the DDL without backticks | `run_sqlcheck.py` |
| `sqlcheck_output_no_backticks.txt` | All detections for that copy | **SQLCheck**, with line endings unified by `run_sqlcheck.py` |
| `report_<name>_no_backticks.xlsx` | A readable report for that copy | `report_xlsx.py`, from SQLCheck output |

The Excel report has these sheets:

| Sheet | Content |
| --- | --- |
| Summary | The number of detections per rule, with an explanation of how each rule works |
| Table coverage | How many tables are affected, and the status of each table |
| Detections | All detections, with rule, category, risk, table and matched text, and the assessment of each |
| By table | Tables ranked by the number of schema rule detections |
| Without backticks | Only in the report of the unchanged file: the detections per rule in both runs |
| Assessment | How many detections of each rule are confirmed, false alarms or unclear, and how this is decided |
| Method | The input, the version and notes on the rules |

In these sheets, schema rules are the logical design, physical design and application rules. The
query rules and hints are counted separately, as they say little about a schema.

The assessment comes from us, not from SQLCheck. `assessment.py` compares each detection with the
definitions in the DDL, so it gives the same result on every run. Confirmed means that the issue
reported by the tool is actually present in the DDL, which alone does not prove a design flaw.

## Notes on the rules

- **Text patterns.** Each rule is a regular expression applied to one statement, so the rules do not
  see relations between tables and can match by accident. The assessment compares the detections with
  the DDL.
- **Rules that never fire.** Primary Key Does Not Exist and Foreign Key Does Not Exist are blocked by a
  condition in `CheckPattern` in `checker.cpp`, so a count of 0 for them carries no information.
- **Recursive Dependency** misses a multi-line `CREATE TABLE` with the opening parenthesis on the next
  line, because the table name then includes a line break. Without backticks it also matches other
  tables whose names start the same way, such as `course_stage` for `course`.
- **Backticks.** The rules work on text, so backticks around names prevent several of them from
  matching, such as Generic Primary Key, Multi-Valued Attribute, Metadata Tribbles on column names and
  Files Are Not SQL Data Types. This is why each DDL is also analyzed without them.
- **Rules for queries.** Their matches on a DDL are accidental. For example, Spaghetti Query Alert
  depends only on the length of a statement.
- **Hints.** NULL Usage and NOT NULL Usage are hints rather than problems.
- **Index Attribute Order** fires on `CREATE INDEX` statements as a reminder rather than as an
  assessment.
- **Matched text.** SQLCheck prints only the last match in a statement.
- **Public version.** The paper also describes an analysis of data, so its results may differ from
  those of the public tool.

The tool was not changed, so this behavior is part of the results.

## Reproducibility

- SQLCheck is included at commit `cb672ff4c9a1120e259ec358674ab843876521a1`, with its sources
  unmodified. The details are in `vendor/README.md`.
- The compiled programs are in `vendor/sqlcheck/bin`, and their hashes are checked before each run.
  Repeating the build gives identical files.
- Libraries are installed offline from `vendor/python_libs`, with their hashes checked by pip.
- SQLCheck gets only the file name, so its output does not depend on where the project is.
- The hashes of all results are recorded in `source/sqlcheck/tests/expected_results.json`, and the
  tests compare every new result with them.

## License

The code in this folder is available under the MIT License, see [LICENSE](../../../../LICENSE). SQLCheck is
available under its own license, as described in `vendor/README.md`.
