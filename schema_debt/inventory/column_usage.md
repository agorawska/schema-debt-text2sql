# Column usage over time

- **Question:** Which columns were abandoned, added later or never used?
- **Data:** all tables of the production database with at least 1,000 rows; aggregate counts only.
- **In the paper:** the row on abandoned, added and unused columns in the inventory of schema debt.
- **Script:** `schema_debt/inventory/column_usage.py`
- **As CSV:** [`column_usage.csv`](column_usage.csv)

## Definitions

Old rows date from before 2020, recent rows from 2024 onward. Tables without a creation date are split into the lowest and highest quarter of the key range. A value is filled if it is not NULL, not an empty string and, for numbers, positive.

| Class | Columns | Definition |
|---|---|---|
| abandoned | 28 | filled in at least 30 old rows, but in none or at most 2% of the recent rows (in the latter case, at least 20% of the old rows) |
| added | 10 | filled in at most 2% of the old rows, but in at least 20% of the recent rows |
| never used | 6 | no filled value; boolean flags are left out, because 0 is a valid value |
| sparse | 9 | filled in less than 5% of all rows; boolean flags are left out |

Examined: 357 columns in 46 tables. The paper counts the abandoned, added and never used columns, not the sparse ones.

## Abandoned

| Table | Column | Filled, all rows | Old rows | Recent rows |
|---|---|---|---|---|
| schools | school_lat | 43.6% | 98% | 2% |
| schools | school_lng | 43.6% | 98% | 2% |
| schools | school_patron | 15.3% | 35% | 0% |
| schools | school_ext_id | 39.4% | 91% | 0% |
| schools | school_commune_code | 42.6% | 98% | 0% |
| schools | school_district_code | 39.4% | 91% | 0% |
| schools | school_complexity_code | 39.4% | 91% | 0% |
| schools | school_age_class_code | 39.4% | 91% | 0% |
| schools | school_fax | 35.0% | 81% | 0% |
| schools | school_post | 40.0% | 91% | 2% |
| schools | school_audience_code | 39.4% | 91% | 0% |
| schools | school_speciality_code | 39.4% | 91% | 0% |
| projects | project_mentor_project_id | 33.0% | 41% | 1% |
| projects | team_image | 2.1% | 6% | 0% |
| projects | project_partner_user_id | 0.2% | 1% | 0% |
| users | user_id_fb | 9.5% | 22% | 0% |
| users | user_fb_token | 1.3% | 4% | 0% |
| users | user_city | 5.7% | 15% | 0% |
| users | user_desc | 0.3% | 1% | 0% |
| users | user_invited_project_id | 0.4% | 1% | 0% |
| users | user_remind_token | 1.1% | 3% | 0% |
| users | user_remind_token_created_at | 3.8% | 10% | 0% |
| users | user_is_moderator | 0.0% | 0% | 0% |
| users | user_messenger_nick | 0.2% | 1% | 0% |
| users | user_virtual_money | 0.6% | 2% | 0% |
| jobs | job_done | 27.3% | 73% | 0% |
| project_course | course_payment_status | 0.0% | 0% | 0% |
| points_projects | project_course_id | 17.0% | 58% | 0% |

## Added

| Table | Column | Filled, all rows | Old rows | Recent rows |
|---|---|---|---|---|
| questions | question_active | 69.2% | 0% | 100% |
| projects_keepers | last_updated_at | 55.6% | 0% | 84% |
| project_data | project_jobs_count_execution | 11.2% | 0% | 41% |
| project_data | project_communication_channels_count_planning | 23.3% | 0% | 86% |
| project_data | project_communication_channels_count | 9.6% | 0% | 35% |
| projects | internal_id | 57.2% | 0% | 99% |
| projects | school_id | 58.4% | 1% | 97% |
| users | user_accept_1 | 14.1% | 1% | 47% |
| projects_stage | stage_created_by | 25.3% | 0% | 56% |
| files | internal_id | 35.8% | 0% | 74% |

## Never used

| Table | Column | Filled, all rows | Old rows | Recent rows |
|---|---|---|---|---|
| feedback_results | feedback_type | 0.0% | 0% | 0% |
| resignations | new_owner_id | 0.0% | 0% | 0% |
| removes | course_id | 0.0% | 0% | 0% |
| projects_requests | request_course_id | 0.0% | 0% | 0% |
| users | user_seen_tutorials | 0.0% | 0% | 0% |
| jobs | job_previous_index | 0.0% | 0% | 0% |

## Sparse

| Table | Column | Filled, all rows | Old rows | Recent rows |
|---|---|---|---|---|
| schools | school_mentor_type | 0.0% | 0% | 0% |
| schools | school_flat_no | 1.8% | 0% | 4% |
| schools | school_complex | 1.7% | 2% | 2% |
| projects | mentor | 0.0% | 0% | 0% |
| users | user_invited_token | 0.0% | 0% | 0% |
| users | user_psid_fb | 1.1% | 2% | 0% |
| users | user_temporary_email | 0.5% | 1% | 0% |
| users | g_order_low_priority | 0.2% | 0% | 0% |
| users | school_subjects_updated_at | 0.0% | 0% | 0% |

## Tables with old rows but no recent ones

Left out above, because the whole table is no longer used.

| Table | Rows |
|---|---|
| `invitations` | 49871 |
| `email` | 13102 |
| `projects_members_points` | 11403 |
| `feedback` | 6526 |
| `invitations_usage` | 4187 |
| `alumn_info` | 2236 |
| `payments` | 1824 |
| `reason_unsubscribe` | 1411 |
| `landings` | 1310 |
| `virtual_money_history` | 1271 |
