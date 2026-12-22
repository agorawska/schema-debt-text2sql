# Analysis

All scripts read the logs in `logs/` and write to `results/` (or print to standard output, saved in `results/` as
`.txt`). Run them from the repository root, e.g. `uv run python analysis/scripts/error_families.py`. Unless noted,
they use the 576 diagnostic trials (tasks E1-H4) and need no database.

| Script | Output | Content |
|---|---|---|
| `results_stats.py` | `results_stats.txt` | success rates, turns, initial valid SQL, success by turn, per task and prompt variant |
| `significance_tests.py` | `significance_tests.md` | cluster-bootstrap confidence intervals, McNemar tests, error recurrence by model group |
| `unit_level_tests.py` | `unit_level_tests.md` | configuration- and task-level sign tests, debt-exposure score, distractor tables, Bielik's validator rejections |
| `error_families.py` | `error_families.md` | error-family distribution (mappings in `data/engine_families.csv`, `data/context_families.csv`) |
| `feedback_uptake.py` | `feedback_uptake.md` | uptake of feedback contexts, repetition loops, token cost |
| `feedback_consistency.py` | `feedback_consistency.md` | consistency of context selection: same query with the same earlier contexts, CTX-014 after an unchanged query, overlap of the contexts per configuration with an exact permutation test over model groups, contexts per correction |
| `schema_error_split.py` | `schema_error_split.txt` | unknown-column errors split into misplaced and non-existent columns, unknown tables |
| `equivalence_rules.py` | `equivalence_rules.md` | evaluator's acceptances re-scored with explicit equivalence rules |
| `accepted_mismatches.py` | `accepted_mismatches.csv` | trials accepted by the evaluator despite an automatic mismatch, by category |
| `task_structure.py` | `task_structure.md` | structural metrics of the ground-truth queries and their correlation with first-attempt success |
| `paper_numbers.py` | `paper_numbers.md` | numbers cited in the text that the other scripts do not print (turn counts, recurrence, loops, budgets) |
| `sensitivity_checks.py` | `sensitivity_checks.md` | EX by prompt variant, results without the repaired trials and with their original versions, cluster-bootstrap intervals for uptake and recurrence, Bielik's first responses, repeated invalid references |
| `log_quirks.py` | `log_quirks.txt` | qualitative patterns in responses (Polish text, schema denials, leaked reasoning, loops) |
| `debt_inventory.py` | `debt_inventory.md` | countable part of the schema-debt inventory; needs a row-count export of the database |
| `column_usage_sql.py`, `column_usage.py` | `data/column_usage_results.csv` | column fill rates in old and recent rows; the SQL ran on the production database |

Other files in `results/`:

- `supplementary_tables.md`: tables moved from the paper (success by turn, by prompt variant, task challenges,
  accepted mismatches, the Bielik validator correction, the control queries C1-C4);
- `repairs.csv`: the 81 diagnostic trials continued or replaced after the initial runs (86 rows; five trials were
  repaired twice), with the reason, the turn the trial was continued from and the status before and after;
- `false_denials_check.md`: manual check of the false schema denials found by `log_quirks.py`;
- `bielik_template_check.md`: check that Bielik's endpoint used the published chat template with default settings.

`data/debt_inventory_db.sql` and `data/column_usage_results.csv` are aggregate queries and their results on the
production database (counts only, no row data).
