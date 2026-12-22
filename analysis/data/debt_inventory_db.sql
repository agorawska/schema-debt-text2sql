-- Schema-debt checks that need the data (MySQL 5.7, read-only). Results as of the study snapshot
-- are given in the comments and reported in Table "Inventory of schema debt" of the paper.

-- 1. Period covered by legacy and superseded tables
SELECT 'removes' AS t, COUNT(*) AS n, MIN(remove_created_at) AS first, MAX(remove_created_at) AS last FROM removes
UNION ALL SELECT 'project_members_removes', COUNT(*), MIN(created_at), MAX(created_at) FROM project_members_removes
UNION ALL SELECT 'resignations', COUNT(*), MIN(resignation_created_at), MAX(resignation_created_at) FROM resignations
UNION ALL SELECT 'project_members_resignations', COUNT(*), MIN(created_at), MAX(created_at) FROM project_members_resignations
UNION ALL SELECT 'virtual_money_history', COUNT(*), MIN(history_time), MAX(history_time) FROM virtual_money_history
UNION ALL SELECT 'user_partners', COUNT(*), MIN(created_at), MAX(created_at) FROM user_partners
UNION ALL SELECT 'invitations', COUNT(*), MIN(invitation_created_at), MAX(invitation_created_at) FROM invitations
UNION ALL SELECT 'invitations_usage', COUNT(*), MIN(usage_created_at), MAX(usage_created_at) FROM invitations_usage
UNION ALL SELECT 'notification', COUNT(*), MIN(notification_create_date), MAX(notification_update_date) FROM notification
UNION ALL SELECT 'news', COUNT(*), MIN(news_date), MAX(news_date) FROM news
UNION ALL SELECT 'users_history_prizes', COUNT(*), MIN(user_prize_edition), MAX(user_prize_edition) FROM users_history_prizes
UNION ALL SELECT 'projects_history', COUNT(*), MIN(project_edition), MAX(project_edition) FROM projects_history;
-- removes 2016-10 .. 2025-08 (11,990); project_members_removes 2025-06 .. (1,928)
-- resignations 2016-10 .. 2025-08 (8,023); project_members_resignations 2025-06 .. (603)
-- virtual_money_history 2016-10 .. 2020-05; user_partners 2018-09 .. 2018-11; invitations .. 2021-07;
-- invitations_usage .. 2018-11; notification 2016-06 .. 2017-04; news 2016-10 .. 2017-05;
-- users_history_prizes and projects_history: editions 2010/2011 .. 2015/2016 (import from the previous application)

-- 2. Old and new tables overlap
SELECT SUM(remove_created_at >= '2025-06-25') FROM removes;                -- 18
SELECT SUM(resignation_created_at >= '2025-06-30') FROM resignations;      -- 18
SELECT COUNT(*), SUM(EXISTS (SELECT 1 FROM projects p WHERE p.project_id = h.project_id))
FROM projects_history h;                                                    -- 874, 363

-- 3. projects.project_edition vs the edition derived from the completion date
SELECT COUNT(*), SUM(p.project_edition = e.id)
FROM projects p JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date
WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NOT NULL;  -- 9,742, 3,027

-- 4. Duplicated or stale attributes
SELECT COUNT(*), SUM(u.user_city IS NULL OR u.user_city = '')
FROM users u JOIN schools s ON u.user_school_id = s.school_id
WHERE u.user_active = 1 AND u.g_is_teacher = 0;                             -- 157,425, 148,942
SELECT COUNT(*), SUM(p.school_id IS NULL), SUM(p.school_id <> pd.school_id)
FROM projects p JOIN project_data pd ON pd.project_id = p.project_id
WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NOT NULL;  -- 9,765, 3,484, 131
SELECT SUM(user_id_fb IS NOT NULL AND user_id_fb NOT IN ('', '0')), SUM(user_virtual_money > 0) FROM users;  -- 17,946, 1,090
SELECT COUNT(*) FROM user_sso WHERE provider = 'facebook';                  -- 18,922
SELECT COUNT(*) FROM (SELECT project_id FROM projects_stage WHERE stage_current = 1
                      GROUP BY project_id HAVING COUNT(*) > 1) x;           -- 3
SELECT COUNT(*), SUM(partner_id REGEXP '^[0-9]+$') FROM user_partners;      -- 538, 0 (varchar, not partners.id)

-- 5. Project metrics stored twice: JSON form cards and project_data
SELECT stage_id, course_id, COUNT(*) FROM project_course_card GROUP BY stage_id, course_id;
SELECT SUM(JSON_CONTAINS_PATH(card_data, 'one', '$.budget')), COUNT(*)
FROM project_course_card WHERE stage_id = 3 AND course_id = 1;              -- 37,880, 37,880

-- 6. Column usage over time: analysis/scripts/column_usage_sql.py generates the queries, results in
--    analysis/data/column_usage_results.csv, classification by analysis/scripts/column_usage.py.
--    project_data has no creation date of its own; its 15 metric columns are split by the creation date
--    of the project (old: before 2020, recent: from 2024). Result (row 'project_data' of the CSV):
--    n 39,436, old 12,886, recent 10,695; fill 'all,old,recent' per column in the order below:
--    11949,2993,3684; 7218,2219,2036; 11982,2587,3719; 19446,4280,6528; 13633,3017,4941; 4980,1135,1582;
--    18601,3969,6273; 25392,5370,9417; 4403,0,4361; 15993,3671,5563; 9855,2341,2834; 17648,3784,6015;
--    6787,1579,2095; 9204,1,9145; 3768,0,3733
--    Added in recent rows: project_jobs_count_execution, project_communication_channels_count_planning,
--    project_communication_channels_count.
SELECT 'project_data' AS t, 'date:projects.project_created_at' AS s,
       COUNT(*) AS n, SUM(o_) AS n_old, SUM(w_) AS n_new,
       CAST(CONCAT(SUM(f0),',',SUM(f0*o_),',',SUM(f0*w_),';',
           SUM(f1),',',SUM(f1*o_),',',SUM(f1*w_),';',
           SUM(f2),',',SUM(f2*o_),',',SUM(f2*w_),';',
           SUM(f3),',',SUM(f3*o_),',',SUM(f3*w_),';',
           SUM(f4),',',SUM(f4*o_),',',SUM(f4*w_),';',
           SUM(f5),',',SUM(f5*o_),',',SUM(f5*w_),';',
           SUM(f6),',',SUM(f6*o_),',',SUM(f6*w_),';',
           SUM(f7),',',SUM(f7*o_),',',SUM(f7*w_),';',
           SUM(f8),',',SUM(f8*o_),',',SUM(f8*w_),';',
           SUM(f9),',',SUM(f9*o_),',',SUM(f9*w_),';',
           SUM(f10),',',SUM(f10*o_),',',SUM(f10*w_),';',
           SUM(f11),',',SUM(f11*o_),',',SUM(f11*w_),';',
           SUM(f12),',',SUM(f12*o_),',',SUM(f12*w_),';',
           SUM(f13),',',SUM(f13*o_),',',SUM(f13*w_),';',
           SUM(f14),',',SUM(f14*o_),',',SUM(f14*w_)) AS CHAR(8000)) AS fill
FROM (
    SELECT IFNULL(x.`project_beneficiary` > '', 0) AS f0,
           IFNULL(x.`project_budget` > '', 0) AS f1,
           IFNULL(x.`project_communication_reach` > '', 0) AS f2,
           IFNULL(x.`project_beneficiary_planning` > '', 0) AS f3,
           IFNULL(x.`project_budget_planning` > '', 0) AS f4,
           IFNULL(x.`project_budget_other_sources` > '', 0) AS f5,
           IFNULL(x.`project_communication_reach_planning` > '', 0) AS f6,
           IFNULL(x.`project_jobs_count_planning` > '', 0) AS f7,
           IFNULL(x.`project_jobs_count_execution` > '', 0) AS f8,
           IFNULL(x.`project_partners_count_planning` > '', 0) AS f9,
           IFNULL(x.`project_partners_count_execution` > '', 0) AS f10,
           IFNULL(x.`project_media_articles_planning` > '', 0) AS f11,
           IFNULL(x.`project_media_articles_execution` > '', 0) AS f12,
           IFNULL(x.`project_communication_channels_count_planning` > '', 0) AS f13,
           IFNULL(x.`project_communication_channels_count` > '', 0) AS f14,
           IFNULL(p.project_created_at < '2020-01-01', 0) AS o_,
           IFNULL(p.project_created_at >= '2024-01-01', 0) AS w_
    FROM project_data x
    LEFT JOIN projects p ON p.project_id = x.project_id
) q;

-- Tables without rows since 2024, last written: landings 2020-12, reason_unsubscribe 2021-10,
--    payments 2017-09, alumn_info 2016-09, projects_members_points 2016-08, feedback 2017-12, email 2017-02,
--    invitations 2021-07, invitations_usage 2018-11; virtual_money_history 2020-05 (section 1).
-- The CSV covers all 56 tables with at least 1,000 rows and non-key columns; column_usage.py reports
--    357 columns in 46 active tables: 28 abandoned, 10 added, 6 never filled.

-- 7. projects.school_id vs project_data.school_id by creation year (projects of type 'project')
SELECT YEAR(p.project_created_at) AS y, COUNT(*) AS n,
       SUM(p.school_id IS NOT NULL AND p.school_id > 0) AS projects_school,
       SUM(d.school_id IS NOT NULL AND d.school_id > 0) AS data_school
FROM projects p LEFT JOIN project_data d ON d.project_id = p.project_id
WHERE p.project_type = 'project' GROUP BY YEAR(p.project_created_at) ORDER BY y;
-- 2014-2019: projects.school_id filled for 72 of 12,187 projects, project_data.school_id for 11,586;
-- 2020: 580 vs 2,712 of 2,750; from 2021: both filled for about 98-99%.
