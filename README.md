# Text-to-SQL on a Production Schema with Technical Debt

Online appendix to the paper *Text-to-SQL on a Production Schema with Technical Debt: How LLMs Fail and
Recover under Human-in-the-Loop Feedback* (PVLDB, Experiment, Analysis & Benchmark track).

Anna Gorawska, Mateusz Bugajak  
Silesian University of Technology, Gliwice, Poland

Eight LLMs answered 12 diagnostic questions and 4 control questions over a real schema of 133 tables. Each question
was asked with a low-context and a high-context prompt, three times per model: 768 trials with 1,950 responses. A wrong
answer was corrected with an error message or a message of a domain expert, until it was right or the error budget ended.

## Where to find what

| I want to ... | Go to |
|---|---|
| find the source of a table, figure or number of the paper | [docs/paper_map.md](docs/paper_map.md) |
| see a task: prompts, reference query, expected result, how each model did | [docs/tasks/](docs/tasks/README.md) |
| read a conversation with a model | the ✓ and ✗ links in a task page, or `conversation.md` in a folder of [logs/](logs/README.md) |
| see the corrections of the expert | [docs/feedback.md](docs/feedback.md) |
| see how a second person, blinded to the model, checked the judgments and the corrections | [blind_review/](blind_review/README.md) |
| read or recompute the results | [analysis/](analysis/README.md) |
| see the schema debt | [schema_debt/](schema_debt/README.md) |
| filter all trials or all responses in a spreadsheet | [logs/trials.csv](logs/trials.csv), [logs/turns.csv](logs/turns.csv) |
| know exactly how a trial ran | [docs/protocol.md](docs/protocol.md) |
| run a query or a new trial | [below](#running-it-yourself) |

**Query results in this repository come from a synthetic database, not from production**, because the production
database contains personal data. The queries, responses, feedback, engine messages, execution times and verdicts are those
of the study. Re-scored on the synthetic database, all 770 distinct executed queries keep their verdict
([validation](tools/synthetic_db/validation.md)).

## Layout

```
docs/          guides: paper map, task pages, feedback contexts, protocol
logs/          the conversations: diagnostic/<model>/, control/<model>/, excluded/ (versions before repairs)
analysis/      results/ to read, scripts/ that write them, data/ with the error-family mappings and the repairs
blind_review/  checks by the first author without seeing the model: accepted results, choice of corrections
schema_debt/   inventory of the debt in the schema, detections of DbDeo and SQLCheck
harness/       what the models received and the program that ran the trials: prompts, DDL, reference queries,
               expected results, feedback repository, model settings
tools/         synthetic database, DDL preprocessing, checks of the logs, generator of the pages in docs/
tests/         test suite
```

## Running it yourself

Python 3.14 with [uv](https://docs.astral.sh/uv/). The analyses read only the logs and need neither a database nor API keys.

```bash
uv sync
uv run python analysis/run_all.py            # recompute all results
uv run python tools/docs/build.py            # regenerate the task pages, conversations and CSV lists
uv run python tools/logs/logs_verify.py      # check the consistency of the logs
uv run pytest
```

Synthetic database (MySQL 5.7, 106,165 rows in 50 tables, [details](tools/synthetic_db/README.md)):

```bash
docker compose -f tools/synthetic_db/docker-compose.yml up -d --wait   # 127.0.0.1:8212
SYNTH_DB_PASSWORD=synth uv run python tools/synthetic_db/validate.py --port 8212
```

New trials:

```bash
uv run python harness/main.py --demo     # offline, with recorded responses
uv run python harness/main.py --list     # tasks and models
cp .env.example .env                     # API keys and MYSQL_*, e.g. the synthetic database
uv run python harness/main.py --task E1_low --models claude --repetitions 3
uv run python harness/main.py --resume logs/<trial folder>
```

For the self-deployed models, put your endpoint address in `harness/models.json`; server settings are in
[harness/SERVING.md](harness/SERVING.md).

## Citation and licence

Please cite the paper ([CITATION.cff](CITATION.cff)). Code: MIT. Data, logs and documentation: CC BY 4.0. **The schema and
the synthetic database are not openly licensed**: they may be used only to review and reproduce the results of the paper.
Which file falls under which terms: [LICENSE](LICENSE).
