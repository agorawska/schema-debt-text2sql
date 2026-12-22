# Blind review of the selected contexts

- **Question:** Does a second person, who sees neither the model nor the evaluator's choice, select the same contexts?
- **Data:** a random sample of 100 of the 307 first corrections of the diagnostic trials (45 large API, 55 self-deployed); materials in `blind_review/contexts/`.
- **In the paper:** the re-selection of contexts by the first author, under "Feedback" in section "Threats to Validity".
- **Script:** `analysis/scripts/feedback/blind_review.py`
- **As CSV:** [`blind_review.csv`](blind_review.csv)

The first author's selection contained 231/248 (93%) of the evaluator's contexts. The two sets were the same in 70/100 (70%) of the items, and their business-rule contexts in 81/100 (81%). **These numbers of the paper count two contexts that state the same rule as one**; with exact identifiers they are 218/248 (88%), 60/100 (60%) and 71/100 (71%).

## Agreement

Contexts that state the same rule count as one (the numbers of the paper):

| Models | Items | Same contexts | At least one in common | Evaluator's contexts also chosen by the first author | First author's contexts also chosen by the evaluator |
|---|---|---|---|---|---|
| all models | 100 | 70/100 (70%) | 99/100 (99%) | 231/248 (93.1%) | 231/253 (91.3%) |
| large API | 45 | 30/45 (67%) | 45/45 (100%) | 100/106 (94.3%) | 100/113 (88.5%) |
| self-deployed | 55 | 40/55 (73%) | 54/55 (98%) | 131/142 (92.3%) | 131/140 (93.6%) |

Exact identifiers:

| Models | Items | Same contexts | At least one in common | Evaluator's contexts also chosen by the first author | First author's contexts also chosen by the evaluator |
|---|---|---|---|---|---|
| all models | 100 | 60/100 (60%) | 96/100 (96%) | 218/248 (87.9%) | 218/253 (86.2%) |
| large API | 45 | 26/45 (58%) | 42/45 (93%) | 94/106 (88.7%) | 94/113 (83.2%) |
| self-deployed | 55 | 34/55 (62%) | 54/55 (98%) | 124/142 (87.3%) | 124/140 (88.6%) |

Business-rule contexts only (families business filter, business term, misleading element), same rule counted as one; an item without such a context on both sides counts as the same:

| Models | Items | Same contexts | At least one in common | Evaluator's contexts also chosen by the first author | First author's contexts also chosen by the evaluator |
|---|---|---|---|---|---|
| all models | 100 | 81/100 (81%) | 95/100 (95%) | 210/221 (95.0%) | 210/219 (95.9%) |
| large API | 45 | 39/45 (87%) | 44/45 (98%) | 97/100 (97.0%) | 97/100 (97.0%) |
| self-deployed | 55 | 42/55 (76%) | 51/55 (93%) | 113/121 (93.4%) | 113/119 (95.0%) |

By model, same rule counted as one:

| Models | Items | Same contexts | At least one in common | Evaluator's contexts also chosen by the first author | First author's contexts also chosen by the evaluator |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 11 | 7/11 (64%) | 11/11 (100%) | 24/28 (85.7%) | 24/27 (88.9%) |
| Gemini 3.8 Flash | 8 | 5/8 (63%) | 8/8 (100%) | 17/18 (94.4%) | 17/19 (89.5%) |
| Devstral | 10 | 6/10 (60%) | 10/10 (100%) | 25/26 (96.2%) | 25/28 (89.3%) |
| Mistral Large | 16 | 12/16 (75%) | 16/16 (100%) | 34/34 (100.0%) | 34/39 (87.2%) |
| PLLuM | 26 | 20/26 (77%) | 26/26 (100%) | 72/78 (92.3%) | 72/72 (100.0%) |
| Bielik | 11 | 7/11 (64%) | 10/11 (91%) | 18/21 (85.7%) | 18/20 (90.0%) |
| EuroLLM | 13 | 10/13 (77%) | 13/13 (100%) | 23/25 (92.0%) | 23/26 (88.5%) |
| ALIA | 5 | 3/5 (60%) | 5/5 (100%) | 18/18 (100.0%) | 18/22 (81.8%) |

## Contexts that state the same rule

- [CTX-002](../../../docs/feedback.md#ctx-002) and [CTX-016](../../../docs/feedback.md#ctx-016): the edition of a project follows from its completion date.
- [CTX-023](../../../docs/feedback.md#ctx-023) and [CTX-054](../../../docs/feedback.md#ctx-054): a user can have several login methods.
- [CTX-058](../../../docs/feedback.md#ctx-058) and [CTX-001](../../../docs/feedback.md#ctx-001): no effect, because CTX-058 was chosen in no item.

Counting them as one changes 13 items (2, 13, 15, 25, 33, 34, 50, 55, 68, 70, 88, 98, 99): the evaluator chose CTX-002 in 8 and CTX-023 in 5, the first author the other context of the pair.

## Did the differences matter for the trials?

Same rule counted as one. An item with several differences is counted in the last row that applies.

| Difference | large API: items | large API: solved trials | self-deployed: items | self-deployed: solved trials |
|---|---|---|---|---|
| same contexts | 30 | 27 | 40 | 13 |
| evaluator gave an additional context | 3 | 3 | 8 | 1 |
| first author chose a context given in a later turn | 4 | 4 | 2 | 1 |
| first author chose a context never given in the trial | 8 | 8 | 5 | 0 |

| Models | Contexts chosen by both | Only by the evaluator | Only by the first author | of these, given in a later turn |
|---|---|---|---|---|
| all models | 231 | 17 | 22 | 7 |
| large API | 100 | 6 | 13 | 5 |
| self-deployed | 131 | 11 | 9 | 2 |

- In the sampled turns, the evaluator gave the large API models 106 contexts, and the first author chose 113; for the self-deployed models 142 and 140. The sample therefore does not show that the evaluator helped the large API models more.
- In 5 unsolved trials (items 22, 61, 72, 80, 93), the first author chose a context that the evaluator never gave. The logs cannot show whether it would have changed the outcome.

## Limits

- The first author worked with the query results of the production database. The published items show the results of the synthetic database.
- The 100 items contain 89 distinct queries, because trials can produce the same query.
- The reviewer is an author of the paper, not an independent expert.
