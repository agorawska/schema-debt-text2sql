# Logs

768 reported trials, one folder each:

```
diagnostic/<model>/   576 trials: tasks E1-E4, M1-M4, H1-H4 (72 per model)
control/<model>/      192 trials: control queries C1-C4 (24 per model)
excluded/             88 versions of repaired trials from before the repair (index.csv)
trials.csv            one row per reported trial
turns.csv             one row per response: outcome, error families, feedback contexts, engine error, SQL
```

A folder is named `<study>_<task>_<prompt>_<model>_r<repetition>_<start time>_<id>`; `badanie` is Polish for "study". The
easiest way in is a [task page](../docs/tasks/README.md), which links every trial of a task.

## Files of a trial

| File | Content |
|---|---|
| `conversation.md` | the conversation for reading: question, responses, verdicts, feedback; without the system prompt |
| `state.json` | the complete record: prompts, model settings, responses, SQL, validation, execution, comparison, feedback |
| `events.jsonl` | events with timestamps |
| `summary.json` | metrics of the trial |
| `result-NN.jsonl` | full result of response NN, from the synthetic database; the first line holds the column names |

- `conversation.md`, `trials.csv` and `turns.csv` are generated from `state.json` by `tools/docs/build.py`. In
  `conversation.md`, a code block that starts inside a line is moved to a line of its own.
- `result_file` in `state.json` keeps the path recorded during the study (`logs/<trial>/result-NN.jsonl`), from before the
  trials were grouped by model. The file is in the folder of the trial.
- `results_source: "synthetic"` marks the regenerated results.

## Consistency check

`uv run python tools/logs/logs_verify.py` reports 5 errors in three early Mistral Large trials of E1, which were evaluated
manually before the automatic comparison was added. The notes `moved` (paths recorded on another machine) and `legacy` (older
log format) are informational. The warnings `result_mtime` appear after every checkout, because Git does not keep the time
stamps of files.

## Excluded versions

`excluded/` holds the version of each trial from before each repair, processed like the main logs: 78 copies of continued
trials (`<trial>__before_repair`, or `__before_repair1` and `__before_repair2` for the four trials continued twice) and 10
replaced runs (`<run>__replaced`; two each for E3_high EuroLLM r1 and r2, whose second run still met a function that the
validator wrongly rejected). `excluded/index.csv` links each copy to its reported trial and to its row in
`analysis/data/repairs.csv`. They are used only for `analysis/results/robustness/results_without_repairs.md`.
`logs_verify.py` skips them unless called with `logs/excluded`; it then reports only the shared identifiers and repetitions of
these copies.
