# Distractor tables

- **Question:** Do the models use the obsolete and empty tables that were left in the schema?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the sentence on obsolete and empty structures in section "Quantitative Error Analysis".
- **Script:** `analysis/scripts/errors/distractor_tables.py`
- **As CSV:** [`distractor_tables.csv`](distractor_tables.csv)

## Queries that use a distractor table

Responses with extracted SQL, in brackets the number of trials. The tables are listed in the script (`DISTRACTORS`); their kinds are those of the schema-debt inventory.

| Model | Queries | with a legacy table | with an empty table | with a superseded table | with any of them |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 110 | 0 (0 trials) | 0 (0 trials) | 0 (0 trials) | 0 |
| Gemini 3.8 Flash | 114 | 0 (0 trials) | 1 (1 trials) | 0 (0 trials) | 1 |
| Devstral | 144 | 1 (1 trials) | 0 (0 trials) | 0 (0 trials) | 1 |
| Mistral Large | 141 | 0 (0 trials) | 0 (0 trials) | 0 (0 trials) | 0 |
| PLLuM | 276 | 2 (1 trials) | 0 (0 trials) | 0 (0 trials) | 2 |
| Bielik | 255 | 0 (0 trials) | 0 (0 trials) | 0 (0 trials) | 0 |
| EuroLLM | 310 | 38 (11 trials) | 0 (0 trials) | 0 (0 trials) | 38 |
| ALIA | 307 | 4 (1 trials) | 0 (0 trials) | 0 (0 trials) | 4 |
| All models | 1657 | 45 | 1 | 0 | 46 |

## Tables used

| Table | Kind | Queries |
|---|---|---|
| `projects_history` | legacy | 43 |
| `projects_history_members` | legacy | 3 |
| `projects_members_points` | legacy | 1 |
| `project_leader` | empty | 1 |
