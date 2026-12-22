SELECT COUNT(DISTINCT u.user_id) FROM users u INNER JOIN user_sso us ON u.user_id = us.user_id WHERE us.provider = 'facebook' AND u.g_is_teacher = true AND u.user_active = true;
