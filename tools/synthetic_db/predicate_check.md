# Synthetic database: rows violating each ground-truth predicate

Predicates: 39; with violating rows: 33; result changes when the predicate is removed: 33.

| Task | Predicate | Violating rows | Result changes without it |
|---|---|---|---|
| C2 | `city_name LIKE 'K%'` | 70 | yes |
| E1 | `p.project_type = 'project'` | 0 | NO |
| E1 | `p.project_active = 1` | 872 | yes |
| E1 | `p.project_completed_at IS NULL` | 1042 | yes |
| E2 | `pp.active = true` | 55 | yes |
| E2 | `moderation_status = 'accepted'` | 423 | yes |
| E2 | `p2.project_type = 'project'` | 0 | NO |
| E2 | `p2.project_active = true` | 186 | yes |
| E3 | `n.notification_viewed_at IS NOT NULL` | 11741 | yes |
| E3 | `u.user_active = true` | 326 | yes |
| E4 | `u.user_active = true` | 87 | yes |
| E4 | `tel.completed_at IS NOT NULL` | 425 | yes |
| M1 | `p.project_active = 1` | 19 | yes |
| M1 | `p.project_type = 'project'` | 288 | yes |
| M1 | `p.project_completed_at IS NOT NULL` | 1265 | yes |
| M2 | `p.project_completed_at IS NOT NULL` | 876 | yes |
| M2 | `p.project_active = true` | 8 | yes |
| M2 | `pt.type_active = true` | 2759 | yes |
| M2 | `p.project_type = 'project'` | 62 | yes |
| M3 | `c.course_active = true` | 0 | NO |
| M4 | `p.project_active = true` | 19 | yes |
| M4 | `p.project_type = 'project'` | 288 | yes |
| M4 | `project_completed_at IS NOT NULL` | 1265 | yes |
| M4 | `pk.moderation_status = 'accepted' (EXISTS)` | 124 | yes |
| H1 | `p.project_type = 'project'` | 85 | yes |
| H1 | `e.id = '2023/2024'` | 2909 | yes |
| H1 | `p.project_completed_at IS NOT NULL` | 0 | NO |
| H1 | `p.project_active = 1` | 0 | NO |
| H1 | `pc.member_active = 1` | 49 | yes |
| H1 | `p.project_completed_at BETWEEN e.start_date AND e.end_date (join)` | 3251 | yes |
| H2 | `u.user_active = true` | 444 | yes |
| H2 | `u.g_is_teacher = 0` | 639 | yes |
| H3 | `us.provider = 'facebook'` | 143 | yes |
| H3 | `u.g_is_teacher = true` | 653 | yes |
| H3 | `u.user_active = true` | 0 | NO |
| H4 | `p.project_active = 1` | 310 | yes |
| H4 | `p.project_type = 'project'` | 5 | yes |
| H4 | `stage_id = 2 (planning subquery)` | 9620 | yes |
| H4 | `stage_id = 3 (execution subquery)` | 10654 | yes |
