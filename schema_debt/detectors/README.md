# Technical debt analysis of the database schema

This folder holds the analysis of the technical debt of the database schema used in the study. The
analysis is a supporting part of the study: its purpose is to quantify the schema debt of this schema
reliably, so that the schema can be described. It uses two tools from the literature, DbDeo and SQLCheck,
and compares what they report with the DDL.

## Where to start

The results are described in two documents:

- [results/schema_debt_summary.md](results/schema_debt_summary.md) gives the key findings, describes
  the schemas, explains how to read the assessment of the detections, and shows how the results can be
  reproduced.
- [results/schema_debt_details.md](results/schema_debt_details.md) holds the tables behind the summary,
  with the false alarms by type and the list of confirmed issues.

Each tool has its own README, which describes its scripts, its results and the notes on its rules:
[DbDeo](source/dbdeo/README.md) and [SQLCheck](source/sqlcheck/README.md).

## Folder layout

```
.
├── README.md                     this file
├── reproduce_all.py              runs the whole analysis with one command
├── data/                         created by the first run: a copy of harness/simplified_ddl.sql, the
│                                 DDL that the LLMs received, under the name compact_schema.sql
├── source/                       the code written for this project
│   ├── dbdeo/                    running DbDeo and reporting its results, with tests
│   ├── sqlcheck/                 running SQLCheck and reporting its results, with tests
│   ├── study_ddl.py              copying the DDL of the study to data/
│   └── summary/                  building the summary of both tools
├── vendor/                       third-party software, included so that no download is needed
│   ├── dbdeo/                    DbDeo, unmodified
│   ├── sqlcheck/                 SQLCheck, unmodified, with the programs compiled from it
│   └── python_libs/              the Python libraries
└── results/                      everything produced from the schemas
    ├── schema_debt_summary.md    the summary of the results of both tools
    ├── schema_debt_details.md    the tables behind the summary
    ├── dbdeo/                    one folder per schema with the results of DbDeo
    └── sqlcheck/                 one folder per schema with the results of SQLCheck
```

## How to run

The analysis needs only Python 3.13, which is available from
[python.org](https://www.python.org/downloads/) for Windows and macOS, and from the package manager
on most Linux systems. The tools and all libraries are in `vendor/`, so no internet connection is
needed. On Linux and macOS, the command is usually `python3.13` rather than `python`.

To run the whole analysis, use this command in this folder:

```
python reproduce_all.py
```

It runs both tools on all schemas and then their automated tests, which compare every output byte for
byte with the recorded results. Finally, it checks that the two documents in `results/` agree with the
reports. The first run also creates the Python environments, in `~/DbDeoRunner` and
`~/SqlCheckRunner`, and the whole process takes one to two minutes.

To analyze a new or changed schema, place its `.sql` file in `data/` and use this command:

```
python reproduce_all.py --update
```

It runs the analysis, rebuilds the two documents and records the results as the new reference, so it
should be used only after checking that a change is intended. A schema that is no longer needed has
to be removed by hand, together with its folders in `results/dbdeo/` and `results/sqlcheck/`.

The Excel reports must be closed before a run, because a file open in Excel cannot be replaced.

The analysis was developed on Windows 11 and reproduced on macOS. Programs for Linux are included, but the
analysis has not been run there yet.

## What comes from where

DbDeo and SQLCheck are included without changes, so all detections come from these tools. Everything
in `source/` was written for this project: the preparation of the DDL for DbDeo, the second run of
SQLCheck without backticks, the Excel reports, the assessment of the detections, and the summary. The
README of each tool gives the details, and `vendor/README.md` describes the third-party software.

The papers on the tools are cited at the end of [the summary](results/schema_debt_summary.md).

## Reproducibility

- Both tools are included at fixed commits, and they are checked against hashes before each run.
- Libraries are installed offline from `vendor/python_libs`, with their hashes checked by pip.
- Text files use Unix line endings, and Excel files are written without compression and with fixed
  timestamps, so the same input gives identical bytes. Only each `README.md` in the results of a run
  differs, as it records the time of the run.
- `.gitattributes` keeps Git from changing line endings, which would change the hashes.

## License and citation

See [LICENSE](../../LICENSE) and [CITATION.cff](../../CITATION.cff) of the repository. The software in
`vendor/` has its own licenses, as described in `vendor/README.md`.
