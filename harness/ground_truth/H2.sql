SELECT s.school_city, COUNT(DISTINCT u.user_id) FROM users u INNER JOIN schools s ON u.user_school_id = s.school_id WHERE u.user_active = true AND u.g_is_teacher = 0 GROUP BY s.school_city;
