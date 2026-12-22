# Manual check of the false schema denials

The section "PRECISE FALSE DENIALS" of `log_quirks.txt` lists 25 candidate statements that a table or column does not
exist, found by explicit phrasings. Each was read in context and compared with `harness/simplified_ddl.sql`.
Result: 15 false claims in 12 responses of 9 trials (EuroLLM: 13 claims, 10 responses, 7 trials; Bielik: 2, 2, 2).
Some responses later contradict or retract their own statement.

False claims:

| Model | Response | Element that exists |
|---|---|---|
| Bielik | E2_high r3 t1 | `project_partners.active` |
| Bielik | M1_low r1 t4 | `project_data.project_beneficiary` |
| EuroLLM | E3_high r1 t5 | `user_roles` |
| EuroLLM | E3_high r2 t4 | `users.g_is_teacher` |
| EuroLLM | E3_low r2 t5 | `user_is_moderator` |
| EuroLLM | E4_low r3 t3, t4, t5 (two statements each) | `users.user_active` |
| EuroLLM | H1_high r3 t4 | table `projects_history` |
| EuroLLM | H2_low r1 t3 | table `teachers` |
| EuroLLM | M3_low r1 t3 | `quiz_answers.quiz_id` |
| EuroLLM | M3_low r1 t4 | `quiz.quiz_id` |

Not false claims (10 statements):

- the element is indeed absent: Bielik E4_low r1 t3 and H4_low r1 t1; EuroLLM H1_high r3 t3, H1_low r2 t7 and M2_high r1 t5;
- conditional wording ("If the schema does not have ..."): EuroLLM H3_low r2 t4 and t5;
- about a wrong reference, with the column acknowledged in the same passage: Bielik H1_high r1 t1 (three statements).
