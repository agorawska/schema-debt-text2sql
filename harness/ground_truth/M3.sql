SELECT c.course_name, SUM(q.quiz_passed) / COUNT(*) FROM course c INNER JOIN quiz q ON q.course_id = c.course_id WHERE c.course_active = true GROUP BY c.course_name;
