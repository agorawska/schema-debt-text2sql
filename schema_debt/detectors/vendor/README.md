# Third-party software

This folder holds the third-party software that the analysis needs, so that it runs without an
internet connection. The tools are copies of their sources, without any changes. The only files
produced here are the compiled SQLCheck programs, which were built from those unchanged sources.

## dbdeo/

An unmodified copy of DbDeo by Tushar Sharma, under the MIT License (see `dbdeo/LICENSE`).

- Source: https://github.com/tushartushar/DbDeo
- Commit: 35381514eec29c2149c760b1cbce9323104c37e7
- Copied: `DbDeo/`, `Model/`, `LICENSE`, `README.md`
- Left out, as not used here: `dist/`, `SQLExtract/`, `SQLRepoDownload/`

`source/dbdeo/run_dbdeo.py` refuses to run if the Python sources differ from the pinned hash.

## sqlcheck/

The unmodified sources of SQLCheck by Joy Arulraj and contributors, under the Apache License 2.0 (see
`sqlcheck/LICENSE`).

- Source: https://github.com/jarulraj/sqlcheck
- Commit: cb672ff4c9a1120e259ec358674ab843876521a1
- Copied: `src/`, `LICENSE`, `README.md`

`sqlcheck/bin/` holds SQLCheck compiled from these sources by `source/sqlcheck/build_sqlcheck.py`, with
Zig 0.17.1 (`ziglang` on PyPI), for Windows, Linux and macOS. The release of SQLCheck has no program for
Windows, so all programs are built from the same sources. The build uses a small header written for
this project, `source/sqlcheck/gflags_shim`, which replaces the gflags library for reading the command
line and does not affect the analysis. `source/sqlcheck/run_sqlcheck.py` checks each program against
its hash before a run.

## python_libs/

The Python libraries, installed from the `requirements.txt` file of each tool, with their hashes
checked by pip. All of them are pure Python, so the same files work on every system.

- sqlparse 0.6.1, BSD License, used by DbDeo
- openpyxl 3.1.5, MIT License
- et_xmlfile 2.0.0, MIT License
