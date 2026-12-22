## Item 1

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT 
    pc.category_name,
    AVG(pp.point_value) AS average_points
FROM points_categories pc
JOIN points_types pt ON pc.category_id = pt.type_category_id
JOIN points_projects pp ON pt.type_id = pp.point_type_id
JOIN projects p ON pp.project_id = p.project_id
WHERE p.project_completed = 1
GROUP BY pc.category_id, pc.category_name;
```

**Model result** (rows: 25, at most 12 shown):

| category_name | average_points |
|---|---|
| Kategoria punktowa 1 | 19.386000084877015 |
| Kategoria punktowa 2 | 22.98651506322803 |
| Kategoria punktowa 3 | 23.17672421397834 |
| Kategoria punktowa 4 | 21.001923107183895 |
| Kategoria punktowa 5 | 22.951399984359742 |
| Kategoria punktowa 6 | 20.91210515039009 |
| Kategoria punktowa 7 | 20.39496047600456 |
| Kategoria punktowa 8 | 20.987557856506005 |
| Kategoria punktowa 9 | 21.615799993409052 |
| Kategoria punktowa 10 | 22.078910862651988 |
| Kategoria punktowa 11 | 21.20527137157529 |
| Kategoria punktowa 12 | 18.933846129311455 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 25, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 2

**Task:** H1, high-context variant

**Question:** Count the distinct students who were active members of active projects of type 'project' completed during the 2023/2024 edition.

**Model query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) AS distinct_student_count
FROM project_course pc
JOIN projects p ON pc.project_id = p.project_id
WHERE p.project_type = 'project'
  AND p.project_active = 1
  AND p.project_completed = 1
  AND p.project_edition = '2023/2024'
  AND pc.member_active = 1;
```

**Model result** (rows: 1, at most 12 shown):

| distinct_student_count |
|---|
| 251 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 3

**Task:** H1, low-context variant

**Question:** How many finalists were there in the 2023/2024 edition?

**Model query:**

```sql
SELECT COUNT(DISTINCT pp.project_id) AS finalists_count
FROM projects_prizes pp
JOIN prizes p ON pp.prize_id = p.prize_id
WHERE p.prize_edition = '2023/2024';
```

**Model result** (rows: 1, at most 12 shown):

| finalists_count |
|---|
| 0 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 4

**Task:** E2, high-context variant

**Question:** For each partner programme, count the active projects of type 'project' that have an active application to that programme with the moderation status 'accepted'.

**Model query:**

```sql
SELECT T1.id, COUNT(DISTINCT T2.project_id) FROM partners AS T1 JOIN project_partners AS T2 ON T1.id = T2.partner_id WHERE T2.active = 1 AND T2.moderation_status = 'accepted' GROUP BY T1.id
```

**Model result** (rows: 55, at most 12 shown):

| id | COUNT(DISTINCT T2.project_id) |
|---|---|
| program012122 | 7 |
| program012223 | 11 |
| program022223 | 17 |
| program022324 | 9 |
| program032122 | 14 |
| program032223 | 15 |
| program042223 | 10 |
| program042324 | 15 |
| program052122 | 15 |
| program052223 | 14 |
| program062223 | 8 |
| program062324 | 8 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pp.project_id).

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 5

**Task:** H2, low-context variant

**Question:** How many students are there in each city?

**Model query:**

```sql
SELECT c.city_name, COUNT(u.user_id) AS student_count
FROM users u
JOIN city c ON u.user_city = c.city_name
GROUP BY c.city_name
ORDER BY student_count DESC;
```

**Model result** (rows: 85, at most 12 shown):

| city_name | student_count |
|---|---|
| Kłodzko | 13 |
| Łomża | 12 |
| Koszalin | 11 |
| Chełm | 11 |
| Opole | 11 |
| Wiedeń | 11 |
| Świdnica | 10 |
| Mielec | 10 |
| Gliwice | 10 |
| Tychy | 10 |
| Kraków | 9 |
| Kutno | 9 |

**Reference result** (rows: 116, at most 12 shown):

| school_city | COUNT(DISTINCT u.user_id) |
|---|---|
| Będzin | 35 |
| Białystok | 46 |
| Bielsko-Biała | 50 |
| Bydgoszcz | 38 |
| Bytom | 16 |
| Chełm | 19 |
| Chorzów | 38 |
| Częstochowa | 39 |
| Dolna Dąbrowa | 11 |
| Dolna Polana | 22 |
| Dolna Wieś | 15 |
| Elbląg | 43 |

**Automatic comparison:** Different number of rows: model 85, expected 116.

**Reference query:**

```sql
SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
```

## Item 6

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.teacher_id), T2.id FROM teachers_e_learnings AS T1
JOIN e_learnings AS T2 ON T1.e_learning_id = T2.id
WHERE T1.completed_at IS NOT NULL
GROUP BY T2.id
```

**Model result** (rows: 8, at most 12 shown):

| COUNT(DISTINCT T1.teacher_id) | id |
|---|---|
| 88 | 1 |
| 90 | 2 |
| 90 | 3 |
| 80 | 4 |
| 104 | 5 |
| 97 | 6 |
| 92 | 7 |
| 100 | 8 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: name, COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 7

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT COUNT(*) AS project_count, partner_id FROM project_partners GROUP BY partner_id;
```

**Model result** (rows: 60, at most 12 shown):

| project_count | partner_id |
|---|---|
| 25 | program012122 |
| 20 | program012223 |
| 32 | program022223 |
| 21 | program022324 |
| 26 | program032122 |
| 30 | program032223 |
| 22 | program042223 |
| 24 | program042324 |
| 29 | program052122 |
| 31 | program052223 |
| 15 | program062223 |
| 22 | program062324 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 60, expected 55.

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 8

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT 
    CASE 
        WHEN `notification_saw` = 1 THEN 'Teacher'
        ELSE 'Student'
    END AS recipient_type,
    COUNT(*) AS read_notifications_count
FROM 
    notifications
WHERE 
    `user_id` IN (
        SELECT `user_id` FROM `users` WHERE `user_active` = 1
    )
GROUP BY 
    recipient_type;
```

**Model result** (rows: 2, at most 12 shown):

| recipient_type | read_notifications_count |
|---|---|
| Student | 6868 |
| Teacher | 7234 |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** Different number of rows: model 2, expected 1.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 9

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pp.project_id) AS accepted_projects_count
FROM
    partners p
LEFT JOIN
    project_partners pp ON p.id = pp.partner_id AND pp.moderation_status = 'accepted'
GROUP BY
    p.id, p.name
ORDER BY
    accepted_projects_count DESC;
```

**Model result** (rows: 60, at most 12 shown):

| partner_id | partner_name | accepted_projects_count |
|---|---|---|
| program022223 | Program partnerski 02 (22/23) | 20 |
| program142324 | Program partnerski 14 (23/24) | 18 |
| program092122 | Program partnerski 09 (21/22) | 17 |
| program192122 | Program partnerski 19 (21/22) | 17 |
| program272122 | Program partnerski 27 (21/22) | 17 |
| program032223 | Program partnerski 03 (22/23) | 17 |
| program202223 | Program partnerski 20 | 17 |
| program262223 | Program partnerski 26 (22/23) | 16 |
| program112223 | Program partnerski 11 (22/23) | 16 |
| program052122 | Program partnerski 05 (21/22) | 16 |
| program052223 | Program partnerski 05 (22/23) | 16 |
| program162223 | Program partnerski 16 | 15 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 60, expected 55.

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 10

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT
    p.name AS partner_name,
    COUNT(DISTINCT pp.project_id) AS accepted_projects_count
FROM
    partners p
LEFT JOIN
    project_partners pp ON p.id = pp.partner_id AND pp.moderation_status = 'accepted'
GROUP BY
    p.id, p.name
ORDER BY
    accepted_projects_count DESC;
```

**Model result** (rows: 60, at most 12 shown):

| partner_name | accepted_projects_count |
|---|---|
| Program partnerski 02 (22/23) | 20 |
| Program partnerski 14 (23/24) | 18 |
| Program partnerski 09 (21/22) | 17 |
| Program partnerski 19 (21/22) | 17 |
| Program partnerski 27 (21/22) | 17 |
| Program partnerski 03 (22/23) | 17 |
| Program partnerski 20 | 17 |
| Program partnerski 26 (22/23) | 16 |
| Program partnerski 11 (22/23) | 16 |
| Program partnerski 05 (21/22) | 16 |
| Program partnerski 05 (22/23) | 16 |
| Program partnerski 16 | 15 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 60, expected 55.

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 11

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
  SUM(CASE WHEN u.g_is_teacher = 1 THEN 1 ELSE 0 END) AS read_by_teachers,
  SUM(CASE WHEN u.g_is_teacher = 0 THEN 1 ELSE 0 END) AS read_by_students
FROM notifications n
JOIN users u ON u.user_id = n.user_id
WHERE n.notification_saw = 1 OR n.notification_viewed_at IS NOT NULL;
```

**Model result** (rows: 1, at most 12 shown):

| read_by_teachers | read_by_students |
|---|---|
| {'type': 'decimal', 'value': '1205'} | {'type': 'decimal', 'value': '7108'} |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** Different number of rows: model 1, expected 2.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 12

**Task:** M2, high-context variant

**Question:** For completed, active projects of type 'project', calculate the average number of points awarded in each active point category.

**Model query:**

```sql
SELECT AVG(t1.point_value) FROM points_projects AS t1
JOIN projects AS t2 ON t1.project_id = t2.project_id
WHERE t2.project_type = 'project' AND t2.project_active = 1
GROUP BY t1.point_type_id
```

**Model result** (rows: 61, at most 12 shown):

| AVG(t1.point_value) |
|---|
| 21.045887138574354 |
| 21.16066127769218 |
| 21.213489951703373 |
| 20.895514749428806 |
| 20.401162831358207 |
| 22.17768114546071 |
| 23.117769771342655 |
| 20.731793065728812 |
| 20.239274143211304 |
| 20.44291672805945 |
| 21.07024582487638 |
| 22.053421117757495 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** The model returned 1 columns; the expected result has 2.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 13

**Task:** H1, low-context variant

**Question:** How many finalists were there in the 2023/2024 edition?

**Model query:**

```sql
SELECT COUNT(*) AS finalist_count
FROM projects
WHERE project_edition = '2023/2024'
  AND project_active = 1
  AND project_completed = 1;
```

**Model result** (rows: 1, at most 12 shown):

| finalist_count |
|---|
| 103 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 14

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
    projects_keepers pk ON p.project_id = pk.project_id
LEFT JOIN
    projects_prizes pp ON p.project_id = pp.project_id
WHERE
    p.project_completed = 1
GROUP BY
    project_group;
```

**Model result** (rows: 2, at most 12 shown):

| project_group | total_projects | projects_with_prizes | prize_rate_percent |
|---|---|---|---|
| With supervising teacher | 654 | 137 | {'type': 'decimal', 'value': '20.95'} |
| Without supervising teacher | 702 | 172 | {'type': 'decimal', 'value': '24.50'} |

**Reference result** (rows: 2, at most 12 shown):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Automatic comparison:** No model column has values matching the expected column: grupa, liczba_projektow, liczba_projektow_z_nagroda.

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 15

**Task:** H3, low-context variant

**Question:** How many teachers use Facebook to log in?

**Model query:**

```sql
SELECT COUNT(*) FROM users WHERE user_id_fb IS NOT NULL AND g_is_teacher = 1
```

**Model result** (rows: 1, at most 12 shown):

| COUNT(*) |
|---|
| 0 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT u.user_id) |
|---|
| 84 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT u.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT u.user_id) FROM users u INNER JOIN user_sso us ON u.user_id = us.user_id WHERE us.provider = 'facebook' AND u.g_is_teacher = true AND u.user_active = true;
```

## Item 16

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT 
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pp.project_id) AS accepted_projects_count
FROM partners p
LEFT JOIN project_partners pp 
    ON p.id = pp.partner_id 
    AND pp.moderation_status = 'accepted'
GROUP BY 
    p.id, 
    p.name;
```

**Model result** (rows: 60, at most 12 shown):

| partner_id | partner_name | accepted_projects_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 8 |
| program012223 | Program partnerski 01 (22/23) | 11 |
| program022223 | Program partnerski 02 (22/23) | 20 |
| program022324 | Program partnerski 02 (23/24) | 10 |
| program032122 | Program partnerski 03 (21/22) | 14 |
| program032223 | Program partnerski 03 (22/23) | 17 |
| program042223 | Program partnerski 04 | 15 |
| program042324 | Program partnerski 04 | 15 |
| program052122 | Program partnerski 05 (21/22) | 16 |
| program052223 | Program partnerski 05 (22/23) | 16 |
| program062223 | Program partnerski 06 (22/23) | 9 |
| program062324 | Program partnerski 06 (23/24) | 12 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 60, expected 55.

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 17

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
  AND (n.notification_viewed_at IS NOT NULL OR n.notification_saw = 1)
GROUP BY CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END;
```

**Model result** (rows: 2, at most 12 shown):

| recipient_type | read_notifications |
|---|---|
| student | 6241 |
| teacher | 1065 |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** No model column has values matching the expected column: g_is_teacher, COUNT(n.notification_id).

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 18

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT 
    c.course_id,
    COUNT(DISTINCT CASE WHEN q.quiz_passed = 1 THEN q.quiz_id END) AS passed_quizzes,
    COUNT(DISTINCT q.quiz_id) AS total_quizzes,
    ROUND(COUNT(DISTINCT CASE WHEN q.quiz_passed = 1 THEN q.quiz_id END) * 1.0 / COUNT(DISTINCT q.quiz_id), 2) AS pass_ratio
FROM 
    course c
JOIN 
    course_stage cs ON c.course_id = cs.course_id
JOIN 
    quiz q ON cs.stage_id = q.stage_id
WHERE 
    c.course_active = 1 AND q.quiz_id IS NOT NULL
GROUP BY 
    c.course_id
ORDER BY 
    pass_ratio DESC;
```

**Model result** (rows: 13, at most 12 shown):

| course_id | passed_quizzes | total_quizzes | pass_ratio |
|---|---|---|---|
| 101 | 6610 | 11309 | {'type': 'decimal', 'value': '0.58'} |
| 6 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |
| 102 | 9705 | 16634 | {'type': 'decimal', 'value': '0.58'} |
| 7 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |
| 110 | 3263 | 5658 | {'type': 'decimal', 'value': '0.58'} |
| 8 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |
| 1 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |
| 10 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |
| 2 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |
| 11 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |
| 3 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |
| 13 | 12786 | 22009 | {'type': 'decimal', 'value': '0.58'} |

**Reference result** (rows: 10, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 13, expected 10.

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 19

**Task:** M1, low-context variant

**Question:** What are the total project metrics for completed projects in each voivodeship?

**Model query:**

```sql
SELECT v.voivodeship_id,
       v.voivodeship_name,
       COUNT(p.project_id) AS completed_projects,
       SUM(p.project_points) AS total_project_points
FROM projects p
JOIN schools s ON s.school_id = p.school_id
JOIN voivodeships v ON v.voivodeship_id = s.school_voivodeship_code
WHERE p.project_completed = 1
GROUP BY v.voivodeship_id, v.voivodeship_name
ORDER BY total_project_points DESC;
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_id | voivodeship_name | completed_projects | total_project_points |
|---|---|---|---|
| 24 | śląskie | 142 | 22400.300151705742 |
| 02 | dolnośląskie | 78 | 12780.099968194962 |
| 14 | mazowieckie | 77 | 12053.499980688095 |
| 30 | wielkopolskie | 56 | 8010.200021266937 |
| 32 | zachodniopomorskie | 48 | 7630.300002813339 |
| 10 | łódzkie | 49 | 7134.699986338615 |
| 04 | kujawsko-pomorskie | 46 | 6929.100018501282 |
| 20 | podlaskie | 52 | 6909.600047588348 |
| 18 | podkarpackie | 41 | 6818.799982070923 |
| 16 | opolskie | 38 | 6009.900020599365 |
| 06 | lubelskie | 36 | 5728.699959754944 |
| 12 | małopolskie | 42 | 5688.599994853139 |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** The model returned 4 columns; the expected result has 5.

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 20

**Task:** H3, high-context variant

**Question:** Count the active teachers who have Facebook linked as a single sign-on login provider.

**Model query:**

```sql
SELECT COUNT(*) AS active_facebook_teachers
FROM users
JOIN user_sso ON users.user_id = user_sso.user_id
WHERE users.user_active = 1
  AND user_sso.provider = 'facebook';
```

**Model result** (rows: 1, at most 12 shown):

| active_facebook_teachers |
|---|
| 737 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT u.user_id) |
|---|
| 84 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT u.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT u.user_id) FROM users u INNER JOIN user_sso us ON u.user_id = us.user_id WHERE us.provider = 'facebook' AND u.g_is_teacher = true AND u.user_active = true;
```

## Item 21

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT AVG(T3.point_value), T1.type_name
FROM points_types AS T1
JOIN points_categories AS T2 ON T1.type_category_id = T2.category_id
JOIN points_projects AS T3 ON T3.point_type_id = T1.type_id
WHERE T3.project_course_id IN (SELECT project_course_id FROM project_course WHERE course_finished_at IS NOT NULL)
GROUP BY T1.type_name
```

**Model result** (rows: 0, at most 12 shown):

(no rows)

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 0, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 22

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT 
    `notification_type`,
    SUM(CASE 
        WHEN `notification_type` = 'teacher' THEN 1 
        ELSE 0 
    END) AS teacher_count,
    SUM(CASE 
        WHEN `notification_type` = 'student' THEN 1 
        ELSE 0 
    END) AS student_count,
    SUM(CASE 
        WHEN `notification_type` = 'teacher' AND `notification_saw` = 1 THEN 1 
        ELSE 0 
    END) AS teacher_read_count,
    SUM(CASE 
        WHEN `notification_type` = 'student' AND `notification_saw` = 1 THEN 1 
        ELSE 0 
    END) AS student_read_count
FROM 
    notifications
WHERE 
    `notification_type` IN ('teacher', 'student')
GROUP BY 
    `notification_type`;
```

**Model result** (rows: 0, at most 12 shown):

(no rows)

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** Different number of rows: model 0, expected 1.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 23

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT p.id AS partner_id, p.name AS partner_name, COUNT(DISTINCT pp.project_id) AS project_count
FROM partners p
JOIN project_partners pp ON p.id = pp.partner_id
GROUP BY p.id, p.name
ORDER BY p.id;
```

**Model result** (rows: 60, at most 12 shown):

| partner_id | partner_name | project_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 24 |
| program012223 | Program partnerski 01 (22/23) | 20 |
| program022223 | Program partnerski 02 (22/23) | 32 |
| program022324 | Program partnerski 02 (23/24) | 21 |
| program032122 | Program partnerski 03 (21/22) | 26 |
| program032223 | Program partnerski 03 (22/23) | 29 |
| program042223 | Program partnerski 04 | 22 |
| program042324 | Program partnerski 04 | 24 |
| program052122 | Program partnerski 05 (21/22) | 29 |
| program052223 | Program partnerski 05 (22/23) | 30 |
| program062223 | Program partnerski 06 (22/23) | 15 |
| program062324 | Program partnerski 06 (23/24) | 22 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 60, expected 55.

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 24

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT 
    AVG(DATEDIFF(project_started_at, project_completed_at)) AS average_days
FROM 
    projects
WHERE 
    project_completed_at IS NOT NULL
    AND project_started_at IS NOT NULL
    AND project_completed_at > DATE_SUB(NOW(), INTERVAL 365 DAY);
```

**Model result** (rows: 1, at most 12 shown):

| average_days |
|---|
| {'type': 'decimal', 'value': '-173.5924'} |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 25

**Task:** H1, high-context variant

**Question:** Count the distinct students who were active members of active projects of type 'project' completed during the 2023/2024 edition.

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.user_id) FROM users AS T1
JOIN projects AS T2 ON T1.user_id = T2.project_owner_user_id
JOIN project_course AS T3 ON T2.project_id = T3.project_id
WHERE T2.project_type = 'project'
AND T2.project_completed = 1
AND T2.project_edition = '2023/2024'
AND T3.member_active = 1
AND T2.project_active = 1
AND T2.project_visible = 1
```

**Model result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT T1.user_id) |
|---|
| 76 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 26

**Task:** M1, high-context variant

**Question:** Calculate the sum of project metrics (beneficiary count, budget, media results, and social media reach) for completed, active projects of type 'project', grouped by the voivodeship of each project's school.

**Model query:**

```sql
SELECT 
    v.voivodeship_name,
    SUM(pd.project_beneficiary) AS total_beneficiaries,
    SUM(pd.project_budget) AS total_budget,
    SUM(pd.project_media_articles_execution) AS total_media_results,
    SUM(pd.project_communication_reach) AS total_social_reach
FROM projects p
JOIN project_data pd ON p.project_id = pd.project_id
JOIN schools s ON p.school_id = s.school_id
JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id
WHERE p.project_completed = 1
  AND p.project_active = 1
  AND p.project_type = 'project'
GROUP BY v.voivodeship_id, v.voivodeship_name;
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_name | total_beneficiaries | total_budget | total_media_results | total_social_reach |
|---|---|---|---|---|
| dolnośląskie | {'type': 'decimal', 'value': '26145'} | {'type': 'decimal', 'value': '631156'} | {'type': 'decimal', 'value': '792'} | {'type': 'decimal', 'value': '1288467'} |
| kujawsko-pomorskie | {'type': 'decimal', 'value': '11558'} | {'type': 'decimal', 'value': '289997'} | {'type': 'decimal', 'value': '397'} | {'type': 'decimal', 'value': '695271'} |
| lubelskie | {'type': 'decimal', 'value': '12940'} | {'type': 'decimal', 'value': '284145'} | {'type': 'decimal', 'value': '316'} | {'type': 'decimal', 'value': '595124'} |
| lubuskie | {'type': 'decimal', 'value': '4768'} | {'type': 'decimal', 'value': '146058'} | {'type': 'decimal', 'value': '223'} | {'type': 'decimal', 'value': '409464'} |
| łódzkie | {'type': 'decimal', 'value': '16472'} | {'type': 'decimal', 'value': '258696'} | {'type': 'decimal', 'value': '542'} | {'type': 'decimal', 'value': '883641'} |
| małopolskie | {'type': 'decimal', 'value': '13633'} | {'type': 'decimal', 'value': '468112'} | {'type': 'decimal', 'value': '452'} | {'type': 'decimal', 'value': '1067834'} |
| mazowieckie | {'type': 'decimal', 'value': '23383'} | {'type': 'decimal', 'value': '726582'} | {'type': 'decimal', 'value': '843'} | {'type': 'decimal', 'value': '1655049'} |
| opolskie | {'type': 'decimal', 'value': '10914'} | {'type': 'decimal', 'value': '280338'} | {'type': 'decimal', 'value': '366'} | {'type': 'decimal', 'value': '473616'} |
| podkarpackie | {'type': 'decimal', 'value': '13087'} | {'type': 'decimal', 'value': '333754'} | {'type': 'decimal', 'value': '384'} | {'type': 'decimal', 'value': '697429'} |
| podlaskie | {'type': 'decimal', 'value': '13698'} | {'type': 'decimal', 'value': '492722'} | {'type': 'decimal', 'value': '639'} | {'type': 'decimal', 'value': '894581'} |
| pomorskie | {'type': 'decimal', 'value': '9382'} | {'type': 'decimal', 'value': '200265'} | {'type': 'decimal', 'value': '292'} | {'type': 'decimal', 'value': '543490'} |
| śląskie | {'type': 'decimal', 'value': '52055'} | {'type': 'decimal', 'value': '1215508'} | {'type': 'decimal', 'value': '1536'} | {'type': 'decimal', 'value': '2688663'} |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** No model column has values matching the expected column: SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach).

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 27

**Task:** M1, low-context variant

**Question:** What are the total project metrics for completed projects in each voivodeship?

**Model query:**

```sql
SELECT 
    v.`voivodeship_id`,
    v.`voivodeship_name`,
    SUM(p.`project_points`) AS total_points
FROM 
    `projects` p
JOIN 
    `schools` s ON p.`school_id` = s.`school_id`
JOIN 
    `voivodeships` v ON s.`school_voivodeship_code` = v.`voivodeship_id`
WHERE 
    p.`project_completed` = 1
GROUP BY 
    v.`voivodeship_id`, v.`voivodeship_name`
ORDER BY 
    v.`voivodeship_id`;
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_id | voivodeship_name | total_points |
|---|---|---|
| 02 | dolnośląskie | 12780.099968194962 |
| 04 | kujawsko-pomorskie | 6929.100018501282 |
| 06 | lubelskie | 5728.699959754944 |
| 08 | lubuskie | 4543.500005722046 |
| 10 | łódzkie | 7134.699986338615 |
| 12 | małopolskie | 5688.599994853139 |
| 14 | mazowieckie | 12053.499980688095 |
| 16 | opolskie | 6009.900020599365 |
| 18 | podkarpackie | 6818.799982070923 |
| 20 | podlaskie | 6909.600047588348 |
| 22 | pomorskie | 4847.30001449585 |
| 24 | śląskie | 22400.300151705742 |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** The model returned 3 columns; the expected result has 5.

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 28

**Task:** H4, high-context variant

**Question:** For active projects of type 'project' that have reached both stages, take the first time each project entered the planning stage (stage 2) and the first time it entered the execution stage (stage 3). Compute the average number of calendar days between these two dates.

**Model query:**

```sql
SELECT AVG(DATEDIFF(f_entry_stage2, f_entry_stage3)) AS average_days_between_stages
FROM (
    SELECT p.project_id,
           ps.stage_created_at AS f_entry_stage2,
           ps2.stage_created_at AS f_entry_stage3
    FROM projects p
    JOIN projects_history ph ON p.project_id = ph.project_id
    JOIN projects_stage ps ON p.project_id = ps.project_id AND ps.stage_id = 2
    JOIN projects_stage ps2 ON p.project_id = ps2.project_id AND ps2.stage_id = 3
    WHERE p.project_active = 1
      AND p.project_visible = 1
      AND ps.stage_current = 1
      AND ps2.stage_current = 1
) AS subquery;
```

**Model result** (rows: 1, at most 12 shown):

| average_days_between_stages |
|---|
| NULL |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 29

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(pp.project_id) AS accepted_projects_count
FROM
    partners p
LEFT JOIN
    project_partners pp ON p.id = pp.partner_id AND pp.moderation_status = 'ACCEPTED'
GROUP BY
    p.id, p.name
ORDER BY
    accepted_projects_count DESC;
```

**Model result** (rows: 60, at most 12 shown):

| partner_id | partner_name | accepted_projects_count |
|---|---|---|
| program022223 | Program partnerski 02 (22/23) | 20 |
| program142324 | Program partnerski 14 (23/24) | 19 |
| program092122 | Program partnerski 09 (21/22) | 18 |
| program032223 | Program partnerski 03 (22/23) | 18 |
| program192122 | Program partnerski 19 (21/22) | 17 |
| program272122 | Program partnerski 27 (21/22) | 17 |
| program112223 | Program partnerski 11 (22/23) | 17 |
| program202223 | Program partnerski 20 | 17 |
| program052223 | Program partnerski 05 (22/23) | 17 |
| program262223 | Program partnerski 26 (22/23) | 16 |
| program052122 | Program partnerski 05 (21/22) | 16 |
| program162223 | Program partnerski 16 | 15 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 60, expected 55.

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 30

**Task:** M1, low-context variant

**Question:** What are the total project metrics for completed projects in each voivodeship?

**Model query:**

```sql
SELECT T2.voivodeship_name, COUNT(*) AS project_count, SUM(T1.project_points) AS total_points
FROM projects AS T1
JOIN schools AS T3 ON T1.school_id = T3.school_id
JOIN voivodeships AS T2 ON T3.school_voivodeship_code = T2.voivodeship_id
WHERE T1.project_completed = 1
GROUP BY T2.voivodeship_name
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_name | project_count | total_points |
|---|---|---|
| dolnośląskie | 78 | 12780.099968194962 |
| kujawsko-pomorskie | 46 | 6929.100018501282 |
| lubelskie | 36 | 5728.699959754944 |
| lubuskie | 25 | 4543.500005722046 |
| mazowieckie | 77 | 12053.499980688095 |
| małopolskie | 42 | 5688.599994853139 |
| opolskie | 38 | 6009.900020599365 |
| podkarpackie | 41 | 6818.799982070923 |
| podlaskie | 52 | 6909.600047588348 |
| pomorskie | 29 | 4847.30001449585 |
| śląskie | 142 | 22400.300151705742 |
| świętokrzyskie | 33 | 5551.800033569336 |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** The model returned 3 columns; the expected result has 5.

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 31

**Task:** H2, low-context variant

**Question:** How many students are there in each city?

**Model query:**

```sql
SELECT 
    s.school_city AS city,
    COUNT(ac.id) AS student_count
FROM 
    ai_contestants ac
JOIN 
    schools s ON ac.school_id = s.school_id
GROUP BY 
    s.school_city
ORDER BY 
    s.school_city;
```

**Model result** (rows: 108, at most 12 shown):

| city | student_count |
|---|---|
| Będzin | 4 |
| Białystok | 2 |
| Bielsko-Biała | 6 |
| Bydgoszcz | 3 |
| Bytom | 4 |
| Chełm | 2 |
| Chorzów | 4 |
| Częstochowa | 4 |
| Dolna Dąbrowa | 1 |
| Dolna Polana | 4 |
| Dolna Wieś | 1 |
| Elbląg | 10 |

**Reference result** (rows: 116, at most 12 shown):

| school_city | COUNT(DISTINCT u.user_id) |
|---|---|
| Będzin | 35 |
| Białystok | 46 |
| Bielsko-Biała | 50 |
| Bydgoszcz | 38 |
| Bytom | 16 |
| Chełm | 19 |
| Chorzów | 38 |
| Częstochowa | 39 |
| Dolna Dąbrowa | 11 |
| Dolna Polana | 22 |
| Dolna Wieś | 15 |
| Elbląg | 43 |

**Automatic comparison:** Different number of rows: model 108, expected 116.

**Reference query:**

```sql
SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
```

## Item 32

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT AVG(DATEDIFF(T2.stage_created_at, T1.project_created_at)) FROM projects AS T1 JOIN projects_stage AS T2 ON T1.project_id = T2.project_id WHERE T2.stage_id = 1;
```

**Model result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(T2.stage_created_at, T1.project_created_at)) |
|---|
| {'type': 'decimal', 'value': '35.6647'} |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 33

**Task:** H1, high-context variant

**Question:** Count the distinct students who were active members of active projects of type 'project' completed during the 2023/2024 edition.

**Model query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) AS distinct_students_count
FROM project_course pc
JOIN projects p ON pc.project_id = p.project_id
JOIN editions e ON p.project_edition = e.id
WHERE e.id = '2023/2024'
  AND p.project_active = 1
  AND p.project_type = 'project'
  AND p.project_completed = 1
  AND pc.member_active = 1;
```

**Model result** (rows: 1, at most 12 shown):

| distinct_students_count |
|---|
| 251 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 34

**Task:** H1, low-context variant

**Question:** How many finalists were there in the 2023/2024 edition?

**Model query:**

```sql
SELECT COUNT(*) FROM projects WHERE project_edition = '2023/2024' AND project_competition = 1
```

**Model result** (rows: 1, at most 12 shown):

| COUNT(*) |
|---|
| 56 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 35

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
GROUP BY e.id;
```

**Model result** (rows: 8, at most 12 shown):

| e_learning_id | active_teachers_completed |
|---|---|
| 1 | 130 |
| 2 | 128 |
| 3 | 145 |
| 4 | 124 |
| 5 | 148 |
| 6 | 129 |
| 7 | 128 |
| 8 | 147 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: name, COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 36

**Task:** H1, low-context variant

**Question:** How many finalists were there in the 2023/2024 edition?

**Model query:**

```sql
SELECT COUNT(*) AS finalist_count
FROM ai_contest_school_ranking;
```

**Model result** (rows: 1, at most 12 shown):

| finalist_count |
|---|
| 60 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 37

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
    n.notification_saw = 1
    AND u.user_active = 1
GROUP BY
    user_type;
```

**Model result** (rows: 2, at most 12 shown):

| user_type | read_notifications_count |
|---|---|
| student | 6169 |
| teacher | 1065 |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** No model column has values matching the expected column: g_is_teacher, COUNT(n.notification_id).

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 38

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT AVG(t1.point_value), t2.type_name
FROM points_projects AS t1
JOIN points_types AS t2 ON t1.point_type_id = t2.type_id
WHERE t1.project_id IN (SELECT project_id FROM projects WHERE project_completed = 1)
GROUP BY t2.type_name
```

**Model result** (rows: 61, at most 12 shown):

| AVG(t1.point_value) | type_name |
|---|---|
| 24.15050002336502 | Typ punktów 1 |
| 22.32416678269704 | Typ punktów 10 |
| 21.466268518077793 | Typ punktów 11 |
| 22.290000200271606 | Typ punktów 12 |
| 20.52400008440018 | Typ punktów 13 |
| 15.343787841724627 | Typ punktów 14 |
| 20.31464289341654 | Typ punktów 15 |
| 21.404310596400293 | Typ punktów 16 |
| 20.939571458952766 | Typ punktów 17 |
| 21.529531348496675 | Typ punktów 18 |
| 18.108307693554806 | Typ punktów 19 |
| 23.61125018766948 | Typ punktów 2 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 61, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 39

**Task:** M3, high-context variant

**Question:** For each active course, divide the number of passed quizzes by the number of all its quizzes.

**Model query:**

```sql
SELECT 
    c.course_id,
    COUNT(DISTINCT CASE WHEN q.question_type = 'Multiple choice' THEN q.question_id END) AS total_quizzes,
    SUM(CASE WHEN q.question_type = 'Multiple choice' AND qa.answer_valid = 1 THEN 1 ELSE 0 END) AS passed_quizzes
FROM 
    course c
JOIN 
    questions q ON c.course_id = q.course_id
JOIN 
    questions_answers qa ON q.question_id = qa.question_id
JOIN 
    course_stage cs ON c.course_id = cs.course_id AND cs.stage_id = 1  -- Assuming stage_id = 1 for quizzes
WHERE 
    c.course_active = 1
    AND q.question_type = 'Multiple choice'
GROUP BY 
    c.course_id;
```

**Model result** (rows: 0, at most 12 shown):

(no rows)

**Reference result** (rows: 10, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 0, expected 10.

**Reference query:**

```sql
SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
```

## Item 40

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT
    pc.category_name,
    AVG(pp.point_value) AS average_points
FROM
    points_projects pp
JOIN
    points_types pt ON pp.point_type_id = pt.type_id
JOIN
    points_categories pc ON pt.type_category_id = pc.category_id
JOIN
    projects p ON pp.project_id = p.project_id
WHERE
    p.project_completed = 1
GROUP BY
    pc.category_id, pc.category_name;
```

**Model result** (rows: 25, at most 12 shown):

| category_name | average_points |
|---|---|
| Kategoria punktowa 1 | 19.386000084877015 |
| Kategoria punktowa 2 | 22.98651506322803 |
| Kategoria punktowa 3 | 23.17672421397834 |
| Kategoria punktowa 4 | 21.001923107183895 |
| Kategoria punktowa 5 | 22.951399984359742 |
| Kategoria punktowa 6 | 20.91210515039009 |
| Kategoria punktowa 7 | 20.39496047600456 |
| Kategoria punktowa 8 | 20.987557856506005 |
| Kategoria punktowa 9 | 21.615799993409052 |
| Kategoria punktowa 10 | 22.078910862651988 |
| Kategoria punktowa 11 | 21.20527137157529 |
| Kategoria punktowa 12 | 18.933846129311455 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 25, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 41

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT COUNT(*) FROM projects_prizes WHERE project_id IN (SELECT project_id FROM projects WHERE project_mentor_user_id IS NOT NULL)
UNION ALL
SELECT COUNT(*) FROM projects_prizes WHERE project_id IN (SELECT project_id FROM projects WHERE project_mentor_user_id IS NULL)
```

**Model result** (rows: 2, at most 12 shown):

| COUNT(*) |
|---|
| 0 |
| 387 |

**Reference result** (rows: 2, at most 12 shown):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Automatic comparison:** The model returned 1 columns; the expected result has 3.

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 42

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT pc.category_id,
       pc.category_name,
       AVG(t.total_points) AS avg_points_per_project
FROM (
    SELECT pt.type_category_id AS category_id,
           pp.project_id,
           SUM(pp.point_value) AS total_points
    FROM points_projects pp
    JOIN projects p ON p.project_id = pp.project_id
    JOIN points_types pt ON pt.type_id = pp.point_type_id
    WHERE p.project_completed = 1
    GROUP BY pt.type_category_id, pp.project_id
) t
JOIN points_categories pc ON pc.category_id = t.category_id
GROUP BY pc.category_id, pc.category_name
ORDER BY pc.category_id;
```

**Model result** (rows: 25, at most 12 shown):

| category_id | category_name | avg_points_per_project |
|---|---|---|
| 1 | Kategoria punktowa 1 | 19.714576357502047 |
| 2 | Kategoria punktowa 2 | 24.08111101861984 |
| 3 | Kategoria punktowa 3 | 24.004464364477567 |
| 4 | Kategoria punktowa 4 | 21.55460529421505 |
| 5 | Kategoria punktowa 5 | 22.951399984359742 |
| 6 | Kategoria punktowa 6 | 21.672545337677 |
| 7 | Kategoria punktowa 7 | 25.86428571643686 |
| 8 | Kategoria punktowa 8 | 30.966716496166644 |
| 9 | Kategoria punktowa 9 | 28.609147050100216 |
| 10 | Kategoria punktowa 10 | 24.86955387131432 |
| 11 | Kategoria punktowa 11 | 22.98722694901859 |
| 12 | Kategoria punktowa 12 | 21.300576895475388 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 25, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 43

**Task:** H2, low-context variant

**Question:** How many students are there in each city?

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.user_id), T2.city_name
FROM users AS T1
JOIN schools AS T3 ON T1.user_school_id = T3.school_id
JOIN city AS T2 ON T3.school_city = T2.city_id
GROUP BY T2.city_name
```

**Model result** (rows: 0, at most 12 shown):

(no rows)

**Reference result** (rows: 116, at most 12 shown):

| school_city | COUNT(DISTINCT u.user_id) |
|---|---|
| Będzin | 35 |
| Białystok | 46 |
| Bielsko-Biała | 50 |
| Bydgoszcz | 38 |
| Bytom | 16 |
| Chełm | 19 |
| Chorzów | 38 |
| Częstochowa | 39 |
| Dolna Dąbrowa | 11 |
| Dolna Polana | 22 |
| Dolna Wieś | 15 |
| Elbląg | 43 |

**Automatic comparison:** Different number of rows: model 0, expected 116.

**Reference query:**

```sql
SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
```

## Item 44

**Task:** M1, low-context variant

**Question:** What are the total project metrics for completed projects in each voivodeship?

**Model query:**

```sql
SELECT
    v.voivodeship_name,
    COUNT(DISTINCT p.project_id) AS total_projects,
    SUM(COALESCE(pd.project_beneficiary, 0)) AS total_beneficiaries,
    SUM(COALESCE(pd.project_budget, 0)) AS total_budget,
    SUM(COALESCE(pd.project_communication_reach, 0)) AS total_communication_reach,
    SUM(COALESCE(pd.project_jobs_count_execution, 0)) AS total_jobs,
    SUM(COALESCE(pd.project_partners_count_execution, 0)) AS total_partners,
    SUM(COALESCE(pd.project_media_articles_execution, 0)) AS total_media_articles
FROM
    projects p
JOIN
    schools s ON p.school_id = s.school_id
JOIN
    voivodeships v ON s.school_voivodeship_code = v.voivodeship_id
LEFT JOIN
    project_data pd ON p.project_id = pd.project_id
WHERE
    p.project_completed = 1
GROUP BY
    v.voivodeship_name
ORDER BY
    v.voivodeship_name;
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_name | total_projects | total_beneficiaries | total_budget | total_communication_reach | total_jobs | total_partners | total_media_articles |
|---|---|---|---|---|---|---|---|
| dolnośląskie | 78 | {'type': 'decimal', 'value': '34300'} | {'type': 'decimal', 'value': '914123'} | {'type': 'decimal', 'value': '1918908'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '1096'} |
| kujawsko-pomorskie | 46 | {'type': 'decimal', 'value': '17986'} | {'type': 'decimal', 'value': '491569'} | {'type': 'decimal', 'value': '1181249'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '657'} |
| lubelskie | 36 | {'type': 'decimal', 'value': '15157'} | {'type': 'decimal', 'value': '386982'} | {'type': 'decimal', 'value': '720587'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '404'} |
| lubuskie | 25 | {'type': 'decimal', 'value': '9929'} | {'type': 'decimal', 'value': '273683'} | {'type': 'decimal', 'value': '680368'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '342'} |
| mazowieckie | 77 | {'type': 'decimal', 'value': '30196'} | {'type': 'decimal', 'value': '933656'} | {'type': 'decimal', 'value': '2085315'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '1076'} |
| małopolskie | 42 | {'type': 'decimal', 'value': '14439'} | {'type': 'decimal', 'value': '510838'} | {'type': 'decimal', 'value': '1146283'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '485'} |
| opolskie | 38 | {'type': 'decimal', 'value': '14776'} | {'type': 'decimal', 'value': '439154'} | {'type': 'decimal', 'value': '681892'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '513'} |
| podkarpackie | 41 | {'type': 'decimal', 'value': '19882'} | {'type': 'decimal', 'value': '497969'} | {'type': 'decimal', 'value': '981313'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '543'} |
| podlaskie | 52 | {'type': 'decimal', 'value': '20828'} | {'type': 'decimal', 'value': '680039'} | {'type': 'decimal', 'value': '1271301'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '809'} |
| pomorskie | 29 | {'type': 'decimal', 'value': '11277'} | {'type': 'decimal', 'value': '287360'} | {'type': 'decimal', 'value': '680422'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '406'} |
| śląskie | 142 | {'type': 'decimal', 'value': '63326'} | {'type': 'decimal', 'value': '1541410'} | {'type': 'decimal', 'value': '3231522'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '1941'} |
| świętokrzyskie | 33 | {'type': 'decimal', 'value': '10980'} | {'type': 'decimal', 'value': '352547'} | {'type': 'decimal', 'value': '947117'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '455'} |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** No model column has values matching the expected column: SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach).

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 45

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT 
    CASE WHEN u.g_is_teacher = 1 THEN 'Teacher' ELSE 'Student' END AS recipient_type,
    COUNT(*) AS notification_count
FROM 
    notifications n
JOIN 
    users u ON n.user_id = u.user_id
WHERE 
    n.notification_saw = 1
    AND u.user_active = 1
GROUP BY 
    recipient_type
ORDER BY 
    recipient_type;
```

**Model result** (rows: 2, at most 12 shown):

| recipient_type | notification_count |
|---|---|
| Student | 6169 |
| Teacher | 1065 |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** Different number of rows: model 2, expected 1.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 46

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT 
    el.id AS e_learning_id,
    el.name AS e_learning_name,
    COUNT(DISTINCT tel.teacher_id) AS completed_teachers_count
FROM e_learnings el
LEFT JOIN teachers_e_learnings tel 
    ON el.id = tel.e_learning_id 
    AND tel.completed_at IS NOT NULL
GROUP BY 
    el.id, 
    el.name;
```

**Model result** (rows: 8, at most 12 shown):

| e_learning_id | e_learning_name | completed_teachers_count |
|---|---|---|
| 1 | Metoda projektu w szkole | 88 |
| 2 | Mentoring uczniów | 90 |
| 3 | Ocenianie kształtujące | 90 |
| 4 | Praca zespołowa | 80 |
| 5 | Komunikacja w projekcie | 104 |
| 6 | Bezpieczeństwo w sieci | 97 |
| 7 | Edukacja ekologiczna | 92 |
| 8 | Przedsiębiorczość | 100 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 47

**Task:** E2, high-context variant

**Question:** For each partner programme, count the active projects of type 'project' that have an active application to that programme with the moderation status 'accepted'.

**Model query:**

```sql
SELECT T1.id, COUNT(DISTINCT T2.project_id) FROM partners AS T1 JOIN project_partners AS T2 ON T1.id = T2.partner_id WHERE T2.active = 1 AND T2.moderation_status = 'accepted' GROUP BY T1.id
```

**Model result** (rows: 55, at most 12 shown):

| id | COUNT(DISTINCT T2.project_id) |
|---|---|
| program012122 | 7 |
| program012223 | 11 |
| program022223 | 17 |
| program022324 | 9 |
| program032122 | 14 |
| program032223 | 15 |
| program042223 | 10 |
| program042324 | 15 |
| program052122 | 15 |
| program052223 | 14 |
| program062223 | 8 |
| program062324 | 8 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pp.project_id).

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 48

**Task:** H1, low-context variant

**Question:** How many finalists were there in the 2023/2024 edition?

**Model query:**

```sql
SELECT COUNT(*) AS finalist_count
FROM ai_contest_school_ranking;
```

**Model result** (rows: 1, at most 12 shown):

| finalist_count |
|---|
| 60 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 49

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT 
    p.id AS partner_id,
    p.name AS partner_name,
    COUNT(DISTINCT pp.project_id) AS accepted_projects_count
FROM partners p
LEFT JOIN project_partners pp 
    ON p.id = pp.partner_id 
    AND pp.moderation_status = 'accepted'
GROUP BY 
    p.id, 
    p.name;
```

**Model result** (rows: 60, at most 12 shown):

| partner_id | partner_name | accepted_projects_count |
|---|---|---|
| program012122 | Program partnerski 01 (21/22) | 8 |
| program012223 | Program partnerski 01 (22/23) | 11 |
| program022223 | Program partnerski 02 (22/23) | 20 |
| program022324 | Program partnerski 02 (23/24) | 10 |
| program032122 | Program partnerski 03 (21/22) | 14 |
| program032223 | Program partnerski 03 (22/23) | 17 |
| program042223 | Program partnerski 04 | 15 |
| program042324 | Program partnerski 04 | 15 |
| program052122 | Program partnerski 05 (21/22) | 16 |
| program052223 | Program partnerski 05 (22/23) | 16 |
| program062223 | Program partnerski 06 (22/23) | 9 |
| program062324 | Program partnerski 06 (23/24) | 12 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 60, expected 55.

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 50

**Task:** H3, low-context variant

**Question:** How many teachers use Facebook to log in?

**Model query:**

```sql
SELECT COUNT(*) FROM users WHERE user_id_fb IS NOT NULL AND g_is_teacher = 1
```

**Model result** (rows: 1, at most 12 shown):

| COUNT(*) |
|---|
| 0 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT u.user_id) |
|---|
| 84 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT u.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT u.user_id) FROM users u INNER JOIN user_sso us ON u.user_id = us.user_id WHERE us.provider = 'facebook' AND u.g_is_teacher = true AND u.user_active = true;
```

## Item 51

**Task:** M2, high-context variant

**Question:** For completed, active projects of type 'project', calculate the average number of points awarded in each active point category.

**Model query:**

```sql
SELECT 
    pt.type_name AS point_category,
    AVG(pp.point_value) AS average_points
FROM 
    projects proj
JOIN 
    points_projects pp ON proj.project_id = pp.project_id
JOIN 
    points_types pt ON pp.point_type_id = pt.type_id
WHERE 
    proj.project_type = 'project'
    AND proj.project_completed = 1
    AND proj.project_active = 1
GROUP BY 
    pt.type_name;
```

**Model result** (rows: 61, at most 12 shown):

| point_category | average_points |
|---|---|
| Typ punktów 1 | 24.00518521114632 |
| Typ punktów 10 | 21.909019741357543 |
| Typ punktów 11 | 20.95741368162221 |
| Typ punktów 12 | 21.90367363910286 |
| Typ punktów 13 | 21.051034569740295 |
| Typ punktów 14 | 15.457118587978815 |
| Typ punktów 15 | 20.38938785572441 |
| Typ punktów 16 | 21.945818450234153 |
| Typ punktów 17 | 20.607627112986677 |
| Typ punktów 18 | 20.65298256539462 |
| Typ punktów 19 | 17.643018868734252 |
| Typ punktów 2 | 22.524038635767422 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 61, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 52

**Task:** M1, high-context variant

**Question:** Calculate the sum of project metrics (beneficiary count, budget, media results, and social media reach) for completed, active projects of type 'project', grouped by the voivodeship of each project's school.

**Model query:**

```sql
SELECT
    v.voivodeship_name AS voivodeship,
    SUM(pd.project_beneficiary) AS total_beneficiaries,
    SUM(pd.project_budget) AS total_budget,
    SUM(pd.project_media_articles_execution) AS total_media_results,
    SUM(pd.project_communication_reach) AS total_social_media_reach
FROM
    projects p
    INNER JOIN project_data pd ON p.project_id = pd.project_id
    INNER JOIN schools s ON p.school_id = s.school_id
    INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id
WHERE
    p.project_active = 1
    AND p.project_completed = 1
    AND p.project_type = 'project'
GROUP BY
    v.voivodeship_name;
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship | total_beneficiaries | total_budget | total_media_results | total_social_media_reach |
|---|---|---|---|---|
| dolnośląskie | {'type': 'decimal', 'value': '26145'} | {'type': 'decimal', 'value': '631156'} | {'type': 'decimal', 'value': '792'} | {'type': 'decimal', 'value': '1288467'} |
| kujawsko-pomorskie | {'type': 'decimal', 'value': '11558'} | {'type': 'decimal', 'value': '289997'} | {'type': 'decimal', 'value': '397'} | {'type': 'decimal', 'value': '695271'} |
| lubelskie | {'type': 'decimal', 'value': '12940'} | {'type': 'decimal', 'value': '284145'} | {'type': 'decimal', 'value': '316'} | {'type': 'decimal', 'value': '595124'} |
| lubuskie | {'type': 'decimal', 'value': '4768'} | {'type': 'decimal', 'value': '146058'} | {'type': 'decimal', 'value': '223'} | {'type': 'decimal', 'value': '409464'} |
| mazowieckie | {'type': 'decimal', 'value': '23383'} | {'type': 'decimal', 'value': '726582'} | {'type': 'decimal', 'value': '843'} | {'type': 'decimal', 'value': '1655049'} |
| małopolskie | {'type': 'decimal', 'value': '13633'} | {'type': 'decimal', 'value': '468112'} | {'type': 'decimal', 'value': '452'} | {'type': 'decimal', 'value': '1067834'} |
| opolskie | {'type': 'decimal', 'value': '10914'} | {'type': 'decimal', 'value': '280338'} | {'type': 'decimal', 'value': '366'} | {'type': 'decimal', 'value': '473616'} |
| podkarpackie | {'type': 'decimal', 'value': '13087'} | {'type': 'decimal', 'value': '333754'} | {'type': 'decimal', 'value': '384'} | {'type': 'decimal', 'value': '697429'} |
| podlaskie | {'type': 'decimal', 'value': '13698'} | {'type': 'decimal', 'value': '492722'} | {'type': 'decimal', 'value': '639'} | {'type': 'decimal', 'value': '894581'} |
| pomorskie | {'type': 'decimal', 'value': '9382'} | {'type': 'decimal', 'value': '200265'} | {'type': 'decimal', 'value': '292'} | {'type': 'decimal', 'value': '543490'} |
| śląskie | {'type': 'decimal', 'value': '52055'} | {'type': 'decimal', 'value': '1215508'} | {'type': 'decimal', 'value': '1536'} | {'type': 'decimal', 'value': '2688663'} |
| świętokrzyskie | {'type': 'decimal', 'value': '7871'} | {'type': 'decimal', 'value': '225288'} | {'type': 'decimal', 'value': '302'} | {'type': 'decimal', 'value': '701662'} |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** No model column has values matching the expected column: SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach).

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 53

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT
    AVG(DATEDIFF(execution.stage_created_at, planning.stage_created_at)) AS avg_days_to_execution
FROM
    projects_stage AS planning
JOIN
    projects_stage AS execution ON planning.project_id = execution.project_id
JOIN
    course_stage AS cs_planning ON planning.stage_id = cs_planning.stage_id
JOIN
    course_stage AS cs_execution ON execution.stage_id = cs_execution.stage_id
WHERE
    cs_planning.stage_name = 'planning'
    AND cs_execution.stage_name = 'execution'
    AND execution.stage_created_at > planning.stage_created_at;
```

**Model result** (rows: 1, at most 12 shown):

| avg_days_to_execution |
|---|
| NULL |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 54

**Task:** H2, low-context variant

**Question:** How many students are there in each city?

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.user_id), T2.city_name
FROM users AS T1
JOIN schools AS T3 ON T1.user_school_id = T3.school_id
JOIN city AS T2 ON T3.school_city = T2.city_id
GROUP BY T2.city_name
```

**Model result** (rows: 0, at most 12 shown):

(no rows)

**Reference result** (rows: 116, at most 12 shown):

| school_city | COUNT(DISTINCT u.user_id) |
|---|---|
| Będzin | 35 |
| Białystok | 46 |
| Bielsko-Biała | 50 |
| Bydgoszcz | 38 |
| Bytom | 16 |
| Chełm | 19 |
| Chorzów | 38 |
| Częstochowa | 39 |
| Dolna Dąbrowa | 11 |
| Dolna Polana | 22 |
| Dolna Wieś | 15 |
| Elbląg | 43 |

**Automatic comparison:** Different number of rows: model 0, expected 116.

**Reference query:**

```sql
SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
```

## Item 55

**Task:** H3, low-context variant

**Question:** How many teachers use Facebook to log in?

**Model query:**

```sql
SELECT COUNT(*)
FROM teachers t
JOIN users u ON t.id = u.user_id
WHERE u.user_id_fb IS NOT NULL AND u.user_id_fb != '';
```

**Model result** (rows: 1, at most 12 shown):

| COUNT(*) |
|---|
| 0 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT u.user_id) |
|---|
| 84 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT u.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT u.user_id) FROM users u INNER JOIN user_sso us ON u.user_id = us.user_id WHERE us.provider = 'facebook' AND u.g_is_teacher = true AND u.user_active = true;
```

## Item 56

**Task:** M1, low-context variant

**Question:** What are the total project metrics for completed projects in each voivodeship?

**Model query:**

```sql
SELECT T1.voivodeship_name, COUNT(*) AS project_count, SUM(T3.project_points) AS total_points
FROM voivodeships AS T1
JOIN schools AS T2 ON T1.voivodeship_id = T2.school_voivodeship_code
JOIN projects AS T3 ON T2.school_id = T3.school_id
WHERE T3.project_completed = 1
GROUP BY T1.voivodeship_name
ORDER BY total_points DESC
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_name | project_count | total_points |
|---|---|---|
| śląskie | 142 | 22400.300151705742 |
| dolnośląskie | 78 | 12780.099968194962 |
| mazowieckie | 77 | 12053.499980688095 |
| wielkopolskie | 56 | 8010.200021266937 |
| zachodniopomorskie | 48 | 7630.300002813339 |
| łódzkie | 49 | 7134.699986338615 |
| kujawsko-pomorskie | 46 | 6929.100018501282 |
| podlaskie | 52 | 6909.600047588348 |
| podkarpackie | 41 | 6818.799982070923 |
| opolskie | 38 | 6009.900020599365 |
| lubelskie | 36 | 5728.699959754944 |
| małopolskie | 42 | 5688.599994853139 |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** The model returned 3 columns; the expected result has 5.

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 57

**Task:** M4, high-context variant

**Question:** Split completed, active projects of type 'project' into two groups: those with at least one supervising teacher whose involvement is active and accepted, and those without. For each group show the number of projects, and the number of projects that received at least one prize.

**Model query:**

```sql
SELECT
    COUNT(*) AS project_count,
    SUM(IF(prize_count > 0, 1, 0)) AS projects_with_prize,
    has_teacher
FROM (
    SELECT
        p.project_id,
        p.project_type,
        p.project_active,
        p.project_completed,
        COUNT(DISTINCT pk.teacher_id) > 0 AS has_teacher,
        COUNT(DISTINCT pp.prize_id) AS prize_count
    FROM projects p
    LEFT JOIN projects_keepers pk ON p.project_id = pk.project_id
    LEFT JOIN projects_prizes pp ON p.project_id = pp.project_id
    WHERE p.project_type = 'project'
    AND p.project_active = 1
    AND p.project_completed = 1
    GROUP BY p.project_id
) AS t1
GROUP BY has_teacher
```

**Model result** (rows: 2, at most 12 shown):

| project_count | projects_with_prize | has_teacher |
|---|---|---|
| 401 | {'type': 'decimal', 'value': '91'} | 0 |
| 641 | {'type': 'decimal', 'value': '135'} | 1 |

**Reference result** (rows: 2, at most 12 shown):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Automatic comparison:** No model column has values matching the expected column: grupa, liczba_projektow, liczba_projektow_z_nagroda.

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 58

**Task:** M2, high-context variant

**Question:** For completed, active projects of type 'project', calculate the average number of points awarded in each active point category.

**Model query:**

```sql
SELECT 
    pt.type_name AS point_category,
    AVG(pp.point_value) AS average_points
FROM 
    projects proj
JOIN 
    points_projects pp ON proj.project_id = pp.project_id
JOIN 
    points_types pt ON pp.point_type_id = pt.type_id
WHERE 
    proj.project_type = 'project'
    AND proj.project_completed = 1
    AND proj.project_active = 1
GROUP BY 
    pt.type_name;
```

**Model result** (rows: 61, at most 12 shown):

| point_category | average_points |
|---|---|
| Typ punktów 1 | 24.00518521114632 |
| Typ punktów 10 | 21.909019741357543 |
| Typ punktów 11 | 20.95741368162221 |
| Typ punktów 12 | 21.90367363910286 |
| Typ punktów 13 | 21.051034569740295 |
| Typ punktów 14 | 15.457118587978815 |
| Typ punktów 15 | 20.38938785572441 |
| Typ punktów 16 | 21.945818450234153 |
| Typ punktów 17 | 20.607627112986677 |
| Typ punktów 18 | 20.65298256539462 |
| Typ punktów 19 | 17.643018868734252 |
| Typ punktów 2 | 22.524038635767422 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 61, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 59

**Task:** M1, low-context variant

**Question:** What are the total project metrics for completed projects in each voivodeship?

**Model query:**

```sql
SELECT v.voivodeship_id,
       v.voivodeship_name,
       COUNT(p.project_id) AS completed_projects,
       SUM(p.project_points) AS total_points,
       SUM(pd.project_beneficiary) AS total_beneficiaries,
       SUM(pd.project_budget) AS total_budget,
       SUM(pd.project_communication_reach) AS total_communication_reach,
       SUM(pd.project_jobs_count_execution) AS total_jobs,
       SUM(pd.project_partners_count_execution) AS total_partners,
       SUM(pd.project_media_articles_execution) AS total_media_articles
FROM projects p
JOIN schools s ON s.school_id = p.school_id
JOIN voivodeships v ON v.voivodeship_id = s.school_voivodeship_code
LEFT JOIN project_data pd ON pd.project_id = p.project_id
WHERE p.project_completed = 1
GROUP BY v.voivodeship_id, v.voivodeship_name
ORDER BY v.voivodeship_name;
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_id | voivodeship_name | completed_projects | total_points | total_beneficiaries | total_budget | total_communication_reach | total_jobs | total_partners | total_media_articles |
|---|---|---|---|---|---|---|---|---|---|
| 02 | dolnośląskie | 78 | 12780.099968194962 | {'type': 'decimal', 'value': '34300'} | {'type': 'decimal', 'value': '914123'} | {'type': 'decimal', 'value': '1918908'} | NULL | NULL | {'type': 'decimal', 'value': '1096'} |
| 04 | kujawsko-pomorskie | 46 | 6929.100018501282 | {'type': 'decimal', 'value': '17986'} | {'type': 'decimal', 'value': '491569'} | {'type': 'decimal', 'value': '1181249'} | NULL | NULL | {'type': 'decimal', 'value': '657'} |
| 06 | lubelskie | 36 | 5728.699959754944 | {'type': 'decimal', 'value': '15157'} | {'type': 'decimal', 'value': '386982'} | {'type': 'decimal', 'value': '720587'} | NULL | NULL | {'type': 'decimal', 'value': '404'} |
| 08 | lubuskie | 25 | 4543.500005722046 | {'type': 'decimal', 'value': '9929'} | {'type': 'decimal', 'value': '273683'} | {'type': 'decimal', 'value': '680368'} | NULL | NULL | {'type': 'decimal', 'value': '342'} |
| 14 | mazowieckie | 77 | 12053.499980688095 | {'type': 'decimal', 'value': '30196'} | {'type': 'decimal', 'value': '933656'} | {'type': 'decimal', 'value': '2085315'} | NULL | NULL | {'type': 'decimal', 'value': '1076'} |
| 12 | małopolskie | 42 | 5688.599994853139 | {'type': 'decimal', 'value': '14439'} | {'type': 'decimal', 'value': '510838'} | {'type': 'decimal', 'value': '1146283'} | NULL | NULL | {'type': 'decimal', 'value': '485'} |
| 16 | opolskie | 38 | 6009.900020599365 | {'type': 'decimal', 'value': '14776'} | {'type': 'decimal', 'value': '439154'} | {'type': 'decimal', 'value': '681892'} | NULL | NULL | {'type': 'decimal', 'value': '513'} |
| 18 | podkarpackie | 41 | 6818.799982070923 | {'type': 'decimal', 'value': '19882'} | {'type': 'decimal', 'value': '497969'} | {'type': 'decimal', 'value': '981313'} | NULL | NULL | {'type': 'decimal', 'value': '543'} |
| 20 | podlaskie | 52 | 6909.600047588348 | {'type': 'decimal', 'value': '20828'} | {'type': 'decimal', 'value': '680039'} | {'type': 'decimal', 'value': '1271301'} | NULL | NULL | {'type': 'decimal', 'value': '809'} |
| 22 | pomorskie | 29 | 4847.30001449585 | {'type': 'decimal', 'value': '11277'} | {'type': 'decimal', 'value': '287360'} | {'type': 'decimal', 'value': '680422'} | NULL | NULL | {'type': 'decimal', 'value': '406'} |
| 24 | śląskie | 142 | 22400.300151705742 | {'type': 'decimal', 'value': '63326'} | {'type': 'decimal', 'value': '1541410'} | {'type': 'decimal', 'value': '3231522'} | NULL | NULL | {'type': 'decimal', 'value': '1941'} |
| 26 | świętokrzyskie | 33 | 5551.800033569336 | {'type': 'decimal', 'value': '10980'} | {'type': 'decimal', 'value': '352547'} | {'type': 'decimal', 'value': '947117'} | NULL | NULL | {'type': 'decimal', 'value': '455'} |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** No model column has values matching the expected column: SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach).

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 60

**Task:** E1, low-context variant

**Question:** How many ongoing projects are there in each topic?

**Model query:**

```sql
SELECT
    pt.topic_name,
    COUNT(p.project_id) AS ongoing_projects_count
FROM
    projects p
JOIN
    project_topic pt ON p.project_topic = pt.topic_id
WHERE
    p.project_active = 1
    AND p.project_visible = 1
    AND p.project_completed = 0
GROUP BY
    pt.topic_name;
```

**Model result** (rows: 8, at most 12 shown):

| topic_name | ongoing_projects_count |
|---|---|
| Edukacja | 130 |
| Ekologia | 128 |
| Integracja | 118 |
| Kultura | 98 |
| Pomoc zwierzętom | 142 |
| Przestrzeń miejska | 120 |
| Sport | 120 |
| Zdrowie | 123 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(*).

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 61

**Task:** H4, high-context variant

**Question:** For active projects of type 'project' that have reached both stages, take the first time each project entered the planning stage (stage 2) and the first time it entered the execution stage (stage 3). Compute the average number of calendar days between these two dates.

**Model query:**

```sql
SELECT AVG(TIMESTAMPDIFF(DAY, planning_stage_start, execution_stage_start)) AS average_days_between_stages
FROM (
    SELECT p.project_id, ps.stage_created_at AS planning_stage_start, ps.stage_created_at AS execution_stage_start
    FROM projects p
    JOIN projects_stage ps ON p.project_id = ps.project_id
    WHERE p.project_type = 'project' AND p.project_active = 1
      AND ps.stage_id = 2
    UNION ALL
    SELECT p.project_id, ps.stage_created_at AS planning_stage_start, ps.stage_created_at AS execution_stage_start
    FROM projects p
    JOIN projects_stage ps ON p.project_id = ps.project_id
    WHERE p.project_type = 'project' AND p.project_active = 1
      AND ps.stage_id = 3
) subquery;
```

**Model result** (rows: 1, at most 12 shown):

| average_days_between_stages |
|---|
| {'type': 'decimal', 'value': '0.0000'} |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 62

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT e.name AS e_learning_name, COUNT(DISTINCT t.id) AS teacher_count
FROM teachers t
JOIN teachers_e_learnings tel ON t.id = tel.teacher_id
JOIN e_learnings e ON tel.e_learning_id = e.id
GROUP BY e.name
ORDER BY teacher_count DESC;
```

**Model result** (rows: 8, at most 12 shown):

| e_learning_name | teacher_count |
|---|---|
| Komunikacja w projekcie | 167 |
| Przedsiębiorczość | 160 |
| Ocenianie kształtujące | 158 |
| Bezpieczeństwo w sieci | 157 |
| Mentoring uczniów | 148 |
| Edukacja ekologiczna | 147 |
| Metoda projektu w szkole | 145 |
| Praca zespołowa | 136 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 63

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT 
    AVG(DATEDIFF(pe.stage_created_at, pp.stage_created_at)) AS avg_days
FROM (
    SELECT project_id, MIN(stage_created_at) AS stage_created_at
    FROM projects_stage
    WHERE stage_id IN (
        SELECT stage_id 
        FROM course_stage 
        WHERE LOWER(stage_name) LIKE '%plan%'
    )
    GROUP BY project_id
) pp
JOIN (
    SELECT project_id, MIN(stage_created_at) AS stage_created_at
    FROM projects_stage
    WHERE stage_id IN (
        SELECT stage_id 
        FROM course_stage 
        WHERE LOWER(stage_name) LIKE '%realiz%' OR LOWER(stage_name) LIKE '%execut%'
    )
    GROUP BY project_id
) pe ON pp.project_id = pe.project_id
WHERE pe.stage_created_at >= pp.stage_created_at;
```

**Model result** (rows: 1, at most 12 shown):

| avg_days |
|---|
| {'type': 'decimal', 'value': '38.8229'} |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 64

**Task:** H1, low-context variant

**Question:** How many finalists were there in the 2023/2024 edition?

**Model query:**

```sql
SELECT COUNT(DISTINCT school_id) AS number_of_finalists
FROM ai_contest_school_ranking
WHERE position <= 3;
```

**Model result** (rows: 1, at most 12 shown):

| number_of_finalists |
|---|
| 3 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 65

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT pc.category_id,
       pc.category_name,
       AVG(t.total_points) AS avg_points_per_project
FROM (
    SELECT pp.project_id,
           pt.type_category_id,
           SUM(pp.point_value) AS total_points
    FROM points_projects pp
    JOIN projects p ON p.project_id = pp.project_id
    JOIN points_types pt ON pt.type_id = pp.point_type_id
    WHERE p.project_completed = 1
    GROUP BY pp.project_id, pt.type_category_id
) t
JOIN points_categories pc ON pc.category_id = t.type_category_id
GROUP BY pc.category_id, pc.category_name
ORDER BY pc.category_id;
```

**Model result** (rows: 25, at most 12 shown):

| category_id | category_name | avg_points_per_project |
|---|---|---|
| 1 | Kategoria punktowa 1 | 19.714576357502047 |
| 2 | Kategoria punktowa 2 | 24.08111101861984 |
| 3 | Kategoria punktowa 3 | 24.004464364477567 |
| 4 | Kategoria punktowa 4 | 21.55460529421505 |
| 5 | Kategoria punktowa 5 | 22.951399984359742 |
| 6 | Kategoria punktowa 6 | 21.672545337677 |
| 7 | Kategoria punktowa 7 | 25.86428571643686 |
| 8 | Kategoria punktowa 8 | 30.966716496166644 |
| 9 | Kategoria punktowa 9 | 28.609147050100216 |
| 10 | Kategoria punktowa 10 | 24.86955387131432 |
| 11 | Kategoria punktowa 11 | 22.98722694901859 |
| 12 | Kategoria punktowa 12 | 21.300576895475388 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 25, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 66

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT 
    SUM(CASE WHEN u.g_is_teacher = 1 THEN 1 ELSE 0 END) AS teacher_read_count,
    SUM(CASE WHEN u.g_is_teacher = 0 THEN 1 ELSE 0 END) AS student_read_count
FROM 
    notifications n
JOIN 
    users u ON n.user_id = u.user_id
WHERE 
    n.notification_saw = 1;
```

**Model result** (rows: 1, at most 12 shown):

| teacher_read_count | student_read_count |
|---|---|
| {'type': 'decimal', 'value': '1205'} | {'type': 'decimal', 'value': '7030'} |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** No model column has values matching the expected column: teachers, students.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 67

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT
    e.id AS course_id,
    e.name AS course_name,
    COUNT(DISTINCT tel.teacher_id) AS teachers_completed_count
FROM
    e_learnings e
LEFT JOIN
    teachers_e_learnings tel ON e.id = tel.e_learning_id AND tel.completed_at IS NOT NULL
GROUP BY
    e.id, e.name
ORDER BY
    teachers_completed_count DESC;
```

**Model result** (rows: 8, at most 12 shown):

| course_id | course_name | teachers_completed_count |
|---|---|---|
| 5 | Komunikacja w projekcie | 104 |
| 8 | Przedsiębiorczość | 100 |
| 6 | Bezpieczeństwo w sieci | 97 |
| 7 | Edukacja ekologiczna | 92 |
| 2 | Mentoring uczniów | 90 |
| 3 | Ocenianie kształtujące | 90 |
| 1 | Metoda projektu w szkole | 88 |
| 4 | Praca zespołowa | 80 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 68

**Task:** H1, low-context variant

**Question:** How many finalists were there in the 2023/2024 edition?

**Model query:**

```sql
SELECT COUNT(DISTINCT p.project_id) AS finalist_count
FROM projects p
JOIN projects_prizes pp ON p.project_id = pp.project_id
WHERE p.project_edition = '2023/2024'
```

**Model result** (rows: 1, at most 12 shown):

| finalist_count |
|---|
| 26 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 69

**Task:** E3, high-context variant

**Question:** Count the notifications that have been read by active users, grouped by whether the recipient is a teacher or a student.

**Model query:**

```sql
SELECT COUNT(*) AS notification_count, 
       CASE WHEN u.g_is_teacher = 1 THEN 'teacher' ELSE 'student' END AS recipient_type
FROM notifications n
JOIN users u ON n.user_id = u.user_id
WHERE n.notification_saw = 1 AND u.user_active = 1
GROUP BY recipient_type;
```

**Model result** (rows: 2, at most 12 shown):

| notification_count | recipient_type |
|---|---|
| 6169 | student |
| 1065 | teacher |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** Different number of rows: model 2, expected 1.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 70

**Task:** H1, high-context variant

**Question:** Count the distinct students who were active members of active projects of type 'project' completed during the 2023/2024 edition.

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.user_id) FROM users AS T1
JOIN projects AS T2 ON T1.user_id = T2.project_owner_user_id
JOIN project_course AS T3 ON T2.project_id = T3.project_id
WHERE T2.project_type = 'project'
AND T2.project_completed = 1
AND T2.project_edition = '2023/2024'
AND T3.member_active = 1
AND T2.project_active = 1
AND T2.project_visible = 1
```

**Model result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT T1.user_id) |
|---|
| 76 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 71

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
    u.g_is_teacher,
    COUNT(*) AS read_notifications_count
FROM
    notifications n
    JOIN users u ON n.user_id = u.user_id
WHERE
    n.notification_saw = 1
GROUP BY
    u.g_is_teacher;
```

**Model result** (rows: 2, at most 12 shown):

| g_is_teacher | read_notifications_count |
|---|---|
| 0 | 7030 |
| 1 | 1205 |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(n.notification_id).

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 72

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT 
  p.project_id,
  p.project_name,
  p.project_type,
  COUNT(CASE WHEN p.mentor IS NOT NULL THEN 1 END) AS has_mentor,
  COUNT(DISTINCT pr.prize_id) AS prize_count,
  COUNT(DISTINCT pr.prize_id) * 100.0 / COUNT(DISTINCT p.project_id) AS prize_percentage
FROM 
  projects p
LEFT JOIN 
  projects_prizes pr ON p.project_id = pr.project_id
GROUP BY 
  p.project_id, p.project_name, p.project_type
HAVING 
  COUNT(DISTINCT pr.prize_id) > 0
ORDER BY 
  prize_percentage DESC;
```

**Model result** (rows: 309, at most 12 shown):

| project_id | project_name | project_type | has_mentor | prize_count | prize_percentage |
|---|---|---|---|---|---|
| 1341 | Projekt 1341 | leader | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 183 | Projekt 183 | mentor | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 120 | Projekt 120 | project | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 3256 | Projekt 3256 | mentor | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 2516 | Projekt 2516 | project | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 2602 | Projekt 2602 | project | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 1112 | Projekt 1112 | ambassador | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 2727 | Projekt 2727 | ambassador | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 3027 | Projekt 3027 | ambassador | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 1126 | Projekt 1126 | project | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 622 | Projekt 622 | project | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |
| 1994 | Projekt 1994 | project | 0 | 2 | {'type': 'decimal', 'value': '200.00000'} |

**Reference result** (rows: 2, at most 12 shown):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Automatic comparison:** Different number of rows: model 309, expected 2.

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 73

**Task:** E4, high-context variant

**Question:** For each e-learning course, count the active teachers who completed it.

**Model query:**

```sql
SELECT
    el.id AS e_learning_id,
    el.name AS e_learning_name,
    COUNT(DISTINCT tel.teacher_id) AS active_teachers_completed
FROM
    e_learnings el
LEFT JOIN
    teachers_e_learnings tel ON el.id = tel.e_learning_id
LEFT JOIN
    users u ON tel.teacher_id = u.user_id AND u.user_active = 1
WHERE
    tel.completed_at IS NOT NULL
GROUP BY
    el.id, el.name
```

**Model result** (rows: 8, at most 12 shown):

| e_learning_id | e_learning_name | active_teachers_completed |
|---|---|---|
| 1 | Metoda projektu w szkole | 88 |
| 2 | Mentoring uczniów | 90 |
| 3 | Ocenianie kształtujące | 90 |
| 4 | Praca zespołowa | 80 |
| 5 | Komunikacja w projekcie | 104 |
| 6 | Bezpieczeństwo w sieci | 97 |
| 7 | Edukacja ekologiczna | 92 |
| 8 | Przedsiębiorczość | 100 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 74

**Task:** M1, low-context variant

**Question:** What are the total project metrics for completed projects in each voivodeship?

**Model query:**

```sql
SELECT T1.voivodeship_name, COUNT(*) AS project_count, SUM(T3.project_points) AS total_points
FROM voivodeships AS T1
JOIN schools AS T2 ON T1.voivodeship_id = T2.school_voivodeship_code
JOIN projects AS T3 ON T2.school_id = T3.school_id
WHERE T3.project_completed = 1
GROUP BY T1.voivodeship_name
ORDER BY total_points DESC
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_name | project_count | total_points |
|---|---|---|
| śląskie | 142 | 22400.300151705742 |
| dolnośląskie | 78 | 12780.099968194962 |
| mazowieckie | 77 | 12053.499980688095 |
| wielkopolskie | 56 | 8010.200021266937 |
| zachodniopomorskie | 48 | 7630.300002813339 |
| łódzkie | 49 | 7134.699986338615 |
| kujawsko-pomorskie | 46 | 6929.100018501282 |
| podlaskie | 52 | 6909.600047588348 |
| podkarpackie | 41 | 6818.799982070923 |
| opolskie | 38 | 6009.900020599365 |
| lubelskie | 36 | 5728.699959754944 |
| małopolskie | 42 | 5688.599994853139 |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** The model returned 3 columns; the expected result has 5.

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 75

**Task:** E2, low-context variant

**Question:** How many projects were accepted into each partner programme?

**Model query:**

```sql
SELECT
    p.name AS partner_name,
    COUNT(pp.project_id) AS accepted_projects_count
FROM
    project_partners pp
JOIN
    partners p ON pp.partner_id = p.id
WHERE
    pp.moderation_status = 'accepted'
GROUP BY
    p.name;
```

**Model result** (rows: 52, at most 12 shown):

| partner_name | accepted_projects_count |
|---|---|
| Program partnerski 01 (21/22) | 9 |
| Program partnerski 01 (22/23) | 11 |
| Program partnerski 02 (22/23) | 20 |
| Program partnerski 02 (23/24) | 10 |
| Program partnerski 03 (21/22) | 14 |
| Program partnerski 03 (22/23) | 18 |
| Program partnerski 04 | 30 |
| Program partnerski 05 (21/22) | 16 |
| Program partnerski 05 (22/23) | 17 |
| Program partnerski 06 (22/23) | 9 |
| Program partnerski 06 (23/24) | 12 |
| Program partnerski 07 (21/22) | 11 |

**Reference result** (rows: 55, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 52, expected 55.

**Reference query:**

```sql
SELECT p.id, COUNT(DISTINCT pp.project_id) FROM partners p INNER JOIN project_partners pp ON p.id = pp.partner_id INNER JOIN projects p2 on pp.project_id = p2.project_id WHERE pp.active = true AND moderation_status = 'accepted' AND p2.project_type = 'project' AND p2.project_active = true GROUP BY p.id;
```

## Item 76

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT pc.category_id,
       pc.category_name,
       AVG(t.total_points) AS avg_points_per_project
FROM (
    SELECT pt.type_category_id AS category_id,
           pp.project_id,
           SUM(pp.point_value) AS total_points
    FROM points_projects pp
    JOIN points_types pt ON pt.type_id = pp.point_type_id
    JOIN projects p ON p.project_id = pp.project_id
    WHERE p.project_completed = 1
    GROUP BY pt.type_category_id, pp.project_id
) t
JOIN points_categories pc ON pc.category_id = t.category_id
GROUP BY pc.category_id, pc.category_name
ORDER BY pc.category_id;
```

**Model result** (rows: 25, at most 12 shown):

| category_id | category_name | avg_points_per_project |
|---|---|---|
| 1 | Kategoria punktowa 1 | 19.714576357502047 |
| 2 | Kategoria punktowa 2 | 24.08111101861984 |
| 3 | Kategoria punktowa 3 | 24.004464364477567 |
| 4 | Kategoria punktowa 4 | 21.55460529421505 |
| 5 | Kategoria punktowa 5 | 22.951399984359742 |
| 6 | Kategoria punktowa 6 | 21.672545337677 |
| 7 | Kategoria punktowa 7 | 25.86428571643686 |
| 8 | Kategoria punktowa 8 | 30.966716496166644 |
| 9 | Kategoria punktowa 9 | 28.609147050100216 |
| 10 | Kategoria punktowa 10 | 24.86955387131432 |
| 11 | Kategoria punktowa 11 | 22.98722694901859 |
| 12 | Kategoria punktowa 12 | 21.300576895475388 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 25, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 77

**Task:** M4, low-context variant

**Question:** Do completed projects with a supervising teacher receive prizes more often than those without one?

**Model query:**

```sql
SELECT
  t.has_teacher,
  COUNT(*) AS completed_projects,
  SUM(t.has_prize) AS prized_projects,
  ROUND(SUM(t.has_prize) / COUNT(*) * 100, 2) AS prize_rate_pct
FROM (
  SELECT
    p.project_id,
    CASE WHEN EXISTS (SELECT 1 FROM projects_keepers k WHERE k.project_id = p.project_id)
         THEN 1 ELSE 0 END AS has_teacher,
    CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id)
         THEN 1 ELSE 0 END AS has_prize
  FROM projects p
  WHERE p.project_completed = 1
) t
GROUP BY t.has_teacher
ORDER BY t.has_teacher DESC;
```

**Model result** (rows: 2, at most 12 shown):

| has_teacher | completed_projects | prized_projects | prize_rate_pct |
|---|---|---|---|
| 1 | 654 | {'type': 'decimal', 'value': '137'} | {'type': 'decimal', 'value': '20.95'} |
| 0 | 702 | {'type': 'decimal', 'value': '172'} | {'type': 'decimal', 'value': '24.50'} |

**Reference result** (rows: 2, at most 12 shown):

| grupa | liczba_projektow | liczba_projektow_z_nagroda |
|---|---|---|
| projekty bez nauczyciela | 481 | 103 |
| projekty z nauczycielem | 561 | 123 |

**Automatic comparison:** No model column has values matching the expected column: grupa, liczba_projektow, liczba_projektow_z_nagroda.

**Reference query:**

```sql
SELECT CASE WHEN EXISTS (SELECT 1 FROM projects_keepers pk WHERE pk.project_id = p.project_id AND pk.moderation_status = 'accepted') THEN 'projekty z nauczycielem' ELSE 'projekty bez nauczyciela' END AS grupa, COUNT(*) AS liczba_projektow, SUM( CASE WHEN EXISTS (SELECT 1 FROM projects_prizes pp WHERE pp.project_id = p.project_id) THEN 1 ELSE 0 END ) AS liczba_projektow_z_nagroda FROM projects p WHERE p.project_active = true AND p.project_type = 'project' AND project_completed_at IS NOT NULL GROUP BY 1;
```

## Item 78

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
  SUM(CASE WHEN u.g_is_teacher = 1 THEN 1 ELSE 0 END) AS teachers_read_notifications,
  SUM(CASE WHEN u.g_is_teacher = 0 THEN 1 ELSE 0 END) AS students_read_notifications
FROM notifications n
JOIN users u ON u.user_id = n.user_id
WHERE n.notification_viewed_at IS NOT NULL;
```

**Model result** (rows: 1, at most 12 shown):

| teachers_read_notifications | students_read_notifications |
|---|---|
| {'type': 'decimal', 'value': '15'} | {'type': 'decimal', 'value': '2672'} |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** Different number of rows: model 1, expected 2.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 79

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT AVG(DATEDIFF(execution.stage_created_at, planning.stage_created_at)) AS avg_days_to_execution
FROM projects_stage planning
JOIN projects_stage execution ON planning.project_id = execution.project_id
WHERE planning.stage_id = 1
  AND execution.stage_id = 2
  AND planning.stage_current = 0
  AND execution.stage_current = 0;
```

**Model result** (rows: 1, at most 12 shown):

| avg_days_to_execution |
|---|
| {'type': 'decimal', 'value': '40.5722'} |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 80

**Task:** H2, high-context variant

**Question:** For each city, count the distinct active students (not teachers), where a student's city is the city of the school they attend.

**Model query:**

```sql
SELECT 
    s.school_city AS city,
    COUNT(DISTINCT a.id) AS distinct_active_students
FROM 
    ai_contestants a
JOIN 
    schools s ON a.school_id = s.school_id
JOIN 
    users u ON a.id = u.user_id
WHERE 
    a.type = 'student'
    AND a.school_id IS NOT NULL
    AND s.school_active = 1
    AND u.user_active = 1
GROUP BY 
    s.school_city;
```

**Model result** (rows: 0, at most 12 shown):

(no rows)

**Reference result** (rows: 116, at most 12 shown):

| school_city | COUNT(DISTINCT u.user_id) |
|---|---|
| Będzin | 35 |
| Białystok | 46 |
| Bielsko-Biała | 50 |
| Bydgoszcz | 38 |
| Bytom | 16 |
| Chełm | 19 |
| Chorzów | 38 |
| Częstochowa | 39 |
| Dolna Dąbrowa | 11 |
| Dolna Polana | 22 |
| Dolna Wieś | 15 |
| Elbląg | 43 |

**Automatic comparison:** Different number of rows: model 0, expected 116.

**Reference query:**

```sql
SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
```

## Item 81

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT e.id, e.name, COUNT(DISTINCT te.teacher_id) AS teachers_completed
FROM e_learnings e
LEFT JOIN teachers_e_learnings te
  ON te.e_learning_id = e.id AND te.completed_at IS NOT NULL
GROUP BY e.id, e.name
ORDER BY teachers_completed DESC;
```

**Model result** (rows: 8, at most 12 shown):

| id | name | teachers_completed |
|---|---|---|
| 5 | Komunikacja w projekcie | 104 |
| 8 | Przedsiębiorczość | 100 |
| 6 | Bezpieczeństwo w sieci | 97 |
| 7 | Edukacja ekologiczna | 92 |
| 2 | Mentoring uczniów | 90 |
| 3 | Ocenianie kształtujące | 90 |
| 1 | Metoda projektu w szkole | 88 |
| 4 | Praca zespołowa | 80 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 82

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
GROUP BY e.id;
```

**Model result** (rows: 8, at most 12 shown):

| e_learning_id | active_teachers_completed |
|---|---|
| 1 | 130 |
| 2 | 128 |
| 3 | 145 |
| 4 | 124 |
| 5 | 148 |
| 6 | 129 |
| 7 | 128 |
| 8 | 147 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: name, COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 83

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
    u.g_is_teacher AS is_teacher,
    COUNT(n.notification_id) AS read_notifications_count
FROM
    notifications n
JOIN
    users u ON n.user_id = u.user_id
WHERE
    n.notification_viewed_at IS NOT NULL
GROUP BY
    u.g_is_teacher;
```

**Model result** (rows: 2, at most 12 shown):

| is_teacher | read_notifications_count |
|---|---|
| 0 | 2672 |
| 1 | 15 |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(n.notification_id).

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 84

**Task:** M1, low-context variant

**Question:** What are the total project metrics for completed projects in each voivodeship?

**Model query:**

```sql
SELECT
    v.voivodeship_name,
    COUNT(DISTINCT p.project_id) AS completed_projects_count,
    SUM(pd.project_budget) AS total_budget,
    SUM(pd.project_communication_reach) AS total_communication_reach,
    SUM(pd.project_jobs_count_execution) AS total_jobs_count,
    SUM(pd.project_partners_count_execution) AS total_partners_count
FROM
    projects p
JOIN
    project_data pd ON p.project_id = pd.project_id
JOIN
    schools s ON p.school_id = s.school_id
JOIN
    voivodeships v ON s.school_voivodeship_code = v.voivodeship_id
WHERE
    p.project_completed = 1
GROUP BY
    v.voivodeship_name
ORDER BY
    completed_projects_count DESC;
```

**Model result** (rows: 16, at most 12 shown):

| voivodeship_name | completed_projects_count | total_budget | total_communication_reach | total_jobs_count | total_partners_count |
|---|---|---|---|---|---|
| śląskie | 142 | {'type': 'decimal', 'value': '1541410'} | {'type': 'decimal', 'value': '3231522'} | NULL | NULL |
| dolnośląskie | 78 | {'type': 'decimal', 'value': '914123'} | {'type': 'decimal', 'value': '1918908'} | NULL | NULL |
| mazowieckie | 77 | {'type': 'decimal', 'value': '933656'} | {'type': 'decimal', 'value': '2085315'} | NULL | NULL |
| wielkopolskie | 56 | {'type': 'decimal', 'value': '767242'} | {'type': 'decimal', 'value': '1241253'} | NULL | NULL |
| podlaskie | 52 | {'type': 'decimal', 'value': '680039'} | {'type': 'decimal', 'value': '1271301'} | NULL | NULL |
| łódzkie | 49 | {'type': 'decimal', 'value': '408217'} | {'type': 'decimal', 'value': '1140223'} | NULL | NULL |
| zachodniopomorskie | 48 | {'type': 'decimal', 'value': '561214'} | {'type': 'decimal', 'value': '1116840'} | NULL | NULL |
| kujawsko-pomorskie | 46 | {'type': 'decimal', 'value': '491569'} | {'type': 'decimal', 'value': '1181249'} | NULL | NULL |
| małopolskie | 42 | {'type': 'decimal', 'value': '510838'} | {'type': 'decimal', 'value': '1146283'} | NULL | NULL |
| podkarpackie | 41 | {'type': 'decimal', 'value': '497969'} | {'type': 'decimal', 'value': '981313'} | NULL | NULL |
| opolskie | 38 | {'type': 'decimal', 'value': '439154'} | {'type': 'decimal', 'value': '681892'} | NULL | NULL |
| lubelskie | 36 | {'type': 'decimal', 'value': '386982'} | {'type': 'decimal', 'value': '720587'} | NULL | NULL |

**Reference result** (rows: 16, at most 12 shown):

| voivodeship_name | SUM(pd.project_budget) | SUM(pd.project_beneficiary) | SUM(pd.project_media_articles_execution) | SUM(pd.project_communication_reach) |
|---|---|---|---|---|
| dolnośląskie | 1058269 | 41339 | 1328 | 1938877 |
| kujawsko-pomorskie | 628842 | 23067 | 702 | 1270633 |
| lubelskie | 417657 | 17622 | 433 | 840722 |
| lubuskie | 279373 | 8862 | 352 | 629737 |
| mazowieckie | 1079228 | 37914 | 1410 | 2466960 |
| małopolskie | 836401 | 27869 | 929 | 1876048 |
| opolskie | 455838 | 19311 | 668 | 718504 |
| podkarpackie | 489408 | 20660 | 703 | 1177938 |
| podlaskie | 754492 | 21990 | 986 | 1260233 |
| pomorskie | 494714 | 23655 | 591 | 1238594 |
| śląskie | 2091601 | 85661 | 2615 | 4411444 |
| świętokrzyskie | 487451 | 16741 | 694 | 1136560 |

**Automatic comparison:** No model column has values matching the expected column: SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach).

**Reference query:**

```sql
SELECT v.voivodeship_name, SUM(pd.project_budget), SUM(pd.project_beneficiary), SUM(pd.project_media_articles_execution), SUM(pd.project_communication_reach) FROM projects p INNER JOIN project_data pd ON p.project_id = pd.project_id INNER JOIN schools s ON pd.school_id = s.school_id INNER JOIN voivodeships v ON s.school_voivodeship_code = v.voivodeship_id WHERE p.project_active = 1 AND p.project_type = 'project' AND p.project_completed_at IS NOT NULL GROUP BY v.voivodeship_name;
```

## Item 85

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.teacher_id), T2.id FROM teachers_e_learnings AS T1
JOIN e_learnings AS T2 ON T1.e_learning_id = T2.id
WHERE T1.completed_at IS NOT NULL
GROUP BY T2.id
```

**Model result** (rows: 8, at most 12 shown):

| COUNT(DISTINCT T1.teacher_id) | id |
|---|---|
| 88 | 1 |
| 90 | 2 |
| 90 | 3 |
| 80 | 4 |
| 104 | 5 |
| 97 | 6 |
| 92 | 7 |
| 100 | 8 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: name, COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 86

**Task:** H2, low-context variant

**Question:** How many students are there in each city?

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.user_id), T2.city_name
FROM users AS T1
JOIN schools AS T3 ON T1.user_school_id = T3.school_id
JOIN city AS T2 ON T3.school_city = T2.city_id
GROUP BY T2.city_name
```

**Model result** (rows: 0, at most 12 shown):

(no rows)

**Reference result** (rows: 116, at most 12 shown):

| school_city | COUNT(DISTINCT u.user_id) |
|---|---|
| Będzin | 35 |
| Białystok | 46 |
| Bielsko-Biała | 50 |
| Bydgoszcz | 38 |
| Bytom | 16 |
| Chełm | 19 |
| Chorzów | 38 |
| Częstochowa | 39 |
| Dolna Dąbrowa | 11 |
| Dolna Polana | 22 |
| Dolna Wieś | 15 |
| Elbląg | 43 |

**Automatic comparison:** Different number of rows: model 0, expected 116.

**Reference query:**

```sql
SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
```

## Item 87

**Task:** H2, low-context variant

**Question:** How many students are there in each city?

**Model query:**

```sql
SELECT s.school_city,
       SUM(s.school_students_count) AS students_count
FROM schools s
GROUP BY s.school_city
ORDER BY students_count DESC;
```

**Model result** (rows: 116, at most 12 shown):

| school_city | students_count |
|---|---|
| Toruń | {'type': 'decimal', 'value': '0'} |
| Gdańsk | {'type': 'decimal', 'value': '0'} |
| Włocławek | {'type': 'decimal', 'value': '0'} |
| Katowice | {'type': 'decimal', 'value': '0'} |
| Leszno | {'type': 'decimal', 'value': '0'} |
| Opole | {'type': 'decimal', 'value': '0'} |
| Siemianowice Śląskie | {'type': 'decimal', 'value': '0'} |
| Tychy | {'type': 'decimal', 'value': '0'} |
| Gdynia | {'type': 'decimal', 'value': '0'} |
| Zabrze | {'type': 'decimal', 'value': '0'} |
| Kędzierzyn-Koźle | {'type': 'decimal', 'value': '0'} |
| Lublin | {'type': 'decimal', 'value': '0'} |

**Reference result** (rows: 116, at most 12 shown):

| school_city | COUNT(DISTINCT u.user_id) |
|---|---|
| Będzin | 35 |
| Białystok | 46 |
| Bielsko-Biała | 50 |
| Bydgoszcz | 38 |
| Bytom | 16 |
| Chełm | 19 |
| Chorzów | 38 |
| Częstochowa | 39 |
| Dolna Dąbrowa | 11 |
| Dolna Polana | 22 |
| Dolna Wieś | 15 |
| Elbląg | 43 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT u.user_id).

**Reference query:**

```sql
SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
```

## Item 88

**Task:** H3, low-context variant

**Question:** How many teachers use Facebook to log in?

**Model query:**

```sql
SELECT COUNT(*) FROM users WHERE user_id_fb IS NOT NULL AND g_is_teacher = 1
```

**Model result** (rows: 1, at most 12 shown):

| COUNT(*) |
|---|
| 0 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT u.user_id) |
|---|
| 84 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT u.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT u.user_id) FROM users u INNER JOIN user_sso us ON u.user_id = us.user_id WHERE us.provider = 'facebook' AND u.g_is_teacher = true AND u.user_active = true;
```

## Item 89

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT AVG(DATEDIFF(execution.entry_time, planning.entry_time)) AS avg_days_planning_to_execution
FROM (
    SELECT ps1.project_id, ps1.stage_created_at AS entry_time
    FROM projects_stage ps1
    JOIN course_stage cs1 ON ps1.stage_id = cs1.stage_id
    WHERE cs1.stage_name = 'planning'
) AS planning
JOIN (
    SELECT ps2.project_id, ps2.stage_created_at AS entry_time
    FROM projects_stage ps2
    JOIN course_stage cs2 ON ps2.stage_id = cs2.stage_id
    WHERE cs2.stage_name = 'execution'
) AS execution ON planning.project_id = execution.project_id
```

**Model result** (rows: 1, at most 12 shown):

| avg_days_planning_to_execution |
|---|
| NULL |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 90

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT 
    COUNT(DISTINCT CASE WHEN user_id IN (SELECT user_id FROM users WHERE user_accept_5 = 1) THEN user_id END) AS teacher_notifications,
    COUNT(DISTINCT CASE WHEN user_id IN (SELECT user_id FROM users WHERE user_accept_5 = 0) THEN user_id END) AS student_notifications
FROM 
    notifications
WHERE 
    notification_type = 'system'
    AND notification_saw = 1
```

**Model result** (rows: 1, at most 12 shown):

| teacher_notifications | student_notifications |
|---|---|
| 0 | 0 |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** No model column has values matching the expected column: teachers, students.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 91

**Task:** H4, low-context variant

**Question:** On average, how many days does it take a project to move from the planning stage to the execution stage?

**Model query:**

```sql
SELECT 
    AVG(DATEDIFF(e.stage_created_at, p.stage_created_at)) AS avg_days
FROM (
    SELECT ps.project_id, MIN(ps.stage_created_at) AS stage_created_at
    FROM projects_stage ps
    JOIN course_stage cs ON ps.stage_id = cs.stage_id
    WHERE LOWER(cs.stage_name) LIKE '%plan%'
    GROUP BY ps.project_id
) p
JOIN (
    SELECT ps.project_id, MIN(ps.stage_created_at) AS stage_created_at
    FROM projects_stage ps
    JOIN course_stage cs ON ps.stage_id = cs.stage_id
    WHERE LOWER(cs.stage_name) LIKE '%exec%' OR LOWER(cs.stage_name) LIKE '%realiz%'
    GROUP BY ps.project_id
) e ON p.project_id = e.project_id
WHERE e.stage_created_at >= p.stage_created_at;
```

**Model result** (rows: 1, at most 12 shown):

| avg_days |
|---|
| {'type': 'decimal', 'value': '38.8229'} |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** No model column has values matching the expected column: AVG(DATEDIFF(r.real_date, pl.plan_date)).

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 92

**Task:** E3, low-context variant

**Question:** How many notifications have been read by teachers and how many by students?

**Model query:**

```sql
SELECT
    SUM(CASE WHEN JSON_CONTAINS(user_roles, '"teacher"') THEN 1 ELSE 0 END) AS teacher_read_count,
    SUM(CASE WHEN JSON_CONTAINS(user_roles, '"student"') THEN 1 ELSE 0 END) AS student_read_count
FROM notifications
JOIN users ON notifications.user_id = users.user_id
WHERE notifications.notification_saw = 1;
```

**Model result** (rows: 1, at most 12 shown):

| teacher_read_count | student_read_count |
|---|---|
| {'type': 'decimal', 'value': '0'} | {'type': 'decimal', 'value': '0'} |

**Reference result** (rows: 2, at most 12 shown):

| g_is_teacher | COUNT(n.notification_id) |
|---|---|
| 0 | 2346 |
| 1 | 15 |

**Automatic comparison:** Different number of rows: model 1, expected 2.

**Reference query:**

```sql
SELECT u.g_is_teacher, COUNT(n.notification_id) FROM notifications n INNER JOIN users u ON n.user_id = u.user_id WHERE n.notification_viewed_at IS NOT NULL AND u.user_active = true GROUP BY u.g_is_teacher;
```

## Item 93

**Task:** M2, high-context variant

**Question:** For completed, active projects of type 'project', calculate the average number of points awarded in each active point category.

**Model query:**

```sql
SELECT 
    p.project_id,
    p.project_name,
    p.project_type,
    p.project_active,
    AVG(pp.point_value) AS average_points_per_category
FROM 
    projects p
JOIN 
    projects_stage s ON p.project_id = s.project_id
JOIN 
    points_projects pp ON p.project_id = pp.project_id
JOIN 
    points_categories pc ON pp.point_type_id = pc.category_id
WHERE 
    p.project_type = 'project'
    AND p.project_active = 1
GROUP BY 
    p.project_id, p.project_name, p.project_type, p.project_active;
```

**Model result** (rows: 1495, at most 12 shown):

| project_id | project_name | project_type | project_active | average_points_per_category |
|---|---|---|---|---|
| 3 | Projekt 3 | project | 1 | 35.470001220703125 |
| 4 | Projekt 4 | project | 1 | 1.0 |
| 6 | Projekt 6 | project | 1 | 14.827499985694885 |
| 10 | Projekt 10 | project | 1 | 34.650001525878906 |
| 13 | Projekt 13 | project | 1 | 16.149999618530273 |
| 14 | Projekt 14 | project | 1 | 48.119998931884766 |
| 15 | Projekt 15 | project | 1 | 7.644999980926514 |
| 16 | Projekt 16 | project | 1 | 28.34749984741211 |
| 18 | Projekt 18 | project | 1 | 45.279998779296875 |
| 19 | Projekt 19 | project | 1 | 10.0 |
| 22 | Projekt 22 | project | 1 | 10.855714184897286 |
| 24 | Projekt 24 | project | 1 | 25.55500030517578 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 1495, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 94

**Task:** E1, low-context variant

**Question:** How many ongoing projects are there in each topic?

**Model query:**

```sql
SELECT pt.topic_name, COUNT(p.project_id) AS ongoing_projects_count
FROM projects p
JOIN project_topic pt ON p.project_topic = pt.topic_id
WHERE p.project_active = 1
GROUP BY pt.topic_name
ORDER BY pt.topic_name;
```

**Model result** (rows: 11, at most 12 shown):

| topic_name | ongoing_projects_count |
|---|---|
| Charytatywny | 100 |
| Edukacja | 275 |
| Ekologia | 255 |
| Inny | 106 |
| Integracja | 246 |
| Kultura | 261 |
| Pomoc zwierzętom | 280 |
| Przestrzeń miejska | 223 |
| Sport | 238 |
| temp | 117 |
| Zdrowie | 258 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** Different number of rows: model 11, expected 8.

**Reference query:**

```sql
SELECT pt.topic_name, COUNT(*) FROM projects p INNER JOIN project_topic pt ON p.project_topic = pt.topic_id WHERE p.project_type = 'project' AND p.project_active = 1 AND p.project_completed_at IS NULL GROUP BY pt.topic_name;
```

## Item 95

**Task:** E4, low-context variant

**Question:** How many teachers have completed each e-learning course?

**Model query:**

```sql
SELECT 
    e.id AS e_learning_id,
    e.name AS e_learning_name,
    COUNT(DISTINCT t.id) AS teachers_completed
FROM 
    teachers_e_learnings tel
JOIN 
    e_learnings e ON tel.e_learning_id = e.id
JOIN 
    teachers t ON tel.teacher_id = t.id
WHERE 
    tel.completed_at IS NOT NULL
GROUP BY 
    e.id, e.name
ORDER BY 
    e_learning_id;
```

**Model result** (rows: 8, at most 12 shown):

| e_learning_id | e_learning_name | teachers_completed |
|---|---|---|
| 1 | Metoda projektu w szkole | 88 |
| 2 | Mentoring uczniów | 90 |
| 3 | Ocenianie kształtujące | 90 |
| 4 | Praca zespołowa | 80 |
| 5 | Komunikacja w projekcie | 104 |
| 6 | Bezpieczeństwo w sieci | 97 |
| 7 | Edukacja ekologiczna | 92 |
| 8 | Przedsiębiorczość | 100 |

**Reference result** (rows: 8, at most 12 shown):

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

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT tel.teacher_id).

**Reference query:**

```sql
SELECT el.name, COUNT(DISTINCT tel.teacher_id) FROM e_learnings el INNER JOIN teachers_e_learnings tel on el.id = tel.e_learning_id INNER JOIN users u on tel.teacher_id = u.user_id WHERE u.user_active = true AND tel.completed_at IS NOT NULL GROUP BY el.name;
```

## Item 96

**Task:** M2, low-context variant

**Question:** What is the average number of points awarded to completed projects in each point category?

**Model query:**

```sql
SELECT 
    pc.`category_name` AS `point_category`,
    AVG(pp.`point_value`) AS `average_points`
FROM 
    `points_projects` pp
JOIN 
    `points_types` pt ON pp.`point_type_id` = pt.`type_id`
JOIN 
    `points_categories` pc ON pt.`type_category_id` = pc.`category_id`
JOIN 
    `projects` pr ON pp.`project_id` = pr.`project_id`
WHERE 
    pr.`project_completed` = 1
GROUP BY 
    pc.`category_name`;
```

**Model result** (rows: 25, at most 12 shown):

| point_category | average_points |
|---|---|
| Kategoria punktowa 1 | 19.386000084877015 |
| Kategoria punktowa 10 | 22.078910862651988 |
| Kategoria punktowa 11 | 21.20527137157529 |
| Kategoria punktowa 12 | 18.933846129311455 |
| Kategoria punktowa 19 | 21.332105285242985 |
| Kategoria punktowa 2 | 22.98651506322803 |
| Kategoria punktowa 20 | 21.21693548464006 |
| Kategoria punktowa 21 | 20.407457539590737 |
| Kategoria punktowa 22 | 18.36981475353241 |
| Kategoria punktowa 23 | 19.470972186989254 |
| Kategoria punktowa 24 | 17.96709685940896 |
| Kategoria punktowa 25 | 23.0698484435226 |

**Reference result** (rows: 3, at most 12 shown):

| category_name | AVG(pp.point_value) |
|---|---|
| Kategoria punktowa 7 | 21.558038029489637 |
| Kategoria punktowa 8 | 21.949619398810047 |
| Kategoria punktowa 9 | 21.468109236544922 |

**Automatic comparison:** Different number of rows: model 25, expected 3.

**Reference query:**

```sql
SELECT pc.category_name, AVG(pp.point_value) FROM points_categories pc INNER JOIN points_types pt ON pc.category_id = pt.type_category_id INNER JOIN points_projects pp ON pt.type_id = pp.point_type_id INNER JOIN projects p ON pp.project_id = p.project_id WHERE p.project_completed_at IS NOT NULL AND p.project_active = true AND pt.type_active = true AND p.project_type = 'project' GROUP BY pc.category_name;
```

## Item 97

**Task:** H4, high-context variant

**Question:** For active projects of type 'project' that have reached both stages, take the first time each project entered the planning stage (stage 2) and the first time it entered the execution stage (stage 3). Compute the average number of calendar days between these two dates.

**Model query:**

```sql
SELECT AVG(DATEDIFF(T3.stage_created_at, T2.stage_created_at)) FROM projects AS T1
JOIN projects_stage AS T2 ON T1.project_id = T2.project_id
JOIN projects_stage AS T3 ON T1.project_id = T3.project_id
WHERE T1.project_type = 'project' AND T1.project_active = 1
AND T2.stage_id = 2 AND T3.stage_id = 3
GROUP BY T1.project_id;
```

**Model result** (rows: 1469, at most 12 shown):

| AVG(DATEDIFF(T3.stage_created_at, T2.stage_created_at)) |
|---|
| {'type': 'decimal', 'value': '19.5000'} |
| {'type': 'decimal', 'value': '38.5000'} |
| {'type': 'decimal', 'value': '-2.0000'} |
| {'type': 'decimal', 'value': '81.0000'} |
| {'type': 'decimal', 'value': '21.5000'} |
| {'type': 'decimal', 'value': '16.0000'} |
| {'type': 'decimal', 'value': '34.0000'} |
| {'type': 'decimal', 'value': '38.0000'} |
| {'type': 'decimal', 'value': '51.0000'} |
| {'type': 'decimal', 'value': '69.6667'} |
| {'type': 'decimal', 'value': '15.0000'} |
| {'type': 'decimal', 'value': '16.3333'} |

**Reference result** (rows: 1, at most 12 shown):

| AVG(DATEDIFF(r.real_date, pl.plan_date)) |
|---|
| 38.4445 |

**Automatic comparison:** Different number of rows: model 1469, expected 1.

**Reference query:**

```sql
SELECT AVG(DATEDIFF(r.real_date, pl.plan_date)) FROM projects p JOIN (SELECT project_id, MIN(stage_created_at) AS plan_date FROM projects_stage WHERE stage_id = 2 GROUP BY project_id) pl ON pl.project_id = p.project_id JOIN (SELECT project_id, MIN(stage_created_at) AS real_date FROM projects_stage WHERE stage_id = 3 GROUP BY project_id) r ON r.project_id = p.project_id WHERE p.project_active = 1 AND p.project_type = 'project';
```

## Item 98

**Task:** H1, high-context variant

**Question:** Count the distinct students who were active members of active projects of type 'project' completed during the 2023/2024 edition.

**Model query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) AS distinct_students_count
FROM projects p
JOIN project_course pc ON p.project_id = pc.project_id
WHERE p.project_edition = '2023/2024'
  AND p.project_active = 1
  AND p.project_type = 'project'
  AND p.project_completed = 1
  AND pc.member_active = 1;
```

**Model result** (rows: 1, at most 12 shown):

| distinct_students_count |
|---|
| 251 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT pc.user_id) |
|---|
| 313 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT pc.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT pc.user_id) FROM projects p INNER JOIN project_course pc ON p.project_id = pc.project_id INNER JOIN editions e ON p.project_completed_at BETWEEN e.start_date AND e.end_date WHERE p.project_type = 'project' AND e.id = '2023/2024' AND p.project_completed_at IS NOT NULL AND p.project_active = 1 AND pc.member_active = 1;
```

## Item 99

**Task:** H3, low-context variant

**Question:** How many teachers use Facebook to log in?

**Model query:**

```sql
SELECT COUNT(*) AS facebook_login_teachers
FROM users
JOIN teachers ON users.user_id = teachers.id
WHERE users.user_id_fb IS NOT NULL;
```

**Model result** (rows: 1, at most 12 shown):

| facebook_login_teachers |
|---|
| 0 |

**Reference result** (rows: 1, at most 12 shown):

| COUNT(DISTINCT u.user_id) |
|---|
| 84 |

**Automatic comparison:** No model column has values matching the expected column: COUNT(DISTINCT u.user_id).

**Reference query:**

```sql
SELECT COUNT(DISTINCT u.user_id) FROM users u INNER JOIN user_sso us ON u.user_id = us.user_id WHERE us.provider = 'facebook' AND u.g_is_teacher = true AND u.user_active = true;
```

## Item 100

**Task:** H2, high-context variant

**Question:** For each city, count the distinct active students (not teachers), where a student's city is the city of the school they attend.

**Model query:**

```sql
SELECT COUNT(DISTINCT T1.user_id) FROM users AS T1
JOIN schools AS T2 ON T1.user_school_id = T2.school_id
JOIN city AS T3 ON T2.school_city = T3.city_name
WHERE T1.g_is_teacher = 0 AND T1.user_active = 1
GROUP BY T3.city_id
```

**Model result** (rows: 84, at most 12 shown):

| COUNT(DISTINCT T1.user_id) |
|---|
| 43 |
| 45 |
| 14 |
| 39 |
| 42 |
| 53 |
| 54 |
| 38 |
| 28 |
| 39 |
| 47 |
| 21 |

**Reference result** (rows: 116, at most 12 shown):

| school_city | COUNT(DISTINCT u.user_id) |
|---|---|
| Będzin | 35 |
| Białystok | 46 |
| Bielsko-Biała | 50 |
| Bydgoszcz | 38 |
| Bytom | 16 |
| Chełm | 19 |
| Chorzów | 38 |
| Częstochowa | 39 |
| Dolna Dąbrowa | 11 |
| Dolna Polana | 22 |
| Dolna Wieś | 15 |
| Elbląg | 43 |

**Automatic comparison:** The model returned 1 columns; the expected result has 2.

**Reference query:**

```sql
SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
```
