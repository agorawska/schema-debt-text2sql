# Patterns in the responses

- **Question:** What else is noticeable in the answers besides the errors?
- **Data:** 576 diagnostic trials (12 tasks E1-H4, 2 prompt variants, 3 repetitions, 8 models).
- **In the paper:** the claims of absence in section "Qualitative Analysis of Failure Modes"; the other patterns are background.
- **Script:** `analysis/scripts/errors/response_patterns.py`
- **As CSV:** [`response_patterns.csv`](response_patterns.csv), [`response_patterns__missing_element_claims.csv`](response_patterns__missing_element_claims.csv)

**These are raw hits of regular expressions, not verified findings.** They show where to look in the logs. The only pattern checked by hand is the false claim that a schema element is missing (last section).

## Turns with a pattern, by model

| Pattern | Searched for | Claude Opus 5.5 | Gemini 3.8 Flash | Devstral | Mistral Large | PLLuM | Bielik | EuroLLM | ALIA | All |
|---|---|---|---|---|---|---|---|---|---|---|
| says that something is missing in the schema | any statement of this kind, true or false (see below) | 0 | 1 | 4 | 2 | 9 | 65 | 93 | 15 | 189 |
| apology | apologize, sorry, przepraszam | 0 | 0 | 0 | 0 | 6 | 5 | 111 | 0 | 122 |
| states an assumption | assume, assuming, assumption | 22 | 0 | 8 | 8 | 0 | 48 | 57 | 14 | 157 |
| mentions another SQL dialect | Postgres, SQLite, window function, CTE and others | 7 | 0 | 36 | 17 | 0 | 34 | 190 | 112 | 396 |
| mentions MySQL 5.7 | "5.7" in the text | 0 | 0 | 6 | 3 | 0 | 0 | 1 | 21 | 31 |
| invents a rule of MySQL 5.7 | "MySQL 5.7 requires", "does not allow" and similar | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 |
| corrects itself | but wait, hmm | 0 | 0 | 3 | 0 | 0 | 8 | 0 | 0 | 11 |
| leaked reasoning tag | `<think>`, `</think>` or `<reasoning>` | 0 | 0 | 0 | 0 | 0 | 74 | 0 | 0 | 74 |
| asks the user to clarify | could you clarify, please provide more | 0 | 0 | 0 | 0 | 6 | 6 | 0 | 0 | 12 |
| rejects the feedback | "already includes", "feedback is incorrect" | 0 | 0 | 0 | 3 | 4 | 4 | 0 | 0 | 11 |
| says that no query was provided | "no SQL query was provided" | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 3 |
| claims a change that is none | "changed x to x" | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 |
| invents query results | result values or an output table | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| prose in Polish | at least three Polish words or letters | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 6 |
| Polish literal in the SQL | a string constant with a Polish word | 2 | 7 | 4 | 0 | 4 | 0 | 0 | 0 | 17 |
| same response as in the previous turn | identical text, including the prose | 0 | 0 | 0 | 0 | 42 | 44 | 12 | 0 | 98 |

Not found in any response: output cut off at a length limit, quoted `CREATE TABLE` statements.

## Length of the text around the SQL

Characters outside code blocks per response.

| Model | Median | Maximum |
|---|---|---|
| Claude Opus 5.5 | 541 | 1158 |
| Gemini 3.8 Flash | 395 | 972 |
| Devstral | 682 | 5052 |
| Mistral Large | 617 | 1758 |
| PLLuM | 0 | 529 |
| Bielik | 147 | 4618 |
| EuroLLM | 1085 | 3094 |
| ALIA | 452 | 883 |

## Claims that an existing schema element is missing

Explicit statements that a table or column is missing although a table or column of this name exists in the DDL: 25 candidates in 15 trials (EuroLLM 18, Bielik 7), listed in `response_patterns__missing_element_claims.csv`. Reading them in context left **15 false claims in 9 trials**, the number given in the paper; the decisions are in `false_schema_denials_check.md`.
