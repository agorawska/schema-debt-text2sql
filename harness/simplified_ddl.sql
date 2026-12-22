SET FOREIGN_KEY_CHECKS=0;
CREATE TABLE `ai_contest_school_ranking` (
  `school_id` int NOT NULL,
  `position` int NOT NULL,
  `position_order` int NOT NULL,
  `points` int NOT NULL,
  PRIMARY KEY (`school_id`),
  FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
);
CREATE TABLE `ai_contestants` (
  `id` varchar(26) NOT NULL,
  `full_name` varchar(255) NOT NULL,
  `email` varchar(255) NOT NULL,
  `type` varchar(15) NOT NULL,
  `rules_accept` tinyint(1) NOT NULL,
  `marketing_accept` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  `school_id` int NOT NULL,
  `score` int,
  `completed_at` datetime,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
);
CREATE TABLE `alumn_certificates` (
  `certificate_id` int NOT NULL,
  `certificate_name` varchar(300),
  `info_id` int NOT NULL,
  PRIMARY KEY (`certificate_id`),
  FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`)
);
CREATE TABLE `alumn_education` (
  `education_id` int NOT NULL,
  `info_id` int NOT NULL,
  `school_id` int,
  `school_name` varchar(255) NOT NULL,
  `education_specialization` varchar(255) NOT NULL,
  `education_from_date` datetime,
  `education_to_date` datetime,
  PRIMARY KEY (`education_id`),
  FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`),
  FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
);
CREATE TABLE `alumn_info` (
  `info_id` int NOT NULL,
  `user_id` int NOT NULL,
  `created_at` datetime,
  `updated_at` timestamp NULL,
  `education_profile` varchar(255),
  `industry_work` varchar(255),
  `industry_interest` varchar(255),
  `agree1` tinyint(1) NOT NULL,
  `agree2` tinyint(1) NOT NULL,
  `agree3` tinyint(1) NOT NULL,
  `agree4` tinyint(1) NOT NULL,
  `hide_info` tinyint(1),
  `hide_competences` tinyint(1),
  `hide_info_forced` tinyint(1),
  PRIMARY KEY (`info_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `alumn_interest_industry` (
  `industry_id` int NOT NULL,
  `info_id` int NOT NULL,
  PRIMARY KEY (`industry_id`,`info_id`),
  FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`),
  FOREIGN KEY (`industry_id`) REFERENCES `interest_industries` (`industry_id`)
);
CREATE TABLE `alumn_professional_experience` (
  `experience_id` int NOT NULL,
  `employer_name` varchar(255) NOT NULL,
  `position` varchar(255) NOT NULL,
  `experience_from` datetime,
  `experience_to` datetime,
  `responsibilities` text NOT NULL,
  `info_id` int NOT NULL,
  PRIMARY KEY (`experience_id`),
  FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`)
);
CREATE TABLE `alumn_professional_experience_attribs` (
  `attrib_id` int NOT NULL,
  `attrib_name` varchar(255),
  PRIMARY KEY (`attrib_id`)
);
CREATE TABLE `alumn_professional_experience_user_attribs` (
  `attrib_id` int NOT NULL,
  `info_id` int NOT NULL,
  `attrib_level` int,
  PRIMARY KEY (`attrib_id`,`info_id`),
  FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`),
  FOREIGN KEY (`attrib_id`) REFERENCES `alumn_professional_experience_attribs` (`attrib_id`)
);
CREATE TABLE `alumn_work_industry` (
  `info_id` int NOT NULL,
  `industry_id` int NOT NULL,
  PRIMARY KEY (`info_id`,`industry_id`),
  FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`),
  FOREIGN KEY (`industry_id`) REFERENCES `work_industries` (`industry_id`)
);
CREATE TABLE `article_partners` (
  `id` int NOT NULL,
  `name` varchar(255) NOT NULL,
  `img` varchar(255) NOT NULL,
  `img_alt_text` varchar(255) NOT NULL,
  `description` varchar(255) NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `articles` (
  `article_id` int NOT NULL,
  `article_title` varchar(255) NOT NULL,
  `article_text` text NOT NULL,
  `article_visual` varchar(255) NOT NULL,
  `article_video` varchar(255),
  `article_order` int NOT NULL,
  `article_category` varchar(45) NOT NULL,
  `stage_id` int NOT NULL,
  `course_id` int NOT NULL,
  `article_active` tinyint(1) NOT NULL,
  `partner_id` int,
  PRIMARY KEY (`article_id`),
  FOREIGN KEY (`partner_id`) REFERENCES `article_partners` (`id`),
  FOREIGN KEY (`stage_id`, `course_id`) REFERENCES `course_stage` (`stage_id`, `course_id`)
);
CREATE TABLE `certificate_discounts` (
  `certificate_discount_id` int NOT NULL,
  `certificate_discount_name` varchar(32) NOT NULL,
  `certificate_discount_condition_class` varchar(32) NOT NULL,
  `certificate_discount_value` decimal(10,0),
  `certificate_discount_percent` decimal(10,0),
  `certificate_discount_information` text,
  PRIMARY KEY (`certificate_discount_id`)
);
CREATE TABLE `certificates` (
  `certificate_id` varchar(255) NOT NULL,
  `certificate_name` varchar(255) NOT NULL,
  PRIMARY KEY (`certificate_id`)
);
CREATE TABLE `city` (
  `city_id` int NOT NULL,
  `city_name` varchar(255),
  `city_lat` decimal(11,8),
  `city_lon` decimal(11,8),
  `voivodeship_id` varchar(5) NOT NULL,
  `city_type` varchar(45),
  PRIMARY KEY (`city_id`),
  FOREIGN KEY (`voivodeship_id`) REFERENCES `voivodeships` (`voivodeship_id`)
);
CREATE TABLE `communication_history` (
  `communication_history_id` int NOT NULL,
  `communication_subject` text,
  `communication_body` text NOT NULL,
  `communication_recipients` json NOT NULL,
  `communication_type` varchar(32) NOT NULL,
  `communication_time` datetime NOT NULL,
  PRIMARY KEY (`communication_history_id`)
);
CREATE TABLE `course` (
  `course_id` int NOT NULL,
  `course_category_id` int NOT NULL,
  `course_name` varchar(255) NOT NULL,
  `course_name_slug` varchar(255) NOT NULL,
  `course_level` int NOT NULL,
  `course_active` tinyint(1) NOT NULL,
  `course_base` tinyint(1) NOT NULL,
  `course_base_type` varchar(45),
  `course_duration` varchar(45),
  `certificate_id` varchar(255),
  `course_required` tinyint(1) NOT NULL,
  `course_has_quiz` tinyint(1) NOT NULL,
  `course_quiz_required` tinyint(1) NOT NULL,
  `course_quiz_required_result` varchar(5) NOT NULL,
  `course_desc` text,
  `course_members_min` int,
  `course_members_max` int,
  `course_team_freeze_stage` int,
  `course_partner` varchar(255),
  `course_logo` varchar(255),
  `course_long_desc` text,
  `course_author` text,
  `course_requirements` text,
  `course_recommendations` text,
  `course_certificate_price_desc` text,
  `course_partner_logo` varchar(255),
  `course_order` int NOT NULL,
  `course_color` varchar(255),
  `course_secondary_color` varchar(7),
  `course_new` tinyint(1),
  PRIMARY KEY (`course_id`),
  FOREIGN KEY (`course_base_type`) REFERENCES `course_base_type` (`base_type_name`),
  FOREIGN KEY (`certificate_id`) REFERENCES `certificates` (`certificate_id`),
  FOREIGN KEY (`course_category_id`) REFERENCES `course_category` (`category_id`)
);
CREATE TABLE `course_base_type` (
  `base_type_id` int NOT NULL,
  `base_type_name` varchar(45) NOT NULL,
  `base_type_limit` tinyint(1) NOT NULL,
  PRIMARY KEY (`base_type_id`),
  UNIQUE KEY `base_type_name` (`base_type_name`)
);
CREATE TABLE `course_category` (
  `category_id` int NOT NULL,
  `category_name` varchar(255) NOT NULL,
  PRIMARY KEY (`category_id`)
);
CREATE TABLE `course_constraint` (
  `constraint_id` int NOT NULL,
  `course_id` int NOT NULL,
  `required_course_id` int NOT NULL,
  `constraint_main` tinyint(1),
  PRIMARY KEY (`constraint_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`),
  FOREIGN KEY (`required_course_id`) REFERENCES `course` (`course_id`)
);
CREATE TABLE `course_price` (
  `price_id` int NOT NULL,
  `course_id` int NOT NULL,
  `tier_id` int,
  `course_price` int,
  PRIMARY KEY (`price_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`),
  FOREIGN KEY (`tier_id`) REFERENCES `course_price_tiers` (`tier_id`)
);
CREATE TABLE `course_price_tiers` (
  `tier_id` int NOT NULL,
  `tier_name` varchar(255) NOT NULL,
  PRIMARY KEY (`tier_id`)
);
CREATE TABLE `course_stage` (
  `stage_id` int NOT NULL,
  `course_id` int NOT NULL,
  `stage_name` varchar(45) NOT NULL,
  `course_name_slug` varchar(255) NOT NULL,
  `stage_desc` text NOT NULL,
  `stage_need_confirmation` tinyint(1) NOT NULL,
  `stage_editable_stages` varchar(255) NOT NULL,
  `stage_card_configuration` json NOT NULL,
  `stage_has_quiz` tinyint(1) NOT NULL,
  `stage_has_articles` tinyint(1) NOT NULL,
  `stage_quiz_question_count` int NOT NULL,
  PRIMARY KEY (`stage_id`,`course_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`)
);
CREATE TABLE `custom_filters` (
  `filter_id` int NOT NULL,
  `user_id` int,
  `filter` text NOT NULL,
  `filter_type` varchar(16) NOT NULL,
  `filter_label` varchar(64),
  `filter_default_sorting` varchar(32) NOT NULL,
  `filter_active` tinyint(1) NOT NULL,
  `auth` tinyint(1) NOT NULL,
  `filter_for_communication` tinyint(1) NOT NULL,
  PRIMARY KEY (`filter_id`)
);
CREATE TABLE `custom_filters_tags` (
  `custom_filter_id` int NOT NULL,
  `user_logged_in` tinyint(1) NOT NULL,
  `user_has_project` tinyint(1),
  `project_stage` smallint,
  `project_in_contest` tinyint(1),
  `user_is_alumn` tinyint(1),
  `display_in_main_view` tinyint(1) NOT NULL,
  `custom_filter_hidden` tinyint(1) NOT NULL,
  `applicable_from` char(5) NOT NULL,
  `applicable_till` char(5) NOT NULL,
  `display_order` int NOT NULL,
  `cft_id` int NOT NULL,
  PRIMARY KEY (`cft_id`)
);
CREATE TABLE `e_learnings` (
  `id` int NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` varchar(300) NOT NULL,
  `icon` varchar(50) NOT NULL,
  `benefit` varchar(50) NOT NULL,
  `time` varchar(10) NOT NULL,
  `image_link` varchar(255) NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `editions` (
  `id` varchar(9) NOT NULL,
  `start_date` datetime,
  `end_date` datetime,
  `current` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `email` (
  `email_id` bigint NOT NULL,
  `email_text` text,
  `email_html` text,
  `email_content` text,
  `email_recipient_email` varchar(255) NOT NULL,
  `email_recipient_name` varchar(255) NOT NULL,
  `email_sender_email` varchar(255),
  `email_sender_name` varchar(255),
  `email_subject` varchar(255),
  `email_created_at` datetime NOT NULL,
  `email_sent_at` datetime,
  `email_status` int NOT NULL,
  `email_type` varchar(255) NOT NULL,
  `email_template` varchar(255) NOT NULL,
  `user_id` int,
  `email_params` text,
  PRIMARY KEY (`email_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `email_templates` (
  `email_template_id` int NOT NULL,
  `email_template_slug` varchar(64) NOT NULL,
  `email_template_file` varchar(64) NOT NULL,
  `email_template_required_fields` text NOT NULL,
  `email_template_name` varchar(64) NOT NULL,
  PRIMARY KEY (`email_template_id`)
);
CREATE TABLE `email_tracking` (
  `user_id` int NOT NULL,
  `message_id` int NOT NULL,
  `view` tinyint(1),
  `click` tinyint(1),
  PRIMARY KEY (`user_id`,`message_id`),
  FOREIGN KEY (`message_id`) REFERENCES `communication_history` (`communication_history_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `enea_contest` (
  `id` int NOT NULL,
  `teacher_name` varchar(255) NOT NULL,
  `teacher_subjects_taught` varchar(255) NOT NULL,
  `teacher_phone` varchar(15) NOT NULL,
  `teacher_email` varchar(255) NOT NULL,
  `team_name` varchar(255) NOT NULL,
  `rules_accept` tinyint(1) NOT NULL,
  `conditions_accept` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  `school_id` int,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
);
CREATE TABLE `events_visits` (
  `visit_id` int NOT NULL,
  `visit_created_at` datetime NOT NULL,
  `visit_active` int NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int NOT NULL,
  PRIMARY KEY (`visit_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `exam` (
  `exam_id` int NOT NULL,
  `exam_created_at` datetime NOT NULL,
  `exam_started_at` datetime,
  `exam_finished_at` datetime,
  `exam_will_finish_at` datetime,
  `exam_case_submitted_at` datetime,
  `exam_case_autosubmit` tinyint(1),
  `exam_case_text` text,
  `exam_case_agree` tinyint(1),
  `exam_case_moderated_at` datetime,
  `exam_case_comment` varchar(1000),
  `exam_case_status` tinyint(1),
  `case_id` int,
  `exam_address_street` varchar(255),
  `exam_address_apt_no` varchar(255),
  `exam_address_zip` varchar(255),
  `exam_address_city` varchar(255),
  `exam_address_phone` varchar(255),
  `exam_address_submitted_at` datetime,
  `exam_cert_sent_at` datetime,
  `exam_cert_sent_status` tinyint(1),
  `exam_timeout_notified_at` datetime,
  `course_id` int NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int NOT NULL,
  `exam_deadline` datetime,
  PRIMARY KEY (`exam_id`),
  FOREIGN KEY (`case_id`) REFERENCES `exam_case` (`case_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `exam_case` (
  `case_id` int NOT NULL,
  `course_id` int NOT NULL,
  `case_text` text NOT NULL,
  PRIMARY KEY (`case_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`)
);
CREATE TABLE `exam_quiz` (
  `quiz_id` int NOT NULL,
  `exam_id` int NOT NULL,
  `quiz_created_at` datetime NOT NULL,
  `quiz_result` int,
  `quiz_taken_on` datetime,
  PRIMARY KEY (`quiz_id`),
  FOREIGN KEY (`exam_id`) REFERENCES `exam` (`exam_id`)
);
CREATE TABLE `exam_quiz_answers` (
  `quiz_answer_id` int NOT NULL,
  `answer_id` int,
  `quiz_id` int NOT NULL,
  `question_id` int NOT NULL,
  `answers_order` varchar(255),
  `exam_quiz_answerscol` varchar(45),
  PRIMARY KEY (`quiz_answer_id`),
  FOREIGN KEY (`quiz_id`) REFERENCES `exam_quiz` (`quiz_id`),
  FOREIGN KEY (`question_id`) REFERENCES `questions` (`question_id`),
  FOREIGN KEY (`answer_id`) REFERENCES `questions_answers` (`answer_id`)
);
CREATE TABLE `facebook_shares` (
  `share_id` int NOT NULL,
  `share_post_id` varchar(255) NOT NULL,
  `share_created_at` datetime NOT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`share_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `facebook_template` (
  `identity` int NOT NULL,
  `type` varchar(64) NOT NULL,
  `slug` varchar(255) NOT NULL,
  `content` json NOT NULL,
  `for_linked` tinyint(1) NOT NULL,
  `position` int NOT NULL
);
CREATE TABLE `faq` (
  `faq_id` int NOT NULL,
  `faq_title` varchar(255) NOT NULL,
  `faq_desc` text NOT NULL,
  `faq_category_id` int NOT NULL,
  PRIMARY KEY (`faq_id`),
  FOREIGN KEY (`faq_category_id`) REFERENCES `faq_category` (`category_id`)
);
CREATE TABLE `faq_category` (
  `category_id` int NOT NULL,
  `category_name` varchar(45),
  PRIMARY KEY (`category_id`)
);
CREATE TABLE `feedback` (
  `feedback_id` int NOT NULL,
  `evaluative_user_id` int NOT NULL,
  `evaluated_user_id` int NOT NULL,
  `feedback_created_at` datetime,
  `feedback_finished_at` datetime,
  `feedback_started_at` datetime,
  `feedback_type` varchar(45),
  `project_id` int,
  PRIMARY KEY (`feedback_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`evaluative_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`evaluated_user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `feedback_attributes` (
  `attribute_id` int NOT NULL,
  `attribute_name` varchar(255),
  `attribute_name_self` varchar(255),
  `category_id` int NOT NULL,
  PRIMARY KEY (`attribute_id`),
  FOREIGN KEY (`category_id`) REFERENCES `feedback_attributes_categories` (`category_id`)
);
CREATE TABLE `feedback_attributes_categories` (
  `category_id` int NOT NULL,
  `category_name` varchar(45),
  PRIMARY KEY (`category_id`)
);
CREATE TABLE `feedback_results` (
  `result_id` int NOT NULL,
  `user_id` int,
  `category_id` int NOT NULL,
  `result_value` double NOT NULL,
  `result_self` tinyint(1),
  `feedback_type` varchar(45),
  `feedback_count` int,
  `feedback_complete` tinyint(1),
  `project_id` int,
  PRIMARY KEY (`result_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`category_id`) REFERENCES `feedback_attributes_categories` (`category_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `feedback_user_attributes` (
  `feedback_id` int NOT NULL,
  `attribute_id` int NOT NULL,
  PRIMARY KEY (`feedback_id`,`attribute_id`),
  FOREIGN KEY (`feedback_id`) REFERENCES `feedback` (`feedback_id`),
  FOREIGN KEY (`attribute_id`) REFERENCES `feedback_attributes` (`attribute_id`)
);
CREATE TABLE `files` (
  `file_id` int NOT NULL,
  `internal_id` char(26),
  `file_name` varchar(255) NOT NULL,
  `file_path` varchar(255) NOT NULL,
  `file_name_original` varchar(255) NOT NULL,
  `file_created_at` datetime,
  `user_id` int,
  `file_type` varchar(255),
  `file_role` varchar(255),
  `file_mime` varchar(127),
  PRIMARY KEY (`file_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `hr_favorite_alumns` (
  `favorite_id` int NOT NULL,
  `hr_user_id` int NOT NULL,
  `user_id` int NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`favorite_id`),
  FOREIGN KEY (`hr_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `hr_selected_alumns` (
  `picked_id` int NOT NULL,
  `hr_user_id` int NOT NULL,
  `user_id` int NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`picked_id`),
  FOREIGN KEY (`hr_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `interest_industries` (
  `industry_id` int NOT NULL,
  `industry_name` varchar(255),
  PRIMARY KEY (`industry_id`)
);
CREATE TABLE `invitations` (
  `invitation_id` int NOT NULL,
  `user_id` int NOT NULL,
  `invitation_created_at` datetime NOT NULL,
  `project_id` int,
  `invitation_recipient_mail` varchar(255),
  `invitation_status` tinyint(1) NOT NULL,
  `invitation_registers` int NOT NULL,
  `invitation_token` varchar(255) NOT NULL,
  `invitation_for_campaign` tinyint(1) NOT NULL,
  PRIMARY KEY (`invitation_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `invitations_usage` (
  `usage_id` int NOT NULL,
  `user_id` int NOT NULL,
  `invitation_id` int NOT NULL,
  `usage_created_at` datetime NOT NULL,
  `usage_action_name` varchar(45) NOT NULL,
  `granted_discount` tinyint(1) NOT NULL,
  PRIMARY KEY (`usage_id`),
  FOREIGN KEY (`invitation_id`) REFERENCES `invitations` (`invitation_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `job_offers` (
  `id` int NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` varchar(400) NOT NULL,
  `location` varchar(50) NOT NULL,
  `link` varchar(300) NOT NULL,
  `intern` tinyint(1) NOT NULL,
  `active` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `jobs` (
  `job_id` int NOT NULL,
  `project_id` int NOT NULL,
  `job_name` varchar(255),
  `job_expire_date` date NOT NULL,
  `job_done` tinyint(1) NOT NULL,
  `job_done_in_time` tinyint(1) NOT NULL,
  `job_previous_index` int,
  `status_created_at` datetime NOT NULL,
  PRIMARY KEY (`job_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `landings` (
  `id` int NOT NULL,
  `user_name` varchar(255),
  `user_email` varchar(255) NOT NULL,
  `user_perm` tinyint(1) NOT NULL,
  `user_comment` text,
  `user_city` varchar(255),
  `user_school` varchar(255),
  `form_type` varchar(255),
  `type_teacher_pp` tinyint(1),
  `type_director` tinyint(1),
  `type_parent` tinyint(1),
  `type_pedagogue` tinyint(1),
  `type_teacher` tinyint(1),
  `type_other` tinyint(1),
  `email_send` tinyint(1),
  `email_date` datetime,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `mentors` (
  `id` int NOT NULL,
  `youtube_welcome_video_id` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `migration_version_` (
  `version` bigint NOT NULL,
  `id` int NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `news` (
  `news_id` int NOT NULL,
  `news_title` varchar(255) NOT NULL,
  `news_intro` varchar(1023) NOT NULL,
  `news_text` text NOT NULL,
  `news_date` datetime,
  `news_visual_file_id` int,
  `news_visual` varchar(255),
  `news_link` varchar(255),
  `news_layout` varchar(255) NOT NULL,
  `news_position` int,
  `news_visible` tinyint(1) NOT NULL,
  `news_targeting` json,
  `news_notification` tinyint(1) NOT NULL,
  PRIMARY KEY (`news_id`),
  FOREIGN KEY (`news_visual_file_id`) REFERENCES `files` (`file_id`)
);
CREATE TABLE `newsletter_leads` (
  `id` int NOT NULL,
  `email` varchar(250) NOT NULL,
  `campaign` varchar(100) NOT NULL,
  `data_processing_consent` tinyint(1) NOT NULL,
  `marketing_consent` tinyint(1) NOT NULL,
  `confirmation_token` varchar(32),
  `created_at` datetime NOT NULL,
  `confirmed_at` datetime,
  PRIMARY KEY (`id`)
);
CREATE TABLE `notification` (
  `notification_id` int NOT NULL,
  `notification_name` varchar(255) NOT NULL,
  `notification_template` varchar(200),
  `notification_subject` text NOT NULL,
  `notification_action` json,
  `notification_params` text,
  `notification_type` varchar(255) NOT NULL,
  `notification_create_date` datetime,
  `notification_update_date` datetime,
  PRIMARY KEY (`notification_id`)
);
CREATE TABLE `notifications` (
  `notification_id` int NOT NULL,
  `user_id` int NOT NULL,
  `notification_text` varchar(4096) NOT NULL,
  `notification_action` json,
  `notification_created_at` datetime NOT NULL,
  `notification_viewed_at` datetime,
  `notification_type` varchar(255),
  `notification_saw` tinyint(1) NOT NULL,
  PRIMARY KEY (`notification_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `old_files` (
  `file_id_now` int,
  `file_id_last_year` int,
  `project_id` int
);
CREATE TABLE `old_prizes` (
  `project_id` int,
  `prize_level` int
);
CREATE TABLE `old_projects` (
  `project_id` int,
  `project_original_id` int
);
CREATE TABLE `old_projects_meta` (
  `project_id` int NOT NULL,
  `project_www` varchar(512),
  `project_city` varchar(512),
  PRIMARY KEY (`project_id`)
);
CREATE TABLE `old_schools` (
  `school_id` int,
  `school_name` varchar(512),
  `school_voivodeship` varchar(512),
  `school_voivodeship_code` varchar(512)
);
CREATE TABLE `old_users` (
  `user_id` int,
  `user_email` varchar(255),
  `user_name` varchar(255),
  `user_surname` varchar(255),
  `user_current_email` varchar(255)
);
CREATE TABLE `partners` (
  `id` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `logo` varchar(70) NOT NULL,
  `list_image` varchar(70) NOT NULL,
  `rules` varchar(70) NOT NULL,
  `facebook_link` varchar(255) NOT NULL,
  `color` varchar(7) NOT NULL,
  `description` varchar(150) NOT NULL,
  `deadline` date NOT NULL,
  `disable_enrollment` tinyint(1) NOT NULL,
  `show_on_list` tinyint(1) NOT NULL,
  `enable_on_list` tinyint(1) NOT NULL,
  `profits` json NOT NULL,
  `header` json NOT NULL,
  `offer` json NOT NULL,
  `role` json NOT NULL,
  `how_to_join` json NOT NULL,
  `why` json,
  `next_steps` json,
  `mentors` json,
  `faq` json NOT NULL,
  `additional_form` varchar(255) NOT NULL,
  `logo_alt_text` varchar(255) NOT NULL,
  `list_image_alt_text` varchar(255) NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `partners_page_sections` (
  `id` int NOT NULL,
  `type` varchar(100) NOT NULL,
  `data` json NOT NULL,
  `partner_id` varchar(255) NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`partner_id`) REFERENCES `partners` (`id`)
);
CREATE TABLE `payments` (
  `payment_id` int NOT NULL,
  `user_id` int NOT NULL,
  `payment_status` varchar(45) NOT NULL,
  `payment_created_at` datetime NOT NULL,
  `payment_confirmed_at` datetime,
  `payment_amount` int NOT NULL,
  `payment_item` varchar(45) NOT NULL,
  `payment_token` varchar(45) NOT NULL,
  `payment_redirect_token` varchar(45),
  `payment_handling_info` varchar(2048),
  `p24_order_id` varchar(255),
  `p24_method` varchar(255),
  `p24_statement` varchar(255),
  `payment_virtual_money` int NOT NULL,
  PRIMARY KEY (`payment_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `payments_course` (
  `payment_course_id` int NOT NULL,
  `payment_id` int NOT NULL,
  `course_id` int NOT NULL,
  `project_id` int,
  PRIMARY KEY (`payment_course_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`),
  FOREIGN KEY (`payment_id`) REFERENCES `payments` (`payment_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `phinxlog` (
  `version` bigint NOT NULL,
  `migration_name` varchar(100),
  `start_time` timestamp NULL,
  `end_time` timestamp NULL,
  `breakpoint` tinyint(1) NOT NULL,
  PRIMARY KEY (`version`)
);
CREATE TABLE `pitch_contest_requests` (
  `request_id` int NOT NULL,
  `user_id` int NOT NULL,
  `project_name` varchar(255) NOT NULL,
  `user_email` varchar(255) NOT NULL,
  `yt_link` varchar(255) NOT NULL,
  `user_agree1` tinyint(1) NOT NULL,
  `user_agree2` tinyint(1) NOT NULL,
  `request_made_at` datetime NOT NULL,
  PRIMARY KEY (`request_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `points_categories` (
  `category_id` int NOT NULL,
  `category_name` varchar(255) NOT NULL,
  `category_type` varchar(255) NOT NULL,
  `base_type` varchar(40) NOT NULL,
  `image` varchar(255),
  PRIMARY KEY (`category_id`)
);
CREATE TABLE `points_projects` (
  `point_id` int NOT NULL,
  `project_id` int NOT NULL,
  `point_value` float NOT NULL,
  `point_created_at` datetime NOT NULL,
  `point_type_id` int NOT NULL,
  `point_units` bigint NOT NULL,
  `point_level` int NOT NULL,
  `project_course_id` int,
  PRIMARY KEY (`point_id`),
  FOREIGN KEY (`point_type_id`) REFERENCES `points_types` (`type_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`project_course_id`) REFERENCES `project_course` (`project_course_id`)
);
CREATE TABLE `points_types` (
  `type_id` int NOT NULL,
  `type_name` varchar(255) NOT NULL,
  `type_unit_value` varchar(1024) NOT NULL,
  `type_max_unit` varchar(1024),
  `type_max_points` int,
  `type_category_id` int NOT NULL,
  `type_badge_name` varchar(255) NOT NULL,
  `type_badge_desc` text NOT NULL,
  `type_badge_img` varchar(50) NOT NULL,
  `type_calculation_variant` varchar(50) NOT NULL,
  `course_id` int NOT NULL,
  `type_active` tinyint(1) NOT NULL,
  PRIMARY KEY (`type_id`),
  FOREIGN KEY (`type_category_id`) REFERENCES `points_categories` (`category_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`)
);
CREATE TABLE `prizes` (
  `prize_id` int NOT NULL,
  `prize_level` varchar(255) NOT NULL,
  `prize_level_int` int NOT NULL,
  `prize_desc` text NOT NULL,
  `prize_icon` varchar(255) NOT NULL,
  `prize_edition` varchar(45),
  PRIMARY KEY (`prize_id`)
);
CREATE TABLE `project_ambassador` (
  `project_id` int NOT NULL,
  `ambassador_total_reach` int,
  `ambassador_promotion_supplies` tinyint(1),
  PRIMARY KEY (`project_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `project_course` (
  `project_course_id` int NOT NULL,
  `project_id` int,
  `user_id` int,
  `course_id` int,
  `course_status` int,
  `course_payment_status` varchar(45),
  `member_active` tinyint(1) NOT NULL,
  `course_finished_at` datetime,
  `course_primary` tinyint(1) NOT NULL,
  `member_created_at` datetime NOT NULL,
  PRIMARY KEY (`project_course_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `project_course_article` (
  `article_id` int NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int,
  `seen_at` datetime,
  PRIMARY KEY (`article_id`,`user_id`),
  FOREIGN KEY (`article_id`) REFERENCES `articles` (`article_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `project_course_card` (
  `card_id` int NOT NULL,
  `project_id` int NOT NULL,
  `stage_id` int NOT NULL,
  `course_id` int NOT NULL,
  `card_data` json NOT NULL,
  `card_updated_at` datetime NOT NULL,
  PRIMARY KEY (`card_id`,`stage_id`),
  FOREIGN KEY (`stage_id`, `course_id`) REFERENCES `course_stage` (`stage_id`, `course_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `project_data` (
  `project_id` int NOT NULL,
  `project_beneficiary` int,
  `project_budget` int,
  `project_format` int,
  `project_topic` int,
  `project_desc` varchar(1000),
  `project_desc_long` text,
  `school_id` int,
  `logo_image` int,
  `project_competition` tinyint(1),
  `project_name` varchar(255),
  `project_name_slug` varchar(255),
  `project_communication_reach` int,
  `project_facebook_link` varchar(255),
  `project_video_link` varchar(255),
  `project_beneficiary_planning` bigint,
  `project_budget_planning` bigint,
  `project_budget_other_sources` bigint,
  `project_communication_reach_planning` bigint,
  `project_jobs_count_planning` bigint,
  `project_jobs_count_execution` bigint,
  `project_partners_count_planning` bigint,
  `project_partners_count_execution` bigint,
  `project_reason` bigint,
  `project_media_articles_planning` bigint,
  `project_media_articles_execution` bigint,
  `project_communication_channels_count_planning` int,
  `project_communication_channels_count` int,
  PRIMARY KEY (`project_id`),
  FOREIGN KEY (`project_format`) REFERENCES `project_format` (`format_id`),
  FOREIGN KEY (`project_topic`) REFERENCES `project_topic` (`topic_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`),
  FOREIGN KEY (`logo_image`) REFERENCES `files` (`file_id`)
);
CREATE TABLE `project_format` (
  `format_id` int NOT NULL,
  `format_name` varchar(45) NOT NULL,
  `format_active` tinyint(1) NOT NULL,
  PRIMARY KEY (`format_id`)
);
CREATE TABLE `project_leader` (
  `project_id` int NOT NULL,
  `project_attractions_count` int,
  `project_attenders_count` int,
  `event_name` varchar(255),
  `event_name_slug` varchar(255),
  `event_desc` varchar(1000),
  `event_place` varchar(255),
  `event_fb_link` varchar(255),
  `event_date` datetime,
  `event_name_invite` varchar(255),
  `event_place_invite` varchar(255),
  `event_date_invite` varchar(255),
  `logo_image` varchar(255),
  PRIMARY KEY (`project_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `project_members_invitations` (
  `id` int NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int NOT NULL,
  `response` varchar(50),
  `responded_at` datetime,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `project_members_join_request` (
  `id` int NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int NOT NULL,
  `response` varchar(50),
  `responded_at` datetime,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `project_members_removes` (
  `id` int NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int NOT NULL,
  `reason` varchar(1000) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `project_members_resignations` (
  `id` int NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int NOT NULL,
  `reason` varchar(1000) NOT NULL,
  `created_at` datetime NOT NULL,
  `resolution` varchar(10),
  `responded_at` datetime,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `project_notes` (
  `id` int NOT NULL,
  `project_id` int NOT NULL,
  `note` varchar(1000) NOT NULL,
  `created_at` datetime NOT NULL,
  `created_by` int NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`created_by`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `project_partners` (
  `id` int NOT NULL,
  `project_id` int NOT NULL,
  `partner_id` varchar(15) NOT NULL,
  `phone_no` varchar(255),
  `reg_perm` tinyint(1),
  `active` tinyint(1),
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `moderation_status` varchar(8) NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`partner_id`) REFERENCES `partners` (`id`)
);
CREATE TABLE `project_topic` (
  `topic_id` int NOT NULL,
  `topic_name` varchar(45) NOT NULL,
  `topic_active` tinyint(1) NOT NULL,
  PRIMARY KEY (`topic_id`)
);
CREATE TABLE `projects` (
  `project_id` int NOT NULL,
  `internal_id` char(26),
  `project_owner_user_id` int NOT NULL,
  `project_mentor_user_id` int,
  `project_mentor_project_id` int,
  `project_name` varchar(255),
  `project_name_slug` varchar(255),
  `project_desc` text,
  `project_active` tinyint(1) NOT NULL,
  `project_visible` tinyint(1) NOT NULL,
  `project_type` varchar(45),
  `project_card_editable` tinyint(1) NOT NULL,
  `project_created_at` datetime NOT NULL,
  `project_blocked_at` datetime,
  `project_blocked_by` int,
  `project_completed` tinyint(1) NOT NULL,
  `project_completed_at` datetime,
  `project_deadline` date,
  `project_deadline_prolonged` tinyint(1) NOT NULL,
  `project_started_at` datetime,
  `project_points` float NOT NULL,
  `project_invitation_key` varchar(45) NOT NULL,
  `team_image` varchar(255),
  `logo_image` int,
  `project_partner_user_id` int,
  `project_competition` tinyint(1) NOT NULL,
  `project_topic` int,
  `project_format` int,
  `project_recruit` tinyint(1) NOT NULL,
  `project_stared` tinyint(1) NOT NULL,
  `project_can_join_stage` tinyint(1) NOT NULL,
  `project_can_join_members` tinyint(1) NOT NULL,
  `project_updated_at` datetime,
  `school_id` int,
  `project_edition` varchar(40),
  `mentor` varchar(256),
  `g_normalized_name` varchar(255),
  PRIMARY KEY (`project_id`),
  FOREIGN KEY (`project_type`) REFERENCES `course_base_type` (`base_type_name`),
  FOREIGN KEY (`project_mentor_project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`project_owner_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`project_blocked_by`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`project_mentor_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`project_partner_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`logo_image`) REFERENCES `files` (`file_id`),
  FOREIGN KEY (`project_topic`) REFERENCES `project_topic` (`topic_id`),
  FOREIGN KEY (`project_format`) REFERENCES `project_format` (`format_id`),
  FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
);
CREATE TABLE `projects_files` (
  `file_id` int NOT NULL,
  `project_id` int NOT NULL,
  `file_type` varchar(255) NOT NULL,
  FOREIGN KEY (`file_id`) REFERENCES `files` (`file_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `projects_history` (
  `project_id` int NOT NULL,
  `project_original_id` bigint NOT NULL,
  `project_name` varchar(255) NOT NULL,
  `project_edition` varchar(255) NOT NULL,
  `project_format` varchar(255) NOT NULL,
  `project_topic` varchar(255) NOT NULL,
  `project_active` tinyint(1) NOT NULL,
  `project_visible` tinyint(1) NOT NULL,
  `project_logo_file_id` int,
  `project_wolf` int NOT NULL,
  `project_city` varchar(255) NOT NULL,
  `project_www` varchar(512) NOT NULL,
  `project_context_id` varchar(40),
  `project_desc` text,
  PRIMARY KEY (`project_id`),
  FOREIGN KEY (`project_logo_file_id`) REFERENCES `files` (`file_id`)
);
CREATE TABLE `projects_history_members` (
  `member_id` int NOT NULL,
  `project_id` int NOT NULL,
  `member_active` tinyint(1) NOT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`member_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects_history` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `projects_keepers` (
  `id` int NOT NULL,
  `teacher_id` int NOT NULL,
  `project_id` int NOT NULL,
  `created_at` datetime NOT NULL,
  `moderation_status` varchar(8) NOT NULL,
  `last_updated_at` datetime,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `projects_members_points` (
  `point_id` int NOT NULL,
  `point_value` float NOT NULL,
  `point_created_at` datetime NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int NOT NULL,
  `stage_id` int NOT NULL,
  PRIMARY KEY (`point_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`stage_id`) REFERENCES `course_stage` (`stage_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `projects_prizes` (
  `project_prize_id` int NOT NULL,
  `project_prize_created_at` datetime NOT NULL,
  `project_id` int NOT NULL,
  `prize_id` int NOT NULL,
  PRIMARY KEY (`project_prize_id`),
  FOREIGN KEY (`prize_id`) REFERENCES `prizes` (`prize_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
);
CREATE TABLE `projects_requests` (
  `request_id` int NOT NULL,
  `request_inviting_user_id` int,
  `request_invited_user_id` int,
  `project_id` int,
  `request_created_at` datetime NOT NULL,
  `request_needs_owner_confirmation` tinyint(1) NOT NULL,
  `request_owner_confirmed` tinyint(1),
  `request_needs_invited_confirmation` tinyint(1) NOT NULL,
  `request_invited_confirmed` tinyint(1),
  `request_owner_answered_at` datetime,
  `request_invited_answered_at` datetime,
  `request_active` tinyint(1) NOT NULL,
  `request_course_id` int,
  PRIMARY KEY (`request_id`),
  FOREIGN KEY (`request_course_id`) REFERENCES `course` (`course_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`request_inviting_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`request_invited_user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `projects_stage` (
  `project_stage_id` int NOT NULL,
  `project_id` int NOT NULL,
  `stage_id` int NOT NULL,
  `stage_created_at` datetime NOT NULL,
  `stage_current` tinyint(1) NOT NULL,
  `stage_status` varchar(45) NOT NULL,
  `stage_created_by` int,
  `stage_creator_role` varchar(10),
  PRIMARY KEY (`project_stage_id`),
  FOREIGN KEY (`stage_id`) REFERENCES `course_stage` (`stage_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`stage_created_by`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `questions` (
  `question_id` int NOT NULL,
  `stage_id` int NOT NULL,
  `course_id` int NOT NULL,
  `question_text` varchar(510) NOT NULL,
  `question_type` varchar(45) NOT NULL,
  `question_active` tinyint(1) NOT NULL,
  PRIMARY KEY (`question_id`),
  FOREIGN KEY (`stage_id`, `course_id`) REFERENCES `course_stage` (`stage_id`, `course_id`)
);
CREATE TABLE `questions_answers` (
  `answer_id` int NOT NULL,
  `question_id` int NOT NULL,
  `answer_text` varchar(512) NOT NULL,
  `answer_order` tinyint NOT NULL,
  `answer_valid` tinyint(1) NOT NULL,
  PRIMARY KEY (`answer_id`),
  FOREIGN KEY (`question_id`) REFERENCES `questions` (`question_id`)
);
CREATE TABLE `quiz` (
  `quiz_id` int NOT NULL,
  `user_id` int NOT NULL,
  `project_id` int,
  `stage_id` int NOT NULL,
  `course_id` int NOT NULL,
  `quiz_created_at` datetime NOT NULL,
  `quiz_result` int,
  `quiz_taken_on` datetime,
  `quiz_passed` tinyint(1),
  PRIMARY KEY (`quiz_id`),
  FOREIGN KEY (`stage_id`, `course_id`) REFERENCES `course_stage` (`stage_id`, `course_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `quiz_answers` (
  `quiz_answer_id` int NOT NULL,
  `answer_id` int,
  `quiz_id` int NOT NULL,
  `question_id` int NOT NULL,
  `answers_order` varchar(255),
  PRIMARY KEY (`quiz_answer_id`),
  FOREIGN KEY (`question_id`) REFERENCES `questions` (`question_id`),
  FOREIGN KEY (`answer_id`) REFERENCES `questions_answers` (`answer_id`),
  FOREIGN KEY (`quiz_id`) REFERENCES `quiz` (`quiz_id`)
);
CREATE TABLE `reason_unsubscribe` (
  `identity` int NOT NULL,
  `user_id` int NOT NULL,
  `reason` text NOT NULL,
  `message_type` varchar(128) NOT NULL,
  `unsubscribe_date` date NOT NULL,
  `communication_history_id` int,
  PRIMARY KEY (`identity`)
);
CREATE TABLE `registration_discount_changes` (
  `registration_discount_change_id` int NOT NULL,
  `valid_from` datetime NOT NULL,
  `valid_till` datetime NOT NULL,
  `discount_amount` int NOT NULL,
  `registering_user_text` varchar(128) NOT NULL,
  `inviting_user_text` varchar(128) NOT NULL,
  `wallet_hello_text` varchar(128) NOT NULL,
  `wallet_body_text` text NOT NULL,
  `wallet_bottom_text` text NOT NULL,
  `wallet_avatar_file_id` int,
  PRIMARY KEY (`registration_discount_change_id`),
  FOREIGN KEY (`wallet_avatar_file_id`) REFERENCES `files` (`file_id`)
);
CREATE TABLE `removes` (
  `remove_id` int NOT NULL,
  `remove_reason` text NOT NULL,
  `remove_created_at` datetime NOT NULL,
  `remove_active` tinyint(1) NOT NULL,
  `remove_answered_at` datetime,
  `remove_user_id` int NOT NULL,
  `project_id` int NOT NULL,
  `removing_user_id` int NOT NULL,
  `remove_answer` tinyint(1),
  `current_mentor_user_id` int,
  `current_stage_id` int,
  `course_id` int,
  `include_in_mentor_stats` tinyint(1) NOT NULL,
  PRIMARY KEY (`remove_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`current_stage_id`) REFERENCES `course_stage` (`stage_id`),
  FOREIGN KEY (`remove_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`removing_user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`current_mentor_user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `resignations` (
  `resignation_id` int NOT NULL,
  `resignation_created_at` datetime NOT NULL,
  `resignation_reason` text NOT NULL,
  `project_id` int NOT NULL,
  `user_id` int NOT NULL,
  `new_owner_id` int,
  `resignation_answered_at` datetime,
  `resignation_active` tinyint(1) NOT NULL,
  `resignation_answer` tinyint(1),
  `current_mentor_user_id` int,
  `current_stage_id` int NOT NULL,
  `include_in_mentor_stats` tinyint(1) NOT NULL,
  PRIMARY KEY (`resignation_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`current_stage_id`) REFERENCES `course_stage` (`stage_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`new_owner_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`current_mentor_user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `school_subjects` (
  `id` int NOT NULL,
  `name` varchar(255) NOT NULL,
  `position` int NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `schools` (
  `school_id` int NOT NULL,
  `school_name` varchar(255) NOT NULL,
  `school_lat` varchar(255),
  `school_lng` varchar(255),
  `school_active` tinyint(1) NOT NULL,
  `school_address` varchar(255),
  `school_street` varchar(255),
  `school_apt_no` varchar(255),
  `school_postal_code` varchar(255),
  `school_phone` varchar(255),
  `school_www` varchar(255),
  `school_city` varchar(255) NOT NULL,
  `school_patron` varchar(255),
  `school_ext_id` varchar(255),
  `school_voivodeship_code` varchar(255) NOT NULL,
  `school_commune_code` varchar(255),
  `school_district_code` varchar(255),
  `school_address_for_google` varchar(255),
  `school_type_code` varchar(45),
  `school_complexity_code` varchar(45),
  `school_age_class_code` varchar(45),
  `school_fax` varchar(255),
  `school_post` varchar(45),
  `school_audience_code` varchar(45),
  `school_students_code` varchar(45),
  `school_speciality_code` varchar(45),
  `school_level` varchar(255),
  `school_mentor_type` varchar(256),
  `school_rspo` int,
  `school_flat_no` varchar(45),
  `school_email` varchar(255),
  `school_audience` varchar(255),
  `school_principal` varchar(255),
  `school_managing_entity` varchar(255),
  `school_complex` varchar(255),
  `school_students_count` int,
  `school_students_count_2018` int,
  `type_for_analytics` varchar(30) NOT NULL,
  PRIMARY KEY (`school_id`),
  FOREIGN KEY (`school_voivodeship_code`) REFERENCES `voivodeships` (`voivodeship_id`)
);
CREATE TABLE `schools_ambassadors_stats` (
  `school_id` int NOT NULL,
  `project_id` int NOT NULL,
  `guests_count` int NOT NULL,
  PRIMARY KEY (`school_id`,`project_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
);
CREATE TABLE `session` (
  `id` char(32) NOT NULL,
  `modified` int,
  `lifetime` int,
  `data` text,
  PRIMARY KEY (`id`)
);
CREATE TABLE `shortener_links` (
  `id` int NOT NULL,
  `short_link` varchar(50) NOT NULL,
  `url` varchar(2500) NOT NULL,
  `visit_counter` bigint NOT NULL,
  `created_at` datetime NOT NULL,
  `created_by` int NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`created_by`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `stage_notes` (
  `project_stage_id` int NOT NULL,
  `note` varchar(1000) NOT NULL,
  PRIMARY KEY (`project_stage_id`),
  FOREIGN KEY (`project_stage_id`) REFERENCES `projects_stage` (`project_stage_id`)
);
CREATE TABLE `system_notifications` (
  `notification_id` int NOT NULL,
  `project_id` int,
  `user_id` int,
  `notification_event` varchar(255) NOT NULL,
  `notification_created_at` datetime NOT NULL,
  `notification_data_hash` varchar(255),
  `notification_sent` tinyint NOT NULL,
  PRIMARY KEY (`notification_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `teachers` (
  `id` int NOT NULL,
  `internal_id` char(26) NOT NULL,
  `business_economy_teacher` tinyint(1),
  `subject_taught` varchar(120),
  PRIMARY KEY (`id`),
  FOREIGN KEY (`id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `teachers_e_learnings` (
  `id` int NOT NULL,
  `teacher_id` int NOT NULL,
  `e_learning_id` int NOT NULL,
  `completed_at` datetime,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`e_learning_id`) REFERENCES `e_learnings` (`id`)
);
CREATE TABLE `teachers_participating_events` (
  `id` int NOT NULL,
  `teacher_id` int NOT NULL,
  `event_id` int NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `teachers_school_subjects` (
  `id` int NOT NULL,
  `teacher_id` int NOT NULL,
  `school_subject_id` int NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`school_subject_id`) REFERENCES `school_subjects` (`id`)
);
CREATE TABLE `teachers_schools` (
  `id` int NOT NULL,
  `teacher_id` int NOT NULL,
  `school_id` int NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`),
  FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
);
CREATE TABLE `teams` (
  `id` int NOT NULL,
  `header` varchar(40) NOT NULL,
  `icon` varchar(50) NOT NULL,
  `description` varchar(600) NOT NULL,
  `members` json NOT NULL,
  `link` varchar(300) NOT NULL,
  `link_text` varchar(100) NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `tokens` (
  `token_id` int NOT NULL,
  `project_id` int NOT NULL,
  `user_id` int NOT NULL,
  `token_hash` varchar(255) NOT NULL,
  `token_active` tinyint NOT NULL,
  `token_created_at` datetime NOT NULL,
  `token_used_at` datetime,
  PRIMARY KEY (`token_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `trained_teachers` (
  `trained_teachers_id` int NOT NULL,
  `trained_teachers_email` varchar(255) NOT NULL,
  `trained_teachers_created_at` datetime NOT NULL,
  PRIMARY KEY (`trained_teachers_id`)
);
CREATE TABLE `translations` (
  `identity` int NOT NULL,
  `title` varchar(255) NOT NULL,
  `text` text NOT NULL,
  `label` varchar(64) NOT NULL,
  PRIMARY KEY (`identity`)
);
CREATE TABLE `user_news` (
  `news_id` int NOT NULL,
  `user_id` int,
  `for_logged_users` tinyint(1),
  FOREIGN KEY (`news_id`) REFERENCES `news` (`news_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `user_partners` (
  `id` int NOT NULL,
  `user_id` int,
  `partner_id` varchar(255),
  `active` tinyint(1),
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
);
CREATE TABLE `user_sso` (
  `id` int NOT NULL,
  `user_id` int NOT NULL,
  `provider` varchar(120) NOT NULL,
  `token` varchar(255) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `user_tokens` (
  `id` int NOT NULL,
  `token` varchar(36),
  `purpose` varchar(50) NOT NULL,
  `user_id` int NOT NULL,
  `created_at` datetime NOT NULL,
  `used_at` datetime,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `users` (
  `user_id` int NOT NULL,
  `user_id_fb` varchar(255),
  `user_name` varchar(255) NOT NULL,
  `user_surname` varchar(255) NOT NULL,
  `user_email` varchar(255),
  `user_pass_hash` varchar(255),
  `user_fb_token` varchar(255),
  `user_city` varchar(255),
  `user_phone_no` varchar(9),
  `user_accept_1` tinyint(1) NOT NULL,
  `user_accept_2` tinyint(1) NOT NULL,
  `user_accept_3` tinyint(1) NOT NULL,
  `user_accept_4` tinyint(1) NOT NULL,
  `user_accept_5` tinyint(1) NOT NULL,
  `user_active` tinyint(1) NOT NULL,
  `user_created_at` datetime NOT NULL,
  `user_desc` text,
  `user_avatar_file_id` int,
  `user_school_id` int,
  `user_registered_at` datetime,
  `user_register_token` varchar(255),
  `user_register_mail_sent_at` datetime,
  `user_invited_project_id` int,
  `user_invited_token` varchar(255),
  `user_remind_token` varchar(64),
  `user_remind_token_created_at` datetime,
  `user_roles` json NOT NULL,
  `user_is_moderator` tinyint(1) NOT NULL,
  `user_last_login_at` datetime,
  `user_seen_tutorials` varchar(1024),
  `user_mailing` tinyint(1) NOT NULL,
  `user_recruit` tinyint(1) NOT NULL,
  `user_psid_fb` varchar(32),
  `user_default_communication_channel` json,
  `user_messenger_nick` varchar(32),
  `user_virtual_money` int NOT NULL,
  `user_birthday` date,
  `user_visible` tinyint(1) NOT NULL,
  `user_popup_viewed` json,
  `user_temporary_email` varchar(255),
  `g_surname_name` varchar(511),
  `g_order_low_priority` int,
  `g_name_surname` varchar(511),
  `g_is_activated_user` tinyint(1),
  `g_is_teacher` tinyint(1) NOT NULL,
  `school_subjects_updated_at` datetime,
  PRIMARY KEY (`user_id`),
  FOREIGN KEY (`user_avatar_file_id`) REFERENCES `files` (`file_id`),
  FOREIGN KEY (`user_invited_project_id`) REFERENCES `projects` (`project_id`),
  FOREIGN KEY (`user_school_id`) REFERENCES `schools` (`school_id`)
);
CREATE TABLE `users_certificates` (
  `user_certificate_id` int NOT NULL,
  `user_id` int NOT NULL,
  `certificate_id` varchar(255) NOT NULL,
  `certificate_granted_at` datetime NOT NULL,
  `certificate_active` tinyint(1) NOT NULL,
  `certificate_edition` varchar(255) NOT NULL,
  `certificate_first_generate_at` datetime,
  `certificate_user_name` varchar(255),
  `certificate_user_surname` varchar(255),
  PRIMARY KEY (`user_certificate_id`),
  FOREIGN KEY (`certificate_id`) REFERENCES `certificates` (`certificate_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `users_history_prizes` (
  `history_id` int NOT NULL,
  `user_id` int,
  `user_prize_desc` varchar(255) NOT NULL,
  `user_prize_edition` varchar(255) NOT NULL,
  `user_prize_level` varchar(255) NOT NULL,
  `user_prize_level_int` int NOT NULL,
  `user_experience_desc` varchar(255),
  PRIMARY KEY (`history_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `virtual_money_history` (
  `history_id` int NOT NULL,
  `virtual_money_amount` int NOT NULL,
  `user_id` int NOT NULL,
  `history_time` datetime NOT NULL,
  `history_description` varchar(255) NOT NULL,
  PRIMARY KEY (`history_id`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
);
CREATE TABLE `voivodeships` (
  `voivodeship_id` varchar(5) NOT NULL,
  `voivodeship_name` varchar(128) NOT NULL,
  PRIMARY KEY (`voivodeship_id`)
);
CREATE TABLE `work_industries` (
  `industry_id` int NOT NULL,
  `industry_name` varchar(255),
  PRIMARY KEY (`industry_id`)
);
