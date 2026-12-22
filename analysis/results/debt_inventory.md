# Schema-debt inventory (automatic part)

- Tables: 133, columns: 981
- Empty tables (11): course_price_tiers, events_visits, facebook_shares, hr_favorite_alumns, hr_selected_alumns, pitch_contest_requests, project_leader, projects_files, schools_ambassadors_stats, system_notifications, tokens
- Legacy copies of current entities (6): old_files (339 rows), old_prizes (209 rows), old_projects (1442 rows), old_projects_meta (339 rows), old_schools (427 rows), old_users (63 rows)
- Identifier-like columns without a declared FK (25): custom_filters.user_id, custom_filters_tags.custom_filter_id, facebook_shares.share_post_id, files.internal_id, mentors.youtube_welcome_video_id, old_files.file_id_last_year, old_files.file_id_now, old_files.project_id, old_prizes.project_id, old_projects.project_id, old_projects.project_original_id, old_schools.school_id, old_users.user_id, payments.p24_order_id, projects.internal_id, projects_history.project_context_id, projects_history.project_original_id, reason_unsubscribe.communication_history_id, reason_unsubscribe.user_id, schools.school_ext_id, teachers.internal_id, teachers_participating_events.event_id, user_partners.partner_id, user_partners.user_id, users.user_id_fb
- Columns shared by projects and project_data (8): logo_image, project_competition, project_desc, project_format, project_name, project_name_slug, project_topic, school_id
