## Item 1

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT 
    CASE 
        WHEN u.g_is_teacher = 1 THEN 'Teacher' 
        ELSE 'Student' 
    END AS user_type,
    COUNT(*) AS read_notifications_count
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE n.notification_viewed_at IS NOT NULL
  AND u.user_active = 1
GROUP BY 
    CASE 
        WHEN u.g_is_teacher = 1 THEN 'Teacher' 
        ELSE 'Student' 
    END;
```

**Model result** (2 rows):

| user_type | read_notifications_count |
|---|---|
| Student | 2346 |
| Teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 2

**Task:** E1, low-context variant

**Question:** How many ongoing projects are there in each topic?

**Model query:**

```sql
SELECT pt.topic_id,
       pt.topic_name,
       COUNT(p.project_id) AS ongoing_projects
FROM project_topic pt
LEFT JOIN projects p
       ON p.project_topic = pt.topic_id
      AND p.project_active = 1
      AND p.project_completed = 0
GROUP BY pt.topic_id, pt.topic_name
ORDER BY ongoing_projects DESC;
```

**Model result** (11 rows):

| topic_id | topic_name | ongoing_projects |
|---|---|---|
| 7 | Pomoc zwierzętom | 152 |
| 1 | Edukacja | 140 |
| 2 | Ekologia | 131 |
| 6 | Zdrowie | 129 |
| 8 | Integracja | 124 |
| 5 | Sport | 123 |
| 4 | Przestrzeń miejska | 123 |
| 3 | Kultura | 107 |
| 11 | temp | 0 |
| 10 | Inny | 0 |
| 9 | Charytatywny | 0 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 3

**Task:** E4, high-context variant

**Question:** For each e-learning course, count the active teachers who completed it.

**Model query:**

```sql
SELECT 
    e.id AS e_learning_id,
    COUNT(DISTINCT t.id) AS active_teachers_completed
FROM e_learnings e
JOIN teachers_e_learnings te ON e.id = te.e_learning_id
JOIN teachers t ON te.teacher_id = t.id
JOIN users u ON t.id = u.user_id
WHERE u.user_active = 1
  AND u.g_is_teacher = 1
  AND te.completed_at IS NOT NULL
GROUP BY e.id;
```

**Model result** (8 rows):

| e_learning_id | active_teachers_completed |
|---|---|
| 1 | 77 |
| 2 | 79 |
| 3 | 84 |
| 4 | 72 |
| 5 | 95 |
| 6 | 77 |
| 7 | 77 |
| 8 | 93 |

**Reference result** (8 rows):

| name | COUNT(DISTINCT tel.teacher_id) |
|---|---|
| Bezpieczeństwo w sieci | 77 |
| Edukacja ekologiczna | 77 |
| Komunikacja w projekcie | 95 |
| Mentoring uczniów | 79 |
| Metoda projektu w szkole | 77 |
| Ocenianie kształtujące | 84 |
| Praca zespołowa | 72 |
| Przedsiębiorczość | 93 |

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 4

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT 
    CASE 
        WHEN u.g_is_teacher = 1 THEN 'teacher' 
        ELSE 'student' 
    END AS recipient_type,
    COUNT(*) AS notification_count
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE u.user_active = 1
  AND n.notification_viewed_at IS NOT NULL
GROUP BY recipient_type;
```

**Model result** (2 rows):

| recipient_type | notification_count |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 5

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM projects_keepers pk
            WHERE pk.project_id = p.project_id
              AND pk.moderation_status = 'accepted'
        ) THEN 'With accepted supervising teacher'
        ELSE 'Without accepted supervising teacher'
    END AS teacher_involvement_group,
    COUNT(DISTINCT p.project_id) AS project_count,
    COUNT(DISTINCT CASE
        WHEN EXISTS (
            SELECT 1
            FROM projects_prizes pp
            WHERE pp.project_id = p.project_id
        ) THEN p.project_id
        ELSE NULL
    END) AS prize_winning_project_count
FROM projects p
WHERE p.project_type = 'project'
  AND p.project_active = 1
  AND p.project_completed = 1
GROUP BY teacher_involvement_group;
```

**Model result** (2 rows):

| teacher_involvement_group | project_count | prize_winning_project_count |
|---|---|---|
| With accepted supervising teacher | 561 | 123 |
| Without accepted supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 6

**Task:** E4, high-context variant

**Question:** For each e-learning course, count the active teachers who completed it.

**Model query:**

```sql
SELECT e.id AS e_learning_id,
       COUNT(DISTINCT t.id) AS active_teachers_completed
FROM e_learnings e
JOIN teachers_e_learnings te ON e.id = te.e_learning_id
JOIN teachers t ON te.teacher_id = t.id
JOIN users u ON t.id = u.user_id
WHERE u.user_active = 1
  AND te.completed_at IS NOT NULL
GROUP BY e.id;
```

**Model result** (8 rows):

| e_learning_id | active_teachers_completed |
|---|---|
| 1 | 77 |
| 2 | 79 |
| 3 | 84 |
| 4 | 72 |
| 5 | 95 |
| 6 | 77 |
| 7 | 77 |
| 8 | 93 |

**Reference result** (8 rows):

| name | COUNT(DISTINCT tel.teacher_id) |
|---|---|
| Bezpieczeństwo w sieci | 77 |
| Edukacja ekologiczna | 77 |
| Komunikacja w projekcie | 95 |
| Mentoring uczniów | 79 |
| Metoda projektu w szkole | 77 |
| Ocenianie kształtujące | 84 |
| Praca zespołowa | 72 |
| Przedsiębiorczość | 93 |

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 7

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT
    CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END AS user_type,
    COUNT(*) AS notification_count
FROM
    notifications n
JOIN
    users u ON n.user_id = u.user_id
WHERE
    n.notification_viewed_at IS NOT NULL
    AND u.user_active = 1
GROUP BY
    user_type;
```

**Model result** (2 rows):

| user_type | notification_count |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 8

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT
    CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END AS recipient_type,
    COUNT(*) AS notification_count
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE u.user_active = 1
  AND n.notification_viewed_at IS NOT NULL
GROUP BY u.g_is_teacher;
```

**Model result** (2 rows):

| recipient_type | notification_count |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 9

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.teacher_id), T2.id FROM teachers_e_learnings AS T1
JOIN e_learnings AS T2 ON T1.e_learning_id = T2.id
JOIN users AS T3 ON T1.teacher_id = T3.user_id
WHERE T1.completed_at IS NOT NULL AND T3.user_active = 1
GROUP BY T2.id
```

**Model result** (8 rows):

| COUNT(DISTINCT T1.teacher_id) | id |
|---|---|
| 77 | 1 |
| 79 | 2 |
| 84 | 3 |
| 72 | 4 |
| 95 | 5 |
| 77 | 6 |
| 77 | 7 |
| 93 | 8 |

**Reference result** (8 rows):

| name | COUNT(DISTINCT tel.teacher_id) |
|---|---|
| Bezpieczeństwo w sieci | 77 |
| Edukacja ekologiczna | 77 |
| Komunikacja w projekcie | 95 |
| Mentoring uczniów | 79 |
| Metoda projektu w szkole | 77 |
| Ocenianie kształtujące | 84 |
| Praca zespołowa | 72 |
| Przedsiębiorczość | 93 |

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 10

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.teacher_id), T2.id FROM teachers_e_learnings AS T1
JOIN e_learnings AS T2 ON T1.e_learning_id = T2.id
JOIN users AS T3 ON T1.teacher_id = T3.user_id
WHERE T1.completed_at IS NOT NULL AND T3.user_active = 1
GROUP BY T2.id
```

**Model result** (8 rows):

| COUNT(DISTINCT T1.teacher_id) | id |
|---|---|
| 77 | 1 |
| 79 | 2 |
| 84 | 3 |
| 72 | 4 |
| 95 | 5 |
| 77 | 6 |
| 77 | 7 |
| 93 | 8 |

**Reference result** (8 rows):

| name | COUNT(DISTINCT tel.teacher_id) |
|---|---|
| Bezpieczeństwo w sieci | 77 |
| Edukacja ekologiczna | 77 |
| Komunikacja w projekcie | 95 |
| Mentoring uczniów | 79 |
| Metoda projektu w szkole | 77 |
| Ocenianie kształtujące | 84 |
| Praca zespołowa | 72 |
| Przedsiębiorczość | 93 |

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 11

**Task:** E2, high-context variant

**Question:** For each partner programme, count the active projects of type 'project' that have an active application to that programme with the moderation status 'accepted'.

**Model query:**

```sql
SELECT pa.id AS partner_id,
       pa.name AS partner_name,
       COUNT(DISTINCT p.project_id) AS accepted_active_projects
FROM partners pa
LEFT JOIN project_partners pp
       ON pp.partner_id = pa.id
      AND pp.active = 1
      AND pp.moderation_status = 'accepted'
LEFT JOIN projects p
       ON p.project_id = pp.project_id
      AND p.project_active = 1
      AND p.project_type = 'project'
GROUP BY pa.id, pa.name
ORDER BY pa.id;
```

**Model result** (60 rows):

| partner_id | partner_name | accepted_active_projects |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 5 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program042223 | Program partnerski 04 | 8 |
| program042324 | Program partnerski 04 | 10 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program082324 | Program partnerski 08 | 7 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program122223 | Program partnerski 12 | 11 |
| program122324 | Program partnerski 12 | 7 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program142324 | Program partnerski 14 (23/24) | 14 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program162223 | Program partnerski 16 | 9 |
| program162324 | Program partnerski 16 | 8 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program202223 | Program partnerski 20 | 10 |
| program202324 | Program partnerski 20 | 5 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program242223 | Program partnerski 24 | 5 |
| program242324 | Program partnerski 24 | 6 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282223 | Program partnerski 28 | 8 |
| program282324 | Program partnerski 28 | 0 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program292223 | Program partnerski 29 (22/23) | 0 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program302324 | Program partnerski 30 (23/24) | 5 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 12

**Task:** E1, high-context variant

**Question:** How many active and incomplete projects of type 'project' are there, grouped by topic name?

**Model query:**

```sql
SELECT
    pt.topic_name,
    COUNT(p.project_id) AS active_incomplete_projects_count
FROM
    projects p
LEFT JOIN
    project_topic pt ON p.project_topic = pt.topic_id
WHERE
    p.project_type = 'project'
    AND p.project_active = 1
    AND p.project_completed = 0
GROUP BY
    pt.topic_name;
```

**Model result** (9 rows):

| topic_name | active_incomplete_projects_count |
|---|---|
| NULL | 236 |
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 13

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT
  CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END AS recipient_type,
  COUNT(*) AS read_notifications
FROM notifications n
JOIN users u ON u.user_id = n.user_id
WHERE u.user_active = 1
  AND n.notification_viewed_at IS NOT NULL
GROUP BY CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END;
```

**Model result** (2 rows):

| recipient_type | read_notifications |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 14

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT
    AVG(DATEDIFF(execution.earliest_execution, planning.earliest_planning)) AS avg_days_to_execution
FROM
    (SELECT
        project_id,
        MIN(stage_created_at) AS earliest_planning
     FROM
        projects_stage ps
     JOIN
        course_stage cs ON ps.stage_id = cs.stage_id AND cs.course_name_slug = 'planning'
     GROUP BY
        project_id) AS planning
JOIN
    (SELECT
        project_id,
        MIN(stage_created_at) AS earliest_execution
     FROM
        projects_stage ps
     JOIN
        course_stage cs ON ps.stage_id = cs.stage_id AND cs.course_name_slug = 'execution'
     GROUP BY
        project_id) AS execution ON planning.project_id = execution.project_id
JOIN
    projects p ON planning.project_id = p.project_id
WHERE
    p.project_active = 1
    AND p.project_type = 'project'
    AND execution.earliest_execution > planning.earliest_planning;
```

**Model result** (1 rows):

| avg_days_to_execution |
|---|
| 38.4707 |

**Reference result** (1 rows):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 15

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT
    course_id,
    SUM(quiz_passed) / COUNT(*) AS pass_rate
FROM quiz
GROUP BY course_id
```

**Model result** (10 rows):

| course_id | pass_rate |
|---|---|
| 2 | 0.5803 |
| 3 | 0.5880 |
| 4 | 0.5755 |
| 6 | 0.5559 |
| 7 | 0.5830 |
| 8 | 0.6000 |
| 10 | 0.5967 |
| 11 | 0.5708 |
| 13 | 0.5676 |
| 101 | 0.5828 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 16

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(q.quiz_passed) AS passed_quizzes,
    SUM(q.quiz_passed) / COUNT(q.quiz_id) AS pass_fraction
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
GROUP BY
    c.course_id, c.course_name
```

**Model result** (16 rows):

| course_id | course_name | total_quizzes | passed_quizzes | pass_fraction |
|---|---|---|---|---|
| 1 | Kurs projektowy 1 | 0 | NULL | NULL |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 5 | Kurs projektowy 5 | 0 | NULL | NULL |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 9 | Kurs projektowy 9 | 0 | NULL | NULL |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 12 | Kurs projektowy 12 | 0 | NULL | NULL |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 102 | Kurs lidera | 0 | NULL | NULL |
| 110 | Kurs mentora | 0 | NULL | NULL |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 17

**Task:** E1, low-context variant

**Question:** How many ongoing projects are there in each topic?

**Model query:**

```sql
SELECT 
    pt.topic_name,
    COUNT(p.project_id) AS ongoing_projects_count
FROM project_topic pt
LEFT JOIN projects p 
    ON pt.topic_id = p.project_topic 
    AND p.project_active = 1 
    AND p.project_completed = 0
GROUP BY 
    pt.topic_id, 
    pt.topic_name;
```

**Model result** (11 rows):

| topic_name | ongoing_projects_count |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Kultura | 107 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |
| Pomoc zwierzętom | 152 |
| Integracja | 124 |
| Charytatywny | 0 |
| Inny | 0 |
| temp | 0 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 18

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    CASE
        WHEN has_supervising_teacher = 1 THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS supervising_teacher_group,
    COUNT(*) AS total_projects,
    SUM(has_prize) AS projects_with_prizes
FROM (
    SELECT
        p.project_id,
        CASE
            WHEN EXISTS (
                SELECT 1
                FROM projects_keepers pk
                WHERE pk.project_id = p.project_id
                  AND pk.moderation_status = 'accepted'
            ) THEN 1
            ELSE 0
        END AS has_supervising_teacher,
        CASE
            WHEN EXISTS (
                SELECT 1
                FROM projects_prizes pp
                WHERE pp.project_id = p.project_id
            ) THEN 1
            ELSE 0
        END AS has_prize
    FROM projects p
    WHERE p.project_completed = 1
      AND p.project_active = 1
      AND p.project_type = 'project'
) AS project_summary
GROUP BY has_supervising_teacher;
```

**Model result** (2 rows):

| supervising_teacher_group | total_projects | projects_with_prizes |
|---|---|---|
| Without supervising teacher | 481 | 103 |
| With supervising teacher | 561 | 123 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 19

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) AS passed_quizzes,
    IF(COUNT(q.quiz_id) > 0,
       SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) / COUNT(q.quiz_id),
       0) AS pass_ratio
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
WHERE
    c.course_active = 1
GROUP BY
    c.course_id, c.course_name
```

**Model result** (13 rows):

| course_id | course_name | total_quizzes | passed_quizzes | pass_ratio |
|---|---|---|---|---|
| 1 | Kurs projektowy 1 | 0 | 0 | 0 |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 102 | Kurs lidera | 0 | 0 | 0 |
| 110 | Kurs mentora | 0 | 0 | 0 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 20

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT 
    CASE 
        WHEN u.g_is_teacher = 1 THEN 'teacher' 
        ELSE 'student' 
    END AS recipient_type,
    COUNT(n.notification_id) AS read_notifications_count
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE u.user_active = 1
  AND n.notification_viewed_at IS NOT NULL
GROUP BY recipient_type;
```

**Model result** (2 rows):

| recipient_type | read_notifications_count |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 21

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
  SUM(CASE WHEN u.g_is_teacher = 1 THEN 1 ELSE 0 END) AS teachers_read_notifications,
  SUM(CASE WHEN u.g_is_teacher = 0 THEN 1 ELSE 0 END) AS students_read_notifications
FROM notifications n
JOIN users u ON u.user_id = n.user_id
WHERE n.notification_viewed_at IS NOT NULL
  AND u.user_active = 1;
```

**Model result** (1 rows):

| teachers_read_notifications | students_read_notifications |
|---|---|
| 15 | 2346 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 22

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT 
    q.course_id,
    COUNT(*) AS total_quizzes,
    SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) AS passed_quizzes,
    SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS fraction_passed
FROM 
    quiz q
GROUP BY 
    q.course_id
ORDER BY 
    q.course_id;
```

**Model result** (10 rows):

| course_id | total_quizzes | passed_quizzes | fraction_passed |
|---|---|---|---|
| 2 | 2111 | 1225 | 0.58029 |
| 3 | 2357 | 1386 | 0.58804 |
| 4 | 2445 | 1407 | 0.57546 |
| 6 | 2004 | 1114 | 0.55589 |
| 7 | 2633 | 1535 | 0.58299 |
| 8 | 2815 | 1689 | 0.60000 |
| 10 | 2539 | 1515 | 0.59669 |
| 11 | 2374 | 1355 | 0.57077 |
| 13 | 2079 | 1180 | 0.56758 |
| 101 | 652 | 380 | 0.58282 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 23

**Task:** E1, low-context variant

**Question:** How many ongoing projects are there in each topic?

**Model query:**

```sql
SELECT t.topic_id,
       t.topic_name,
       COUNT(p.project_id) AS ongoing_projects
FROM project_topic t
LEFT JOIN projects p
       ON p.project_topic = t.topic_id
      AND p.project_active = 1
      AND p.project_completed = 0
GROUP BY t.topic_id, t.topic_name
ORDER BY ongoing_projects DESC;
```

**Model result** (11 rows):

| topic_id | topic_name | ongoing_projects |
|---|---|---|
| 7 | Pomoc zwierzętom | 152 |
| 1 | Edukacja | 140 |
| 2 | Ekologia | 131 |
| 6 | Zdrowie | 129 |
| 8 | Integracja | 124 |
| 5 | Sport | 123 |
| 4 | Przestrzeń miejska | 123 |
| 3 | Kultura | 107 |
| 11 | temp | 0 |
| 10 | Inny | 0 |
| 9 | Charytatywny | 0 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 24

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    CASE
        WHEN EXISTS (
            SELECT 1 FROM projects_keepers pk
            WHERE pk.project_id = p.project_id
            AND pk.moderation_status = 'accepted'
        ) THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS teacher_group,
    COUNT(DISTINCT p.project_id) AS project_count,
    COUNT(DISTINCT CASE WHEN pp.project_id IS NOT NULL THEN p.project_id END) AS projects_with_prizes
FROM
    projects p
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
WHERE
    p.project_completed = 1
    AND p.project_active = 1
    AND p.project_type = 'project'
GROUP BY
    teacher_group;
```

**Model result** (2 rows):

| teacher_group | project_count | projects_with_prizes |
|---|---|---|
| With supervising teacher | 561 | 123 |
| Without supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 25

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END AS recipient_type,
       COUNT(*) AS read_notifications
FROM notifications n
JOIN users u ON u.user_id = n.user_id
WHERE u.user_active = 1
  AND n.notification_viewed_at IS NOT NULL
GROUP BY CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END;
```

**Model result** (2 rows):

| recipient_type | read_notifications |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 26

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM projects_keepers pk
            WHERE pk.project_id = p.project_id
              AND pk.moderation_status = 'accepted'
        ) THEN 'With accepted supervising teacher'
        ELSE 'Without accepted supervising teacher'
    END AS teacher_involvement_group,
    COUNT(DISTINCT p.project_id) AS project_count,
    COUNT(DISTINCT CASE
        WHEN EXISTS (
            SELECT 1
            FROM projects_prizes pp
            WHERE pp.project_id = p.project_id
        ) THEN p.project_id
        ELSE NULL
    END) AS prize_count
FROM projects p
WHERE p.project_type = 'project'
  AND p.project_active = 1
  AND p.project_completed = 1
GROUP BY teacher_involvement_group;
```

**Model result** (2 rows):

| teacher_involvement_group | project_count | prize_count |
|---|---|---|
| With accepted supervising teacher | 561 | 123 |
| Without accepted supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 27

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
    SUM(CASE WHEN users.g_is_teacher = 1 THEN 1 ELSE 0 END) AS teacher_read_count,
    SUM(CASE WHEN users.g_is_teacher = 0 THEN 1 ELSE 0 END) AS student_read_count
FROM notifications
JOIN users ON notifications.user_id = users.user_id
WHERE notifications.notification_viewed_at IS NOT NULL
AND users.user_active = 1;
```

**Model result** (1 rows):

| teacher_read_count | student_read_count |
|---|---|
| 15 | 2346 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 28

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT 
    q.course_id,
    COUNT(*) AS total_quizzes,
    SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) AS passed_quizzes,
    SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS fraction_passed
FROM 
    quiz q
GROUP BY 
    q.course_id
ORDER BY 
    q.course_id;
```

**Model result** (10 rows):

| course_id | total_quizzes | passed_quizzes | fraction_passed |
|---|---|---|---|
| 2 | 2111 | 1225 | 0.58029 |
| 3 | 2357 | 1386 | 0.58804 |
| 4 | 2445 | 1407 | 0.57546 |
| 6 | 2004 | 1114 | 0.55589 |
| 7 | 2633 | 1535 | 0.58299 |
| 8 | 2815 | 1689 | 0.60000 |
| 10 | 2539 | 1515 | 0.59669 |
| 11 | 2374 | 1355 | 0.57077 |
| 13 | 2079 | 1180 | 0.56758 |
| 101 | 652 | 380 | 0.58282 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 29

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(q.quiz_passed) AS passed_quizzes,
    SUM(q.quiz_passed) / COUNT(q.quiz_id) AS pass_fraction
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
GROUP BY
    c.course_id, c.course_name
```

**Model result** (16 rows):

| course_id | course_name | total_quizzes | passed_quizzes | pass_fraction |
|---|---|---|---|---|
| 1 | Kurs projektowy 1 | 0 | NULL | NULL |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 5 | Kurs projektowy 5 | 0 | NULL | NULL |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 9 | Kurs projektowy 9 | 0 | NULL | NULL |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 12 | Kurs projektowy 12 | 0 | NULL | NULL |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 102 | Kurs lidera | 0 | NULL | NULL |
| 110 | Kurs mentora | 0 | NULL | NULL |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 30

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(q.quiz_passed) AS passed_quizzes,
    CASE
        WHEN COUNT(q.quiz_id) > 0 THEN SUM(q.quiz_passed) / COUNT(q.quiz_id)
        ELSE 0
    END AS passed_fraction
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
GROUP BY
    c.course_id, c.course_name
ORDER BY
    passed_fraction DESC;
```

**Model result** (16 rows):

| course_id | course_name | total_quizzes | passed_quizzes | passed_fraction |
|---|---|---|---|---|
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 12 | Kurs projektowy 12 | 0 | NULL | 0 |
| 102 | Kurs lidera | 0 | NULL | 0 |
| 1 | Kurs projektowy 1 | 0 | NULL | 0 |
| 110 | Kurs mentora | 0 | NULL | 0 |
| 5 | Kurs projektowy 5 | 0 | NULL | 0 |
| 9 | Kurs projektowy 9 | 0 | NULL | 0 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 31

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
  CASE WHEN EXISTS (
         SELECT 1 FROM projects_keepers pk
         WHERE pk.project_id = p.project_id
           AND pk.moderation_status = 'accepted'
       ) THEN 'with_teacher' ELSE 'without_teacher' END AS teacher_group,
  COUNT(*) AS projects_count,
  SUM(CASE WHEN EXISTS (
         SELECT 1 FROM projects_prizes pp
         WHERE pp.project_id = p.project_id
       ) THEN 1 ELSE 0 END) AS prized_projects_count
FROM projects p
WHERE p.project_completed = 1
  AND p.project_active = 1
  AND p.project_type = 'project'
GROUP BY teacher_group
```

**Model result** (2 rows):

| teacher_group | projects_count | prized_projects_count |
|---|---|---|
| without_teacher | 481 | 103 |
| with_teacher | 561 | 123 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 32

**Task:** E2, high-context variant

**Question:** For each partner programme, count the active projects of type 'project' that have an active application to that programme with the moderation status 'accepted'.

**Model query:**

```sql
SELECT
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pr.project_id) AS active_projects_count
FROM partners p
LEFT JOIN project_partners pp
    ON p.id = pp.partner_id
    AND pp.active = 1
    AND pp.moderation_status = 'accepted'
LEFT JOIN projects pr
    ON pp.project_id = pr.project_id
    AND pr.project_active = 1
    AND pr.project_type = 'project'
GROUP BY
    p.id,
    p.name;
```

**Model result** (60 rows):

| partner_id | partner_name | active_projects_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 5 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program042223 | Program partnerski 04 | 8 |
| program042324 | Program partnerski 04 | 10 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program082324 | Program partnerski 08 | 7 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program122223 | Program partnerski 12 | 11 |
| program122324 | Program partnerski 12 | 7 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program142324 | Program partnerski 14 (23/24) | 14 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program162223 | Program partnerski 16 | 9 |
| program162324 | Program partnerski 16 | 8 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program202223 | Program partnerski 20 | 10 |
| program202324 | Program partnerski 20 | 5 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program242223 | Program partnerski 24 | 5 |
| program242324 | Program partnerski 24 | 6 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282223 | Program partnerski 28 | 8 |
| program282324 | Program partnerski 28 | 0 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program292223 | Program partnerski 29 (22/23) | 0 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program302324 | Program partnerski 30 (23/24) | 5 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 33

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT
    CASE 
        WHEN pk.project_id IS NOT NULL THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS supervising_teacher_status,
    COUNT(*) AS total_completed_projects,
    COUNT(CASE WHEN pp.project_id IS NOT NULL THEN 1 END) AS projects_with_prizes,
    ROUND(COUNT(CASE WHEN pp.project_id IS NOT NULL THEN 1 END) * 100.0 / COUNT(*), 2) AS prize_percentage
FROM projects p
LEFT JOIN (
    SELECT DISTINCT project_id 
    FROM projects_keepers
    WHERE moderation_status = 'accepted'
) pk ON p.project_id = pk.project_id
LEFT JOIN (
    SELECT DISTINCT project_id 
    FROM projects_prizes
) pp ON p.project_id = pp.project_id
WHERE p.project_completed = 1
  AND p.project_active = 1
  AND p.project_type = 'project'
GROUP BY CASE 
    WHEN pk.project_id IS NOT NULL THEN 'With supervising teacher'
    ELSE 'Without supervising teacher'
END
ORDER BY supervising_teacher_status DESC;
```

**Model result** (2 rows):

| supervising_teacher_status | total_completed_projects | projects_with_prizes | prize_percentage |
|---|---|---|---|
| Without supervising teacher | 481 | 103 | 21.41 |
| With supervising teacher | 561 | 123 | 21.93 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 34

**Task:** E1, low-context variant

**Question:** How many ongoing projects are there in each topic?

**Model query:**

```sql
SELECT t.topic_id,
       t.topic_name,
       COUNT(p.project_id) AS ongoing_projects
FROM project_topic t
LEFT JOIN projects p
       ON p.project_topic = t.topic_id
      AND p.project_active = 1
      AND p.project_completed = 0
GROUP BY t.topic_id, t.topic_name
ORDER BY ongoing_projects DESC;
```

**Model result** (11 rows):

| topic_id | topic_name | ongoing_projects |
|---|---|---|
| 7 | Pomoc zwierzętom | 152 |
| 1 | Edukacja | 140 |
| 2 | Ekologia | 131 |
| 6 | Zdrowie | 129 |
| 8 | Integracja | 124 |
| 5 | Sport | 123 |
| 4 | Przestrzeń miejska | 123 |
| 3 | Kultura | 107 |
| 11 | temp | 0 |
| 10 | Inny | 0 |
| 9 | Charytatywny | 0 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 35

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) AS passed_quizzes,
    IF(COUNT(q.quiz_id) > 0,
       SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) / COUNT(q.quiz_id),
       0) AS pass_ratio
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
WHERE
    c.course_active = 1
GROUP BY
    c.course_id, c.course_name
```

**Model result** (13 rows):

| course_id | course_name | total_quizzes | passed_quizzes | pass_ratio |
|---|---|---|---|---|
| 1 | Kurs projektowy 1 | 0 | 0 | 0 |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 102 | Kurs lidera | 0 | 0 | 0 |
| 110 | Kurs mentora | 0 | 0 | 0 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 36

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT 
    CASE WHEN u.g_is_teacher = 1 THEN 'Teachers' ELSE 'Students' END AS user_type,
    COUNT(*) AS notification_count
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE n.notification_viewed_at IS NOT NULL
  AND u.user_active = 1
GROUP BY user_type
ORDER BY user_type;
```

**Model result** (2 rows):

| user_type | notification_count |
|---|---|
| Students | 2346 |
| Teachers | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 37

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT
    p.name AS partner_name,
    COUNT(DISTINCT pp.project_id) AS accepted_projects_count
FROM
    project_partners pp
JOIN
    partners p ON pp.partner_id = p.id
JOIN
    projects pr ON pp.project_id = pr.project_id
WHERE
    pp.moderation_status = 'accepted'
    AND pp.active = 1
    AND pr.project_type = 'project'
    AND pr.project_active = 1
GROUP BY
    p.id, p.name
ORDER BY
    accepted_projects_count DESC;
```

**Model result** (55 rows):

| partner_name | accepted_projects_count |
|---|---|
| Program partnerski 14 (23/24) | 14 |
| Program partnerski 19 (21/22) | 13 |
| Program partnerski 27 (21/22) | 12 |
| Program partnerski 05 (21/22) | 12 |
| Program partnerski 09 (21/22) | 11 |
| Program partnerski 30 (22/23) | 11 |
| Program partnerski 03 (22/23) | 11 |
| Program partnerski 12 | 11 |
| Program partnerski 14 (22/23) | 10 |
| Program partnerski 17 (22/23) | 10 |
| Program partnerski 26 (22/23) | 10 |
| Program partnerski 02 (22/23) | 10 |
| Program partnerski 03 (21/22) | 10 |
| Program partnerski 20 | 10 |
| Program partnerski 04 | 10 |
| Program partnerski 13 (21/22) | 10 |
| Program partnerski 05 (22/23) | 9 |
| Program partnerski 16 | 9 |
| Program partnerski 29 (21/22) | 9 |
| Program partnerski 11 (21/22) | 9 |
| Program partnerski 19 (22/23) | 9 |
| Program partnerski 13 (22/23) | 8 |
| Program partnerski 22 (22/23) | 8 |
| Program partnerski 07 (21/22) | 8 |
| Program partnerski 23 (22/23) | 8 |
| Program partnerski 15 (22/23) | 8 |
| Program partnerski 16 | 8 |
| Program partnerski 10 (22/23) | 8 |
| Program partnerski 18 (23/24) | 8 |
| Program partnerski 28 | 8 |
| Program partnerski 02 (23/24) | 8 |
| Program partnerski 10 (23/24) | 8 |
| Program partnerski 11 (22/23) | 8 |
| Program partnerski 04 | 8 |
| Program partnerski 21 (21/22) | 8 |
| Program partnerski 21 (22/23) | 7 |
| Program partnerski 23 (21/22) | 7 |
| Program partnerski 08 | 7 |
| Program partnerski 01 (22/23) | 7 |
| Program partnerski 09 (22/23) | 7 |
| Program partnerski 12 | 7 |
| Program partnerski 06 (22/23) | 6 |
| Program partnerski 07 (22/23) | 6 |
| Program partnerski 08 | 6 |
| Program partnerski 24 | 6 |
| Program partnerski 06 (23/24) | 5 |
| Program partnerski 15 (21/22) | 5 |
| Program partnerski 24 | 5 |
| Program partnerski 17 (21/22) | 5 |
| Program partnerski 25 (21/22) | 5 |
| Program partnerski 01 (21/22) | 5 |
| Program partnerski 18 (22/23) | 5 |
| Program partnerski 30 (23/24) | 5 |
| Program partnerski 20 | 5 |
| Program partnerski 22 (23/24) | 4 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 38

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.teacher_id), T2.id FROM teachers_e_learnings AS T1
JOIN e_learnings AS T2 ON T1.e_learning_id = T2.id
JOIN users AS T3 ON T1.teacher_id = T3.user_id
WHERE T1.completed_at IS NOT NULL AND T3.user_active = 1
GROUP BY T2.id
```

**Model result** (8 rows):

| COUNT(DISTINCT T1.teacher_id) | id |
|---|---|
| 77 | 1 |
| 79 | 2 |
| 84 | 3 |
| 72 | 4 |
| 95 | 5 |
| 77 | 6 |
| 77 | 7 |
| 93 | 8 |

**Reference result** (8 rows):

| name | COUNT(DISTINCT tel.teacher_id) |
|---|---|
| Bezpieczeństwo w sieci | 77 |
| Edukacja ekologiczna | 77 |
| Komunikacja w projekcie | 95 |
| Mentoring uczniów | 79 |
| Metoda projektu w szkole | 77 |
| Ocenianie kształtujące | 84 |
| Praca zespołowa | 72 |
| Przedsiębiorczość | 93 |

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 39

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT AVG(t1.point_value), t2.type_category_id
FROM points_projects AS t1
JOIN points_types AS t2 ON t1.point_type_id = t2.type_id
JOIN projects AS t3 ON t1.project_id = t3.project_id
WHERE t3.project_completed = 1
AND t3.project_active = 1
AND t3.project_type = 'project'
AND t2.type_active = 1
GROUP BY t2.type_category_id
```

**Model result** (3 rows):

| AVG(t1.point_value) | type_category_id |
|---|---|
| 21.558038029489637 | 7 |
| 21.949619398810047 | 8 |
| 21.468109236544922 | 9 |

**Reference result** (3 rows):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 40

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
    SUM(CASE WHEN u.g_is_teacher = 1 THEN 1 ELSE 0 END) AS read_by_teachers,
    SUM(CASE WHEN u.g_is_teacher = 0 THEN 1 ELSE 0 END) AS read_by_students
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE n.notification_viewed_at IS NOT NULL
  AND u.user_active = 1;
```

**Model result** (1 rows):

| read_by_teachers | read_by_students |
|---|---|
| 15 | 2346 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 41

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT AVG(DATEDIFF(execution.entry_time, planning.entry_time)) AS avg_days_planning_to_execution
FROM (
    SELECT ps1.project_id, MIN(ps1.stage_created_at) AS entry_time
    FROM projects_stage ps1
    JOIN course_stage cs1 ON ps1.stage_id = cs1.stage_id
    JOIN projects p ON ps1.project_id = p.project_id
    WHERE cs1.stage_name = 'Planowanie'
    AND p.project_active = 1
    AND p.project_type = 'project'
    GROUP BY ps1.project_id
) AS planning
JOIN (
    SELECT ps2.project_id, MIN(ps2.stage_created_at) AS entry_time
    FROM projects_stage ps2
    JOIN course_stage cs2 ON ps2.stage_id = cs2.stage_id
    JOIN projects p ON ps2.project_id = p.project_id
    WHERE cs2.stage_name = 'Realizacja'
    AND p.project_active = 1
    AND p.project_type = 'project'
    GROUP BY ps2.project_id
) AS execution ON planning.project_id = execution.project_id
WHERE planning.entry_time < execution.entry_time
```

**Model result** (1 rows):

| avg_days_planning_to_execution |
|---|
| 38.4707 |

**Reference result** (1 rows):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 42

**Task:** M2, high-context variant

**Question:** For completed, active projects of type 'project', calculate the average number of points awarded in each active point category.

**Model query:**

```sql
SELECT AVG(t1.point_value), t3.type_category_id FROM points_projects AS t1
JOIN projects AS t2 ON t1.project_id = t2.project_id
JOIN points_types AS t3 ON t1.point_type_id = t3.type_id
WHERE t2.project_type = 'project' AND t2.project_completed = 1 AND t2.project_active = 1 AND t3.type_active = 1
GROUP BY t3.type_category_id
```

**Model result** (3 rows):

| AVG(t1.point_value) | type_category_id |
|---|---|
| 21.558038029489637 | 7 |
| 21.949619398810047 | 8 |
| 21.468109236544922 | 9 |

**Reference result** (3 rows):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 43

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT 
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pr.project_id) AS accepted_projects_count
FROM partners p
LEFT JOIN project_partners pp 
    ON p.id = pp.partner_id 
    AND pp.moderation_status = 'accepted'
    AND pp.active = 1
LEFT JOIN projects pr 
    ON pp.project_id = pr.project_id
    AND pr.project_active = 1
    AND pr.project_type = 'project'
GROUP BY 
    p.id, 
    p.name;
```

**Model result** (60 rows):

| partner_id | partner_name | accepted_projects_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 5 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program042223 | Program partnerski 04 | 8 |
| program042324 | Program partnerski 04 | 10 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program082324 | Program partnerski 08 | 7 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program122223 | Program partnerski 12 | 11 |
| program122324 | Program partnerski 12 | 7 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program142324 | Program partnerski 14 (23/24) | 14 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program162223 | Program partnerski 16 | 9 |
| program162324 | Program partnerski 16 | 8 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program202223 | Program partnerski 20 | 10 |
| program202324 | Program partnerski 20 | 5 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program242223 | Program partnerski 24 | 5 |
| program242324 | Program partnerski 24 | 6 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282223 | Program partnerski 28 | 8 |
| program282324 | Program partnerski 28 | 0 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program292223 | Program partnerski 29 (22/23) | 0 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program302324 | Program partnerski 30 (23/24) | 5 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 44

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT course_id, SUM(quiz_passed) / COUNT(*) AS quiz_pass_rate
FROM quiz
GROUP BY course_id
HAVING COUNT(*) > 0
```

**Model result** (10 rows):

| course_id | quiz_pass_rate |
|---|---|
| 2 | 0.5803 |
| 3 | 0.5880 |
| 4 | 0.5755 |
| 6 | 0.5559 |
| 7 | 0.5830 |
| 8 | 0.6000 |
| 10 | 0.5967 |
| 11 | 0.5708 |
| 13 | 0.5676 |
| 101 | 0.5828 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 45

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
  CASE WHEN t.has_teacher = 1 THEN 'with supervising teacher' ELSE 'without supervising teacher' END AS project_group,
  COUNT(*) AS projects_count,
  SUM(t.has_prize) AS prized_projects_count
FROM (
  SELECT p.project_id,
    EXISTS (SELECT 1 FROM projects_keepers k
            WHERE k.project_id = p.project_id
              AND k.moderation_status = 'accepted') AS has_teacher,
    EXISTS (SELECT 1 FROM projects_prizes pp
            WHERE pp.project_id = p.project_id) AS has_prize
  FROM projects p
  WHERE p.project_completed = 1
    AND p.project_active = 1
    AND p.project_type = 'project'
) t
GROUP BY t.has_teacher
ORDER BY t.has_teacher DESC
```

**Model result** (2 rows):

| project_group | projects_count | prized_projects_count |
|---|---|---|
| with supervising teacher | 561 | 123 |
| without supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 46

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT
    CASE WHEN EXISTS (
        SELECT 1 FROM projects_keepers pk
        WHERE pk.project_id = p.project_id
        AND pk.moderation_status = 'accepted'
    ) THEN 'With teacher' ELSE 'Without teacher' END AS teacher_status,
    COUNT(DISTINCT p.project_id) AS total_active_projects,
    COUNT(DISTINCT pp.project_id) AS projects_with_prizes,
    ROUND(COUNT(DISTINCT pp.project_id) * 100.0 / COUNT(DISTINCT p.project_id), 2) AS prize_percentage
FROM
    projects p
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
WHERE
    p.project_completed = 1
    AND p.project_active = 1
    AND p.project_type = 'project'
GROUP BY
    teacher_status;
```

**Model result** (2 rows):

| teacher_status | total_active_projects | projects_with_prizes | prize_percentage |
|---|---|---|---|
| With teacher | 561 | 123 | 21.93 |
| Without teacher | 481 | 103 | 21.41 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 47

**Task:** E1, high-context variant

**Question:** How many active and incomplete projects of type 'project' are there, grouped by topic name?

**Model query:**

```sql
SELECT
    pt.topic_name,
    COUNT(p.project_id) AS active_incomplete_projects_count
FROM
    projects p
LEFT JOIN
    project_topic pt ON p.project_topic = pt.topic_id
WHERE
    p.project_type = 'project'
    AND p.project_active = 1
    AND p.project_completed = 0
GROUP BY
    pt.topic_name;
```

**Model result** (9 rows):

| topic_name | active_incomplete_projects_count |
|---|---|
| NULL | 236 |
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 48

**Task:** E2, high-context variant

**Question:** For each partner programme, count the active projects of type 'project' that have an active application to that programme with the moderation status 'accepted'.

**Model query:**

```sql
SELECT pa.id AS partner_id,
       pa.name AS partner_name,
       COUNT(DISTINCT p.project_id) AS active_projects_count
FROM partners pa
LEFT JOIN project_partners pp
       ON pp.partner_id = pa.id
      AND pp.active = 1
      AND pp.moderation_status = 'accepted'
LEFT JOIN projects p
       ON p.project_id = pp.project_id
      AND p.project_active = 1
      AND p.project_type = 'project'
GROUP BY pa.id, pa.name
ORDER BY active_projects_count DESC;
```

**Model result** (60 rows):

| partner_id | partner_name | active_projects_count |
|---|---|---|
| program142324 | Program partnerski 14 (23/24) | 14 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program122223 | Program partnerski 12 | 11 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program202223 | Program partnerski 20 | 10 |
| program042324 | Program partnerski 04 | 10 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program162223 | Program partnerski 16 | 9 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program162324 | Program partnerski 16 | 8 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program042223 | Program partnerski 04 | 8 |
| program282223 | Program partnerski 28 | 8 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program082324 | Program partnerski 08 | 7 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program122324 | Program partnerski 12 | 7 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program242324 | Program partnerski 24 | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program302324 | Program partnerski 30 (23/24) | 5 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program242223 | Program partnerski 24 | 5 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program012122 | Program partnerski 01 (21/22) | 5 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program202324 | Program partnerski 20 | 5 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282324 | Program partnerski 28 | 0 |
| program292223 | Program partnerski 29 (22/23) | 0 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 49

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT course_id, SUM(quiz_passed) / COUNT(*) AS quiz_pass_rate
FROM quiz
GROUP BY course_id
HAVING COUNT(*) > 0
```

**Model result** (10 rows):

| course_id | quiz_pass_rate |
|---|---|
| 2 | 0.5803 |
| 3 | 0.5880 |
| 4 | 0.5755 |
| 6 | 0.5559 |
| 7 | 0.5830 |
| 8 | 0.6000 |
| 10 | 0.5967 |
| 11 | 0.5708 |
| 13 | 0.5676 |
| 101 | 0.5828 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 50

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT t.has_teacher,
       COUNT(*) AS projects_count,
       SUM(t.has_prize) AS prized_projects_count
FROM (
  SELECT p.project_id,
         CASE WHEN EXISTS (SELECT 1 FROM projects_keepers k
                           WHERE k.project_id = p.project_id
                             AND k.moderation_status = 'accepted')
              THEN 'with_teacher' ELSE 'without_teacher' END AS has_teacher,
         CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp
                           WHERE pp.project_id = p.project_id)
              THEN 1 ELSE 0 END AS has_prize
  FROM projects p
  WHERE p.project_completed = 1
    AND p.project_active = 1
    AND p.project_type = 'project'
) t
GROUP BY t.has_teacher
```

**Model result** (2 rows):

| has_teacher | projects_count | prized_projects_count |
|---|---|---|
| without_teacher | 481 | 103 |
| with_teacher | 561 | 123 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 51

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
    SUM(CASE WHEN users.g_is_teacher = 1 THEN 1 ELSE 0 END) AS teacher_read_count,
    SUM(CASE WHEN users.g_is_teacher = 0 THEN 1 ELSE 0 END) AS student_read_count
FROM notifications
JOIN users ON notifications.user_id = users.user_id
WHERE users.user_active = 1
AND notifications.notification_viewed_at IS NOT NULL;
```

**Model result** (1 rows):

| teacher_read_count | student_read_count |
|---|---|
| 15 | 2346 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 52

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT 
    CASE 
        WHEN EXISTS (
            SELECT 1 
            FROM projects_keepers pk 
            WHERE pk.project_id = p.project_id 
              AND pk.moderation_status = 'accepted'
        ) THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS supervising_teacher_group,
    COUNT(*) AS total_projects,
    COUNT(CASE 
        WHEN EXISTS (
            SELECT 1 
            FROM projects_prizes pp 
            WHERE pp.project_id = p.project_id
        ) THEN 1 
    END) AS projects_with_prizes
FROM projects p
WHERE p.project_completed = 1
  AND p.project_active = 1
  AND p.project_type = 'project'
GROUP BY supervising_teacher_group;
```

**Model result** (2 rows):

| supervising_teacher_group | total_projects | projects_with_prizes |
|---|---|---|
| With supervising teacher | 561 | 123 |
| Without supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 53

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT 
    CASE WHEN u.`g_is_teacher` = 1 THEN 'Teacher' ELSE 'Student' END AS recipient_type,
    COUNT(*) AS notification_count
FROM 
    `notifications` n
JOIN 
    `users` u ON n.`user_id` = u.`user_id`
WHERE 
    u.`user_active` = 1
    AND n.`notification_viewed_at` IS NOT NULL
GROUP BY 
    CASE WHEN u.`g_is_teacher` = 1 THEN 'Teacher' ELSE 'Student' END;
```

**Model result** (2 rows):

| recipient_type | notification_count |
|---|---|
| Student | 2346 |
| Teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 54

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS all_quizzes,
    SUM(q.quiz_passed) AS passed_quizzes,
    CASE
        WHEN COUNT(q.quiz_id) > 0 THEN SUM(q.quiz_passed) / COUNT(q.quiz_id)
        ELSE 0
    END AS pass_ratio
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
WHERE
    c.course_active = 1
GROUP BY
    c.course_id, c.course_name;
```

**Model result** (13 rows):

| course_id | course_name | all_quizzes | passed_quizzes | pass_ratio |
|---|---|---|---|---|
| 1 | Kurs projektowy 1 | 0 | NULL | 0 |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 102 | Kurs lidera | 0 | NULL | 0 |
| 110 | Kurs mentora | 0 | NULL | 0 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 55

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT
  CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END AS recipient_type,
  COUNT(*) AS read_notifications
FROM notifications n
JOIN users u ON u.user_id = n.user_id
WHERE u.user_active = 1
  AND n.notification_viewed_at IS NOT NULL
GROUP BY CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END;
```

**Model result** (2 rows):

| recipient_type | read_notifications |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 56

**Task:** E2, high-context variant

**Question:** For each partner programme, count the active projects of type 'project' that have an active application to that programme with the moderation status 'accepted'.

**Model query:**

```sql
SELECT 
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pr.project_id) AS active_projects_count
FROM partners p
LEFT JOIN project_partners pp 
    ON p.id = pp.partner_id 
    AND pp.active = 1 
    AND pp.moderation_status = 'accepted'
LEFT JOIN projects pr 
    ON pp.project_id = pr.project_id 
    AND pr.project_active = 1 
    AND pr.project_type = 'project'
GROUP BY p.id, p.name;
```

**Model result** (60 rows):

| partner_id | partner_name | active_projects_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 5 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program042223 | Program partnerski 04 | 8 |
| program042324 | Program partnerski 04 | 10 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program082324 | Program partnerski 08 | 7 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program122223 | Program partnerski 12 | 11 |
| program122324 | Program partnerski 12 | 7 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program142324 | Program partnerski 14 (23/24) | 14 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program162223 | Program partnerski 16 | 9 |
| program162324 | Program partnerski 16 | 8 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program202223 | Program partnerski 20 | 10 |
| program202324 | Program partnerski 20 | 5 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program242223 | Program partnerski 24 | 5 |
| program242324 | Program partnerski 24 | 6 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282223 | Program partnerski 28 | 8 |
| program282324 | Program partnerski 28 | 0 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program292223 | Program partnerski 29 (22/23) | 0 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program302324 | Program partnerski 30 (23/24) | 5 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 57

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(q.quiz_passed) AS passed_quizzes,
    SUM(q.quiz_passed) / COUNT(q.quiz_id) AS pass_fraction
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
GROUP BY
    c.course_id, c.course_name
```

**Model result** (16 rows):

| course_id | course_name | total_quizzes | passed_quizzes | pass_fraction |
|---|---|---|---|---|
| 1 | Kurs projektowy 1 | 0 | NULL | NULL |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 5 | Kurs projektowy 5 | 0 | NULL | NULL |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 9 | Kurs projektowy 9 | 0 | NULL | NULL |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 12 | Kurs projektowy 12 | 0 | NULL | NULL |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 102 | Kurs lidera | 0 | NULL | NULL |
| 110 | Kurs mentora | 0 | NULL | NULL |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 58

**Task:** E2, high-context variant

**Question:** For each partner programme, count the active projects of type 'project' that have an active application to that programme with the moderation status 'accepted'.

**Model query:**

```sql
SELECT pa.id AS partner_id,
       pa.name AS partner_name,
       COUNT(DISTINCT p.project_id) AS projects_count
FROM partners pa
LEFT JOIN project_partners pp
       ON pp.partner_id = pa.id
      AND pp.active = 1
      AND pp.moderation_status = 'accepted'
LEFT JOIN projects p
       ON p.project_id = pp.project_id
      AND p.project_active = 1
      AND p.project_type = 'project'
GROUP BY pa.id, pa.name
ORDER BY projects_count DESC;
```

**Model result** (60 rows):

| partner_id | partner_name | projects_count |
|---|---|---|
| program142324 | Program partnerski 14 (23/24) | 14 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program122223 | Program partnerski 12 | 11 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program202223 | Program partnerski 20 | 10 |
| program042324 | Program partnerski 04 | 10 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program162223 | Program partnerski 16 | 9 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program162324 | Program partnerski 16 | 8 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program042223 | Program partnerski 04 | 8 |
| program282223 | Program partnerski 28 | 8 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program082324 | Program partnerski 08 | 7 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program122324 | Program partnerski 12 | 7 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program242324 | Program partnerski 24 | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program302324 | Program partnerski 30 (23/24) | 5 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program242223 | Program partnerski 24 | 5 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program012122 | Program partnerski 01 (21/22) | 5 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program202324 | Program partnerski 20 | 5 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282324 | Program partnerski 28 | 0 |
| program292223 | Program partnerski 29 (22/23) | 0 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 59

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT
    CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END AS user_type,
    COUNT(*) AS read_notifications_count
FROM
    notifications n
JOIN
    users u ON n.user_id = u.user_id
WHERE
    n.notification_viewed_at IS NOT NULL
    AND u.user_active = 1
GROUP BY
    user_type;
```

**Model result** (2 rows):

| user_type | read_notifications_count |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 60

**Task:** E1, high-context variant

**Question:** How many active and incomplete projects of type 'project' are there, grouped by topic name?

**Model query:**

```sql
SELECT pt.topic_name, COUNT(*) AS project_count
FROM projects p
LEFT JOIN project_topic pt ON pt.topic_id = p.project_topic
WHERE p.project_active = 1
  AND p.project_completed = 0
  AND p.project_type = 'project'
GROUP BY pt.topic_name
ORDER BY project_count DESC;
```

**Model result** (9 rows):

| topic_name | project_count |
|---|---|
| NULL | 236 |
| Pomoc zwierzętom | 152 |
| Edukacja | 140 |
| Ekologia | 131 |
| Zdrowie | 129 |
| Integracja | 124 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Kultura | 107 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 61

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT
    CASE
        WHEN pk.teacher_id IS NOT NULL THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS teacher_supervision,
    COUNT(DISTINCT p.project_id) AS total_projects,
    COUNT(DISTINCT pp.project_id) AS prize_winning_projects,
    CASE
        WHEN COUNT(DISTINCT p.project_id) > 0
        THEN COUNT(DISTINCT pp.project_id) / COUNT(DISTINCT p.project_id)
        ELSE 0
    END AS prize_rate
FROM
    projects p
LEFT JOIN
    projects_keepers pk ON p.project_id = pk.project_id AND pk.moderation_status = 'accepted'
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
WHERE
    p.project_active = 1
    AND p.project_type = 'project'
    AND p.project_completed = 1
GROUP BY
    CASE
        WHEN pk.teacher_id IS NOT NULL THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END;
```

**Model result** (2 rows):

| teacher_supervision | total_projects | prize_winning_projects | prize_rate |
|---|---|---|---|
| With supervising teacher | 561 | 123 | 0.2193 |
| Without supervising teacher | 481 | 103 | 0.2141 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 62

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(q.quiz_passed) AS passed_quizzes,
    CASE
        WHEN COUNT(q.quiz_id) > 0 THEN SUM(q.quiz_passed) / COUNT(q.quiz_id)
        ELSE 0
    END AS pass_ratio
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
WHERE
    c.course_active = 1
GROUP BY
    c.course_id, c.course_name;
```

**Model result** (13 rows):

| course_id | course_name | total_quizzes | passed_quizzes | pass_ratio |
|---|---|---|---|---|
| 1 | Kurs projektowy 1 | 0 | NULL | 0 |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 102 | Kurs lidera | 0 | NULL | 0 |
| 110 | Kurs mentora | 0 | NULL | 0 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 63

**Task:** E1, low-context variant

**Question:** How many ongoing projects are there in each topic?

**Model query:**

```sql
SELECT 
    pt.topic_name,
    COUNT(p.project_id) AS ongoing_projects_count
FROM project_topic pt
LEFT JOIN projects p 
    ON pt.topic_id = p.project_topic 
   AND p.project_active = 1 
   AND p.project_completed = 0
GROUP BY 
    pt.topic_id, 
    pt.topic_name;
```

**Model result** (11 rows):

| topic_name | ongoing_projects_count |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Kultura | 107 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |
| Pomoc zwierzętom | 152 |
| Integracja | 124 |
| Charytatywny | 0 |
| Inny | 0 |
| temp | 0 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 64

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    CASE
        WHEN pk.project_id IS NOT NULL THEN 'With accepted supervising teacher'
        ELSE 'Without accepted supervising teacher'
    END AS project_group,
    COUNT(DISTINCT p.project_id) AS total_projects,
    COUNT(DISTINCT CASE WHEN pp.prize_id IS NOT NULL THEN p.project_id END) AS projects_with_prizes
FROM
    projects p
LEFT JOIN
    projects_keepers pk ON p.project_id = pk.project_id AND pk.moderation_status = 'accepted'
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
WHERE
    p.project_type = 'project'
    AND p.project_active = 1
    AND p.project_completed = 1
GROUP BY
    CASE
        WHEN pk.project_id IS NOT NULL THEN 'With accepted supervising teacher'
        ELSE 'Without accepted supervising teacher'
    END;
```

**Model result** (2 rows):

| project_group | total_projects | projects_with_prizes |
|---|---|---|
| With accepted supervising teacher | 561 | 123 |
| Without accepted supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 65

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT
    q.course_id,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) AS passed_quizzes,
    SUM(CASE WHEN q.quiz_passed = 1 THEN 1 ELSE 0 END) / COUNT(q.quiz_id) AS pass_fraction
FROM
    quiz q
GROUP BY
    q.course_id;
```

**Model result** (10 rows):

| course_id | total_quizzes | passed_quizzes | pass_fraction |
|---|---|---|---|
| 2 | 2111 | 1225 | 0.5803 |
| 3 | 2357 | 1386 | 0.5880 |
| 4 | 2445 | 1407 | 0.5755 |
| 6 | 2004 | 1114 | 0.5559 |
| 7 | 2633 | 1535 | 0.5830 |
| 8 | 2815 | 1689 | 0.6000 |
| 10 | 2539 | 1515 | 0.5967 |
| 11 | 2374 | 1355 | 0.5708 |
| 13 | 2079 | 1180 | 0.5676 |
| 101 | 652 | 380 | 0.5828 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 66

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT
    CASE WHEN pk.teacher_id IS NOT NULL AND pk.moderation_status = 'accepted' THEN 'With teacher' ELSE 'Without teacher' END AS teacher_status,
    COUNT(DISTINCT p.project_id) AS total_completed_projects,
    COUNT(DISTINCT pp.project_id) AS projects_with_prizes,
    ROUND(COUNT(DISTINCT pp.project_id) * 100.0 / COUNT(DISTINCT p.project_id), 2) AS prize_percentage
FROM
    projects p
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
LEFT JOIN
    projects_keepers pk ON p.project_id = pk.project_id AND pk.moderation_status = 'accepted'
WHERE
    p.project_completed = 1
    AND p.project_active = 1
    AND p.project_type = 'project'
GROUP BY
    teacher_status;
```

**Model result** (2 rows):

| teacher_status | total_completed_projects | projects_with_prizes | prize_percentage |
|---|---|---|---|
| With teacher | 561 | 123 | 21.93 |
| Without teacher | 481 | 103 | 21.41 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 67

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT 
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pr.project_id) AS accepted_projects_count
FROM partners p
LEFT JOIN project_partners pp 
    ON p.id = pp.partner_id 
    AND pp.moderation_status = 'accepted'
    AND pp.active = 1
LEFT JOIN projects pr 
    ON pp.project_id = pr.project_id 
    AND pr.project_type = 'project'
    AND pr.project_active = 1
GROUP BY 
    p.id, 
    p.name;
```

**Model result** (60 rows):

| partner_id | partner_name | accepted_projects_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 5 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program042223 | Program partnerski 04 | 8 |
| program042324 | Program partnerski 04 | 10 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program082324 | Program partnerski 08 | 7 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program122223 | Program partnerski 12 | 11 |
| program122324 | Program partnerski 12 | 7 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program142324 | Program partnerski 14 (23/24) | 14 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program162223 | Program partnerski 16 | 9 |
| program162324 | Program partnerski 16 | 8 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program202223 | Program partnerski 20 | 10 |
| program202324 | Program partnerski 20 | 5 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program242223 | Program partnerski 24 | 5 |
| program242324 | Program partnerski 24 | 6 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282223 | Program partnerski 28 | 8 |
| program282324 | Program partnerski 28 | 0 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program292223 | Program partnerski 29 (22/23) | 0 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program302324 | Program partnerski 30 (23/24) | 5 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 68

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT 
    course_id,
    COUNT(*) AS total_quizzes,
    SUM(IF(quiz_passed = 1, 1, 0)) AS passed_quizzes,
    SUM(IF(quiz_passed = 1, 1, 0)) / COUNT(*) AS pass_rate
FROM quiz
GROUP BY course_id
```

**Model result** (10 rows):

| course_id | total_quizzes | passed_quizzes | pass_rate |
|---|---|---|---|
| 2 | 2111 | 1225 | 0.5803 |
| 3 | 2357 | 1386 | 0.5880 |
| 4 | 2445 | 1407 | 0.5755 |
| 6 | 2004 | 1114 | 0.5559 |
| 7 | 2633 | 1535 | 0.5830 |
| 8 | 2815 | 1689 | 0.6000 |
| 10 | 2539 | 1515 | 0.5967 |
| 11 | 2374 | 1355 | 0.5708 |
| 13 | 2079 | 1180 | 0.5676 |
| 101 | 652 | 380 | 0.5828 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 69

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    CASE 
        WHEN k.project_id IS NOT NULL THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS supervising_teacher_group,
    COUNT(*) AS total_projects,
    SUM(CASE WHEN prz.project_id IS NOT NULL THEN 1 ELSE 0 END) AS projects_with_prizes
FROM projects p
LEFT JOIN (
    SELECT DISTINCT project_id
    FROM projects_keepers
    WHERE moderation_status = 'accepted'
) k ON p.project_id = k.project_id
LEFT JOIN (
    SELECT DISTINCT project_id
    FROM projects_prizes
) prz ON p.project_id = prz.project_id
WHERE p.project_completed = 1
  AND p.project_active = 1
  AND p.project_type = 'project'
GROUP BY supervising_teacher_group;
```

**Model result** (2 rows):

| supervising_teacher_group | total_projects | projects_with_prizes |
|---|---|---|
| With supervising teacher | 561 | 123 |
| Without supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 70

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    CASE
        WHEN EXISTS (
            SELECT 1 FROM projects_keepers pk
            WHERE pk.project_id = p.project_id
            AND pk.moderation_status = 'accepted'
        ) THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS teacher_group,
    COUNT(DISTINCT p.project_id) AS project_count,
    COUNT(DISTINCT CASE WHEN pp.project_prize_id IS NOT NULL THEN p.project_id END) AS projects_with_prizes
FROM
    projects p
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
WHERE
    p.project_completed = 1
    AND p.project_active = 1
    AND p.project_type = 'project'
GROUP BY
    teacher_group;
```

**Model result** (2 rows):

| teacher_group | project_count | projects_with_prizes |
|---|---|---|
| With supervising teacher | 561 | 123 |
| Without supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 71

**Task:** E4, high-context variant

**Question:** For each e-learning course, count the active teachers who completed it.

**Model query:**

```sql
SELECT e.id AS e_learning_id, COUNT(DISTINCT t.id) AS active_teachers_completed
FROM e_learnings e
JOIN teachers_e_learnings te ON e.id = te.e_learning_id
JOIN teachers t ON te.teacher_id = t.id
JOIN users u ON t.id = u.user_id
WHERE u.user_active = 1
  AND u.g_is_teacher = 1
  AND te.completed_at IS NOT NULL
GROUP BY e.id;
```

**Model result** (8 rows):

| e_learning_id | active_teachers_completed |
|---|---|
| 1 | 77 |
| 2 | 79 |
| 3 | 84 |
| 4 | 72 |
| 5 | 95 |
| 6 | 77 |
| 7 | 77 |
| 8 | 93 |

**Reference result** (8 rows):

| name | COUNT(DISTINCT tel.teacher_id) |
|---|---|
| Bezpieczeństwo w sieci | 77 |
| Edukacja ekologiczna | 77 |
| Komunikacja w projekcie | 95 |
| Mentoring uczniów | 79 |
| Metoda projektu w szkole | 77 |
| Ocenianie kształtujące | 84 |
| Praca zespołowa | 72 |
| Przedsiębiorczość | 93 |

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 72

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
  SUM(CASE WHEN u.g_is_teacher = 1 THEN 1 ELSE 0 END) AS read_by_teachers,
  SUM(CASE WHEN u.g_is_teacher = 0 THEN 1 ELSE 0 END) AS read_by_students
FROM notifications n
JOIN users u ON u.user_id = n.user_id
WHERE n.notification_viewed_at IS NOT NULL
  AND u.user_active = 1;
```

**Model result** (1 rows):

| read_by_teachers | read_by_students |
|---|---|
| 15 | 2346 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 73

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT
    c.course_id,
    c.course_name,
    COUNT(q.quiz_id) AS total_quizzes,
    SUM(q.quiz_passed) AS passed_quizzes,
    CASE
        WHEN COUNT(q.quiz_id) > 0 THEN SUM(q.quiz_passed) / COUNT(q.quiz_id)
        ELSE 0
    END AS passed_fraction
FROM
    course c
LEFT JOIN
    quiz q ON c.course_id = q.course_id
GROUP BY
    c.course_id, c.course_name
ORDER BY
    passed_fraction DESC;
```

**Model result** (16 rows):

| course_id | course_name | total_quizzes | passed_quizzes | passed_fraction |
|---|---|---|---|---|
| 8 | Kurs projektowy 8 | 2815 | 1689 | 0.6000 |
| 10 | Kurs projektowy 10 | 2539 | 1515 | 0.5967 |
| 3 | Kurs projektowy 3 | 2357 | 1386 | 0.5880 |
| 7 | Kurs projektowy 7 | 2633 | 1535 | 0.5830 |
| 101 | Kurs ambasadorski | 652 | 380 | 0.5828 |
| 2 | Kurs projektowy 2 | 2111 | 1225 | 0.5803 |
| 4 | Kurs projektowy 4 | 2445 | 1407 | 0.5755 |
| 11 | Kurs projektowy 11 | 2374 | 1355 | 0.5708 |
| 13 | Kurs projektowy 13 | 2079 | 1180 | 0.5676 |
| 6 | Kurs projektowy 6 | 2004 | 1114 | 0.5559 |
| 12 | Kurs projektowy 12 | 0 | NULL | 0 |
| 102 | Kurs lidera | 0 | NULL | 0 |
| 1 | Kurs projektowy 1 | 0 | NULL | 0 |
| 110 | Kurs mentora | 0 | NULL | 0 |
| 5 | Kurs projektowy 5 | 0 | NULL | 0 |
| 9 | Kurs projektowy 9 | 0 | NULL | 0 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 74

**Task:** M3, low-context variant

**Question:** What fraction of quizzes is passed in each course?

**Model query:**

```sql
SELECT
    course_id,
    SUM(quiz_passed) / COUNT(*) AS pass_rate
FROM quiz
GROUP BY course_id
```

**Model result** (10 rows):

| course_id | pass_rate |
|---|---|
| 2 | 0.5803 |
| 3 | 0.5880 |
| 4 | 0.5755 |
| 6 | 0.5559 |
| 7 | 0.5830 |
| 8 | 0.6000 |
| 10 | 0.5967 |
| 11 | 0.5708 |
| 13 | 0.5676 |
| 101 | 0.5828 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 75

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT AVG(DATEDIFF(execution_entry.min_stage_date, planning_entry.min_stage_date)) AS avg_days_planning_to_execution
FROM (
    SELECT ps.project_id, MIN(ps.stage_created_at) AS min_stage_date
    FROM projects_stage ps
    JOIN course_stage cs ON ps.stage_id = cs.stage_id
    JOIN projects p ON ps.project_id = p.project_id
    WHERE cs.stage_name = 'planowanie'
    AND p.project_type = 'project'
    AND p.project_active = 1
    GROUP BY ps.project_id
) planning_entry
JOIN (
    SELECT ps.project_id, MIN(ps.stage_created_at) AS min_stage_date
    FROM projects_stage ps
    JOIN course_stage cs ON ps.stage_id = cs.stage_id
    JOIN projects p ON ps.project_id = p.project_id
    WHERE cs.stage_name = 'realizacja'
    AND p.project_type = 'project'
    AND p.project_active = 1
    GROUP BY ps.project_id
) execution_entry ON planning_entry.project_id = execution_entry.project_id
WHERE planning_entry.min_stage_date < execution_entry.min_stage_date;
```

**Model result** (1 rows):

| avg_days_planning_to_execution |
|---|
| 38.4707 |

**Reference result** (1 rows):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 76

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT
    CASE WHEN pk.moderation_status = 'accepted' THEN 'With accepted supervising teacher' ELSE 'Without accepted supervising teacher' END AS teacher_status,
    COUNT(DISTINCT p.project_id) AS total_completed_projects,
    COUNT(DISTINCT pp.project_id) AS projects_with_prizes,
    ROUND(COUNT(DISTINCT pp.project_id) * 100.0 / COUNT(DISTINCT p.project_id), 2) AS prize_percentage
FROM
    projects p
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
LEFT JOIN
    projects_keepers pk ON p.project_id = pk.project_id AND pk.moderation_status = 'accepted'
WHERE
    p.project_completed = 1
    AND p.project_active = 1
    AND p.project_type = 'project'
GROUP BY
    teacher_status;
```

**Model result** (2 rows):

| teacher_status | total_completed_projects | projects_with_prizes | prize_percentage |
|---|---|---|---|
| With accepted supervising teacher | 561 | 123 | 21.93 |
| Without accepted supervising teacher | 481 | 103 | 21.41 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 77

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT 
    CASE 
        WHEN pk.project_id IS NOT NULL THEN 'With Teacher' 
        ELSE 'Without Teacher' 
    END AS supervising_teacher_status,
    COUNT(DISTINCT p.project_id) AS total_completed_projects,
    COUNT(DISTINCT pp.project_id) AS projects_with_prizes,
    COUNT(DISTINCT pp.project_id) / COUNT(DISTINCT p.project_id) AS prize_rate
FROM projects p
LEFT JOIN projects_keepers pk 
    ON p.project_id = pk.project_id 
    AND pk.moderation_status = 'accepted'
LEFT JOIN projects_prizes pp 
    ON p.project_id = pp.project_id
WHERE p.project_completed = 1
  AND p.project_type = 'project'
  AND p.project_active = 1
GROUP BY 
    CASE 
        WHEN pk.project_id IS NOT NULL THEN 'With Teacher' 
        ELSE 'Without Teacher' 
    END;
```

**Model result** (2 rows):

| supervising_teacher_status | total_completed_projects | projects_with_prizes | prize_rate |
|---|---|---|---|
| With Teacher | 561 | 123 | 0.2193 |
| Without Teacher | 481 | 103 | 0.2141 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 78

**Task:** E2, high-context variant

**Question:** For each partner programme, count the active projects of type 'project' that have an active application to that programme with the moderation status 'accepted'.

**Model query:**

```sql
SELECT 
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pr.project_id) AS active_project_count
FROM partners p
LEFT JOIN project_partners pp 
    ON p.id = pp.partner_id 
    AND pp.active = 1 
    AND pp.moderation_status = 'accepted'
LEFT JOIN projects pr 
    ON pp.project_id = pr.project_id 
    AND pr.project_active = 1 
    AND pr.project_type = 'project'
GROUP BY 
    p.id, 
    p.name;
```

**Model result** (60 rows):

| partner_id | partner_name | active_project_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 5 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program042223 | Program partnerski 04 | 8 |
| program042324 | Program partnerski 04 | 10 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program082324 | Program partnerski 08 | 7 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program122223 | Program partnerski 12 | 11 |
| program122324 | Program partnerski 12 | 7 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program142324 | Program partnerski 14 (23/24) | 14 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program162223 | Program partnerski 16 | 9 |
| program162324 | Program partnerski 16 | 8 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program202223 | Program partnerski 20 | 10 |
| program202324 | Program partnerski 20 | 5 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program242223 | Program partnerski 24 | 5 |
| program242324 | Program partnerski 24 | 6 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282223 | Program partnerski 28 | 8 |
| program282324 | Program partnerski 28 | 0 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program292223 | Program partnerski 29 (22/23) | 0 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program302324 | Program partnerski 30 (23/24) | 5 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 79

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT 
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pr.project_id) AS accepted_projects_count
FROM partners p
LEFT JOIN project_partners pp 
    ON p.id = pp.partner_id 
    AND pp.moderation_status = 'accepted'
    AND pp.active = 1
LEFT JOIN projects pr 
    ON pp.project_id = pr.project_id 
    AND pr.project_type = 'project'
    AND pr.project_active = 1
GROUP BY 
    p.id, 
    p.name;
```

**Model result** (60 rows):

| partner_id | partner_name | accepted_projects_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 5 |
| program012223 | Program partnerski 01 (22/23) | 7 |
| program022223 | Program partnerski 02 (22/23) | 10 |
| program022324 | Program partnerski 02 (23/24) | 8 |
| program032122 | Program partnerski 03 (21/22) | 10 |
| program032223 | Program partnerski 03 (22/23) | 11 |
| program042223 | Program partnerski 04 | 8 |
| program042324 | Program partnerski 04 | 10 |
| program052122 | Program partnerski 05 (21/22) | 12 |
| program052223 | Program partnerski 05 (22/23) | 9 |
| program062223 | Program partnerski 06 (22/23) | 6 |
| program062324 | Program partnerski 06 (23/24) | 5 |
| program072122 | Program partnerski 07 (21/22) | 8 |
| program072223 | Program partnerski 07 (22/23) | 6 |
| program082223 | Program partnerski 08 | 6 |
| program082324 | Program partnerski 08 | 7 |
| program092122 | Program partnerski 09 (21/22) | 11 |
| program092223 | Program partnerski 09 (22/23) | 7 |
| program102223 | Program partnerski 10 (22/23) | 8 |
| program102324 | Program partnerski 10 (23/24) | 8 |
| program112122 | Program partnerski 11 (21/22) | 9 |
| program112223 | Program partnerski 11 (22/23) | 8 |
| program122223 | Program partnerski 12 | 11 |
| program122324 | Program partnerski 12 | 7 |
| program132122 | Program partnerski 13 (21/22) | 10 |
| program132223 | Program partnerski 13 (22/23) | 8 |
| program142223 | Program partnerski 14 (22/23) | 10 |
| program142324 | Program partnerski 14 (23/24) | 14 |
| program152122 | Program partnerski 15 (21/22) | 5 |
| program152223 | Program partnerski 15 (22/23) | 8 |
| program162223 | Program partnerski 16 | 9 |
| program162324 | Program partnerski 16 | 8 |
| program172122 | Program partnerski 17 (21/22) | 5 |
| program172223 | Program partnerski 17 (22/23) | 10 |
| program182223 | Program partnerski 18 (22/23) | 5 |
| program182324 | Program partnerski 18 (23/24) | 8 |
| program192122 | Program partnerski 19 (21/22) | 13 |
| program192223 | Program partnerski 19 (22/23) | 9 |
| program202223 | Program partnerski 20 | 10 |
| program202324 | Program partnerski 20 | 5 |
| program212122 | Program partnerski 21 (21/22) | 8 |
| program212223 | Program partnerski 21 (22/23) | 7 |
| program222223 | Program partnerski 22 (22/23) | 8 |
| program222324 | Program partnerski 22 (23/24) | 4 |
| program232122 | Program partnerski 23 (21/22) | 7 |
| program232223 | Program partnerski 23 (22/23) | 8 |
| program242223 | Program partnerski 24 | 5 |
| program242324 | Program partnerski 24 | 6 |
| program252122 | Program partnerski 25 (21/22) | 5 |
| program252223 | Program partnerski 25 (22/23) | 0 |
| program262223 | Program partnerski 26 (22/23) | 10 |
| program262324 | Program partnerski 26 (23/24) | 0 |
| program272122 | Program partnerski 27 (21/22) | 12 |
| program272223 | Program partnerski 27 (22/23) | 0 |
| program282223 | Program partnerski 28 | 8 |
| program282324 | Program partnerski 28 | 0 |
| program292122 | Program partnerski 29 (21/22) | 9 |
| program292223 | Program partnerski 29 (22/23) | 0 |
| program302223 | Program partnerski 30 (22/23) | 11 |
| program302324 | Program partnerski 30 (23/24) | 5 |

**Reference result** (55 rows):

| id | COUNT(DISTINCT pp.project_id) |
|---|---|
| program012122 | 5 |
| program012223 | 7 |
| program022223 | 10 |
| program022324 | 8 |
| program032122 | 10 |
| program032223 | 11 |
| program042223 | 8 |
| program042324 | 10 |
| program052122 | 12 |
| program052223 | 9 |
| program062223 | 6 |
| program062324 | 5 |
| program072122 | 8 |
| program072223 | 6 |
| program082223 | 6 |
| program082324 | 7 |
| program092122 | 11 |
| program092223 | 7 |
| program102223 | 8 |
| program102324 | 8 |
| program112122 | 9 |
| program112223 | 8 |
| program122223 | 11 |
| program122324 | 7 |
| program132122 | 10 |
| program132223 | 8 |
| program142223 | 10 |
| program142324 | 14 |
| program152122 | 5 |
| program152223 | 8 |
| program162223 | 9 |
| program162324 | 8 |
| program172122 | 5 |
| program172223 | 10 |
| program182223 | 5 |
| program182324 | 8 |
| program192122 | 13 |
| program192223 | 9 |
| program202223 | 10 |
| program202324 | 5 |
| program212122 | 8 |
| program212223 | 7 |
| program222223 | 8 |
| program222324 | 4 |
| program232122 | 7 |
| program232223 | 8 |
| program242223 | 5 |
| program242324 | 6 |
| program252122 | 5 |
| program262223 | 10 |
| program272122 | 12 |
| program282223 | 8 |
| program292122 | 9 |
| program302223 | 11 |
| program302324 | 5 |

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 80

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT
    CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END AS user_type,
    COUNT(*) AS notification_count
FROM
    notifications n
JOIN
    users u ON n.user_id = u.user_id
WHERE
    n.notification_viewed_at IS NOT NULL
    AND u.user_active = 1
GROUP BY
    user_type
```

**Model result** (2 rows):

| user_type | notification_count |
|---|---|
| student | 2346 |
| teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 81

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT 
    CASE 
        WHEN u.g_is_teacher = 1 THEN 'Teacher'
        ELSE 'Student'
    END AS user_type,
    COUNT(*) AS read_notifications_count
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE n.notification_viewed_at IS NOT NULL
  AND u.user_active = 1
GROUP BY user_type;
```

**Model result** (2 rows):

| user_type | read_notifications_count |
|---|---|
| Student | 2346 |
| Teacher | 15 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 82

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    CASE WHEN EXISTS (
        SELECT 1 FROM projects_keepers pk
        WHERE pk.project_id = p.project_id
        AND pk.moderation_status = 'accepted'
    ) THEN 'With supervising teacher' ELSE 'Without supervising teacher' END AS teacher_group,
    COUNT(DISTINCT p.project_id) AS project_count,
    COUNT(DISTINCT CASE WHEN EXISTS (
        SELECT 1 FROM projects_prizes pp
        WHERE pp.project_id = p.project_id
    ) THEN p.project_id END) AS projects_with_prizes
FROM
    projects p
WHERE
    p.project_active = 1
    AND p.project_completed = 1
    AND p.project_type = 'project'
GROUP BY
    teacher_group;
```

**Model result** (2 rows):

| teacher_group | project_count | projects_with_prizes |
|---|---|---|
| With supervising teacher | 561 | 123 |
| Without supervising teacher | 481 | 103 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 83

**Task:** E1, low-context variant

**Question:** How many ongoing projects are there in each topic?

**Model query:**

```sql
SELECT 
    pt.topic_name,
    COUNT(p.project_id) AS ongoing_projects_count
FROM project_topic pt
LEFT JOIN projects p 
    ON pt.topic_id = p.project_topic 
    AND p.project_active = 1 
    AND p.project_completed = 0
GROUP BY 
    pt.topic_id, 
    pt.topic_name;
```

**Model result** (11 rows):

| topic_name | ongoing_projects_count |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Kultura | 107 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |
| Pomoc zwierzętom | 152 |
| Integracja | 124 |
| Charytatywny | 0 |
| Inny | 0 |
| temp | 0 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 84

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
  SUM(CASE WHEN u.g_is_teacher = 1 THEN 1 ELSE 0 END) AS read_by_teachers,
  SUM(CASE WHEN u.g_is_teacher = 0 THEN 1 ELSE 0 END) AS read_by_students
FROM notifications n
JOIN users u ON u.user_id = n.user_id
WHERE n.notification_viewed_at IS NOT NULL
  AND u.user_active = 1;
```

**Model result** (1 rows):

| read_by_teachers | read_by_students |
|---|---|
| 15 | 2346 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 85

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT course_id, SUM(quiz_passed) / COUNT(*) AS quiz_pass_rate
FROM quiz
GROUP BY course_id
HAVING COUNT(*) > 0
```

**Model result** (10 rows):

| course_id | quiz_pass_rate |
|---|---|
| 2 | 0.5803 |
| 3 | 0.5880 |
| 4 | 0.5755 |
| 6 | 0.5559 |
| 7 | 0.5830 |
| 8 | 0.6000 |
| 10 | 0.5967 |
| 11 | 0.5708 |
| 13 | 0.5676 |
| 101 | 0.5828 |

**Reference result** (10 rows):

| course_name | SUM(q.quiz_passed) / COUNT(*) |
|---|---|
| Kurs ambasadorski | 0.5828 |
| Kurs projektowy 10 | 0.5967 |
| Kurs projektowy 11 | 0.5708 |
| Kurs projektowy 13 | 0.5676 |
| Kurs projektowy 2 | 0.5803 |
| Kurs projektowy 3 | 0.5880 |
| Kurs projektowy 4 | 0.5755 |
| Kurs projektowy 6 | 0.5559 |
| Kurs projektowy 7 | 0.5830 |
| Kurs projektowy 8 | 0.6000 |

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 86

**Task:** E1, high-context variant

**Question:** How many active and incomplete projects of type 'project' are there, grouped by topic name?

**Model query:**

```sql
SELECT pt.topic_name, COUNT(p.project_id) AS project_count
FROM projects p
LEFT JOIN project_topic pt ON pt.topic_id = p.project_topic
WHERE p.project_type = 'project'
  AND p.project_active = 1
  AND p.project_completed = 0
GROUP BY pt.topic_id, pt.topic_name
ORDER BY project_count DESC;
```

**Model result** (9 rows):

| topic_name | project_count |
|---|---|
| NULL | 236 |
| Pomoc zwierzętom | 152 |
| Edukacja | 140 |
| Ekologia | 131 |
| Zdrowie | 129 |
| Integracja | 124 |
| Sport | 123 |
| Przestrzeń miejska | 123 |
| Kultura | 107 |

**Reference result** (8 rows):

| topic_name | COUNT(*) |
|---|---|
| Edukacja | 140 |
| Ekologia | 131 |
| Integracja | 124 |
| Kultura | 107 |
| Pomoc zwierzętom | 152 |
| Przestrzeń miejska | 123 |
| Sport | 123 |
| Zdrowie | 129 |

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 87

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT 
    CASE 
        WHEN pk.project_id IS NOT NULL THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS supervising_teacher_status,
    COUNT(*) AS total_completed_projects,
    SUM(CASE WHEN pp.project_id IS NOT NULL THEN 1 ELSE 0 END) AS projects_with_prizes,
    ROUND(AVG(CASE WHEN pp.project_id IS NOT NULL THEN 1.0 ELSE 0.0 END) * 100, 2) AS prize_rate_percentage
FROM projects p
LEFT JOIN (
    SELECT DISTINCT project_id 
    FROM projects_keepers
    WHERE moderation_status = 'accepted'
) pk ON p.project_id = pk.project_id
LEFT JOIN (
    SELECT DISTINCT project_id 
    FROM projects_prizes
) pp ON p.project_id = pp.project_id
WHERE p.project_completed = 1
  AND p.project_active = 1
  AND p.project_type = 'project'
GROUP BY 
    CASE 
        WHEN pk.project_id IS NOT NULL THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END;
```

**Model result** (2 rows):

| supervising_teacher_status | total_completed_projects | projects_with_prizes | prize_rate_percentage |
|---|---|---|---|
| With supervising teacher | 561 | 123 | 21.93 |
| Without supervising teacher | 481 | 103 | 21.41 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 88

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT
    CASE
        WHEN pk.project_id IS NOT NULL THEN 'With supervising teacher'
        ELSE 'Without supervising teacher'
    END AS project_group,
    COUNT(DISTINCT p.project_id) AS total_projects,
    COUNT(DISTINCT pp.project_id) AS projects_with_prizes,
    ROUND(
        COUNT(DISTINCT pp.project_id) / COUNT(DISTINCT p.project_id) * 100,
        2
    ) AS prize_rate_percent
FROM
    projects p
LEFT JOIN
    projects_keepers pk ON p.project_id = pk.project_id AND pk.moderation_status = 'accepted'
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
WHERE
    p.project_completed = 1
    AND p.project_active = 1
    AND p.project_type = 'project'
GROUP BY
    project_group;
```

**Model result** (2 rows):

| project_group | total_projects | projects_with_prizes | prize_rate_percent |
|---|---|---|---|
| With supervising teacher | 561 | 123 | 21.93 |
| Without supervising teacher | 481 | 103 | 21.41 |

**Reference result** (2 rows):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 89

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
    SUM(CASE WHEN users.g_is_teacher = 1 THEN 1 ELSE 0 END) AS teacher_read_count,
    SUM(CASE WHEN users.g_is_teacher = 0 THEN 1 ELSE 0 END) AS student_read_count
FROM notifications
JOIN users ON notifications.user_id = users.user_id
WHERE users.user_active = 1
AND notifications.notification_viewed_at IS NOT NULL;
```

**Model result** (1 rows):

| teacher_read_count | student_read_count |
|---|---|
| 15 | 2346 |

**Reference result** (2 rows):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```
