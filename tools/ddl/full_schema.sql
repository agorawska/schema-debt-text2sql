-- MySQL dump 10.13  Distrib 5.7.44-48, for Linux (x86_64)
--
-- ------------------------------------------------------
-- Server version	5.7.44-48

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
/*!50717 SELECT COUNT(*) INTO @rocksdb_has_p_s_session_variables FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = 'performance_schema' AND TABLE_NAME = 'session_variables' */;
/*!50717 SET @rocksdb_get_is_supported = IF (@rocksdb_has_p_s_session_variables, 'SELECT COUNT(*) INTO @rocksdb_is_supported FROM performance_schema.session_variables WHERE VARIABLE_NAME=\'rocksdb_bulk_load\'', 'SELECT 0') */;
/*!50717 PREPARE s FROM @rocksdb_get_is_supported */;
/*!50717 EXECUTE s */;
/*!50717 DEALLOCATE PREPARE s */;
/*!50717 SET @rocksdb_enable_bulk_load = IF (@rocksdb_is_supported, 'SET SESSION rocksdb_bulk_load = 1', 'SET @rocksdb_dummy_bulk_load = 0') */;
/*!50717 PREPARE s FROM @rocksdb_enable_bulk_load */;
/*!50717 EXECUTE s */;
/*!50717 DEALLOCATE PREPARE s */;

--
-- Table structure for table `ai_contest_school_ranking`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `ai_contest_school_ranking` (
  `school_id` int(11) unsigned NOT NULL,
  `position` int(11) unsigned NOT NULL,
  `position_order` int(11) unsigned NOT NULL,
  `points` int(11) unsigned NOT NULL,
  PRIMARY KEY (`school_id`),
  CONSTRAINT `ai_contest_school_ranking_ibfk_1` FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `ai_contestants`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `ai_contestants` (
  `id` varchar(26) COLLATE utf8mb4_unicode_ci NOT NULL,
  `full_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `type` varchar(15) COLLATE utf8mb4_unicode_ci NOT NULL,
  `rules_accept` tinyint(1) NOT NULL,
  `marketing_accept` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  `school_id` int(10) unsigned NOT NULL,
  `score` int(11) DEFAULT NULL,
  `completed_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`),
  KEY `school_id` (`school_id`),
  CONSTRAINT `ai_contestants_ibfk_1` FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `alumn_certificates`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `alumn_certificates` (
  `certificate_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `certificate_name` varchar(300) DEFAULT NULL,
  `info_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`certificate_id`),
  KEY `fk_alumn_certificates_alumn_info1_idx` (`info_id`),
  CONSTRAINT `fk_alumn_certificates_alumn_info1` FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `alumn_education`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `alumn_education` (
  `education_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `info_id` int(10) unsigned NOT NULL,
  `school_id` int(10) unsigned DEFAULT NULL,
  `school_name` varchar(255) NOT NULL,
  `education_specialization` varchar(255) NOT NULL,
  `education_from_date` datetime DEFAULT NULL,
  `education_to_date` datetime DEFAULT NULL,
  PRIMARY KEY (`education_id`),
  KEY `fk_alumn_education_alumn_info_idx` (`info_id`),
  KEY `fk_alumn_education_schools1_idx` (`school_id`),
  CONSTRAINT `fk_alumn_education_alumn_info` FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_alumn_education_schools1` FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `alumn_info`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `alumn_info` (
  `info_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `education_profile` varchar(255) DEFAULT NULL,
  `industry_work` varchar(255) DEFAULT NULL,
  `industry_interest` varchar(255) DEFAULT NULL,
  `agree1` tinyint(1) NOT NULL DEFAULT '0',
  `agree2` tinyint(1) NOT NULL DEFAULT '0',
  `agree3` tinyint(1) NOT NULL DEFAULT '0',
  `agree4` tinyint(1) NOT NULL DEFAULT '0',
  `hide_info` tinyint(1) DEFAULT '0',
  `hide_competences` tinyint(1) DEFAULT '0',
  `hide_info_forced` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`info_id`),
  KEY `fk_cv_users1_idx` (`user_id`),
  CONSTRAINT `fk_cv_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `alumn_interest_industry`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `alumn_interest_industry` (
  `industry_id` int(10) unsigned NOT NULL,
  `info_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`industry_id`,`info_id`),
  KEY `fk_alumn_interest_industry_table11_idx` (`industry_id`),
  KEY `fk_alumn_interest_industry_alumn_info1_idx` (`info_id`),
  CONSTRAINT `fk_alumn_interest_industry_alumn_info1` FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_alumn_interest_industry_table11` FOREIGN KEY (`industry_id`) REFERENCES `interest_industries` (`industry_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `alumn_professional_experience`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `alumn_professional_experience` (
  `experience_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `employer_name` varchar(255) NOT NULL,
  `position` varchar(255) NOT NULL,
  `experience_from` datetime DEFAULT NULL,
  `experience_to` datetime DEFAULT NULL,
  `responsibilities` text NOT NULL,
  `info_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`experience_id`),
  KEY `fk_alumn_professional_experience_alumn_info1_idx` (`info_id`),
  CONSTRAINT `fk_alumn_professional_experience_alumn_info1` FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `alumn_professional_experience_attribs`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `alumn_professional_experience_attribs` (
  `attrib_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `attrib_name` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`attrib_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `alumn_professional_experience_user_attribs`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `alumn_professional_experience_user_attribs` (
  `attrib_id` int(10) unsigned NOT NULL,
  `info_id` int(10) unsigned NOT NULL,
  `attrib_level` int(1) DEFAULT NULL,
  PRIMARY KEY (`attrib_id`,`info_id`),
  KEY `fk_alumn_proffesional_experience_user_attribs_alumn_profess_idx` (`attrib_id`),
  KEY `fk_alumn_proffesional_experience_user_attribs_alumn_info1_idx` (`info_id`),
  CONSTRAINT `fk_alumn_proffesional_experience_user_attribs_alumn_info1` FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_alumn_proffesional_experience_user_attribs_alumn_professio1` FOREIGN KEY (`attrib_id`) REFERENCES `alumn_professional_experience_attribs` (`attrib_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `alumn_work_industry`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `alumn_work_industry` (
  `info_id` int(10) unsigned NOT NULL,
  `industry_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`info_id`,`industry_id`),
  KEY `fk_alumn_work_industry_alumn_info_idx` (`info_id`),
  KEY `fk_alumn_work_industry_work_industrires1_idx` (`industry_id`),
  CONSTRAINT `fk_alumn_work_industry_alumn_info` FOREIGN KEY (`info_id`) REFERENCES `alumn_info` (`info_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_alumn_work_industry_work_industrires1` FOREIGN KEY (`industry_id`) REFERENCES `work_industries` (`industry_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `article_partners`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `article_partners` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `img` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `img_alt_text` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `articles`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `articles` (
  `article_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `article_title` varchar(255) NOT NULL,
  `article_text` text NOT NULL,
  `article_visual` varchar(255) NOT NULL,
  `article_video` varchar(255) DEFAULT NULL,
  `article_order` int(11) NOT NULL DEFAULT '0',
  `article_category` varchar(45) NOT NULL,
  `stage_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `article_active` tinyint(1) NOT NULL DEFAULT '1',
  `partner_id` int(11) unsigned DEFAULT NULL,
  PRIMARY KEY (`article_id`),
  KEY `fk_articles_course_stage1_idx` (`stage_id`,`course_id`),
  KEY `articles_stage_id` (`stage_id`),
  KEY `articles_course_id` (`course_id`),
  KEY `partner_id` (`partner_id`),
  CONSTRAINT `articles_ibfk_1` FOREIGN KEY (`partner_id`) REFERENCES `article_partners` (`id`),
  CONSTRAINT `fk_articles_course_stage1` FOREIGN KEY (`stage_id`, `course_id`) REFERENCES `course_stage` (`stage_id`, `course_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `certificate_discounts`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `certificate_discounts` (
  `certificate_discount_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `certificate_discount_name` varchar(32) NOT NULL,
  `certificate_discount_condition_class` varchar(32) NOT NULL,
  `certificate_discount_value` decimal(10,0) DEFAULT NULL,
  `certificate_discount_percent` decimal(10,0) DEFAULT NULL,
  `certificate_discount_information` text,
  PRIMARY KEY (`certificate_discount_id`),
  UNIQUE KEY `certificate_discounts_certificate_discount_name_uindex` (`certificate_discount_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `certificates`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `certificates` (
  `certificate_id` varchar(255) NOT NULL,
  `certificate_name` varchar(255) NOT NULL,
  PRIMARY KEY (`certificate_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `city`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `city` (
  `city_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `city_name` varchar(255) DEFAULT NULL,
  `city_lat` decimal(11,8) DEFAULT NULL,
  `city_lon` decimal(11,8) DEFAULT NULL,
  `voivodeship_id` varchar(5) NOT NULL,
  `city_type` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`city_id`),
  KEY `fk_city_voivodeships1_idx` (`voivodeship_id`),
  CONSTRAINT `fk_city_voivodeships1` FOREIGN KEY (`voivodeship_id`) REFERENCES `voivodeships` (`voivodeship_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `communication_history`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `communication_history` (
  `communication_history_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `communication_subject` text COLLATE utf8mb4_unicode_ci,
  `communication_body` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `communication_recipients` json NOT NULL,
  `communication_type` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `communication_time` datetime NOT NULL,
  PRIMARY KEY (`communication_history_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `course`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `course` (
  `course_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `course_category_id` int(10) unsigned NOT NULL,
  `course_name` varchar(255) NOT NULL,
  `course_name_slug` varchar(255) NOT NULL,
  `course_level` int(10) unsigned NOT NULL,
  `course_active` tinyint(1) NOT NULL DEFAULT '1',
  `course_base` tinyint(1) NOT NULL DEFAULT '1',
  `course_base_type` varchar(45) DEFAULT NULL,
  `course_duration` varchar(45) CHARACTER SET utf8 COLLATE utf8_bin DEFAULT NULL,
  `certificate_id` varchar(255) DEFAULT NULL,
  `course_required` tinyint(1) NOT NULL DEFAULT '0',
  `course_has_quiz` tinyint(1) NOT NULL DEFAULT '1',
  `course_quiz_required` tinyint(1) NOT NULL DEFAULT '1',
  `course_quiz_required_result` varchar(5) NOT NULL DEFAULT '100%',
  `course_desc` text,
  `course_members_min` int(11) DEFAULT '1',
  `course_members_max` int(11) DEFAULT '1',
  `course_team_freeze_stage` int(10) unsigned DEFAULT NULL,
  `course_partner` varchar(255) DEFAULT NULL,
  `course_logo` varchar(255) DEFAULT NULL,
  `course_long_desc` text,
  `course_author` text,
  `course_requirements` text,
  `course_recommendations` text,
  `course_certificate_price_desc` text,
  `course_partner_logo` varchar(255) DEFAULT NULL,
  `course_order` int(10) NOT NULL DEFAULT '0',
  `course_color` varchar(255) DEFAULT NULL,
  `course_secondary_color` varchar(7) DEFAULT NULL,
  `course_new` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`course_id`),
  KEY `fk_course_course_category1_idx` (`course_category_id`),
  KEY `fk_course_certificates1_idx` (`certificate_id`),
  KEY `course_course_base_type_base_type_name_fk` (`course_base_type`),
  CONSTRAINT `course_course_base_type_base_type_name_fk` FOREIGN KEY (`course_base_type`) REFERENCES `course_base_type` (`base_type_name`) ON UPDATE CASCADE,
  CONSTRAINT `fk_course_certificates1` FOREIGN KEY (`certificate_id`) REFERENCES `certificates` (`certificate_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_course_course_category1` FOREIGN KEY (`course_category_id`) REFERENCES `course_category` (`category_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `course_base_type`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `course_base_type` (
  `base_type_id` int(5) NOT NULL AUTO_INCREMENT,
  `base_type_name` varchar(45) CHARACTER SET utf8 NOT NULL,
  `base_type_limit` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`base_type_id`),
  UNIQUE KEY `base_type_name` (`base_type_name`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `course_category`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `course_category` (
  `category_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `category_name` varchar(255) NOT NULL,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `course_constraint`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `course_constraint` (
  `constraint_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `course_id` int(10) unsigned NOT NULL,
  `required_course_id` int(10) unsigned NOT NULL,
  `constraint_main` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`constraint_id`),
  KEY `fk_course_constraint_course1_idx` (`course_id`),
  KEY `fk_course_constraint_course2_idx` (`required_course_id`),
  CONSTRAINT `fk_course_constraint_course1` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_course_constraint_course2` FOREIGN KEY (`required_course_id`) REFERENCES `course` (`course_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `course_price`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `course_price` (
  `price_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `course_id` int(10) unsigned NOT NULL,
  `tier_id` int(10) unsigned DEFAULT NULL,
  `course_price` int(11) DEFAULT NULL,
  PRIMARY KEY (`price_id`),
  KEY `fk_course_price_course1_idx` (`course_id`),
  KEY `fk_course_price_course_price_tiers1_idx` (`tier_id`),
  CONSTRAINT `fk_course_price_course1` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_course_price_course_price_tiers1` FOREIGN KEY (`tier_id`) REFERENCES `course_price_tiers` (`tier_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `course_price_tiers`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `course_price_tiers` (
  `tier_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `tier_name` varchar(255) NOT NULL,
  PRIMARY KEY (`tier_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `course_stage`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `course_stage` (
  `stage_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL DEFAULT '0',
  `stage_name` varchar(45) NOT NULL,
  `course_name_slug` varchar(255) NOT NULL,
  `stage_desc` text NOT NULL,
  `stage_need_confirmation` tinyint(1) NOT NULL DEFAULT '0',
  `stage_editable_stages` varchar(255) NOT NULL,
  `stage_card_configuration` json NOT NULL,
  `stage_has_quiz` tinyint(1) NOT NULL DEFAULT '1',
  `stage_has_articles` tinyint(1) NOT NULL DEFAULT '1',
  `stage_quiz_question_count` int(11) NOT NULL DEFAULT '10',
  PRIMARY KEY (`stage_id`,`course_id`),
  KEY `fk_stages_course1_idx` (`course_id`),
  CONSTRAINT `fk_course_id` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `custom_filters`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `custom_filters` (
  `filter_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned DEFAULT NULL,
  `filter` text CHARACTER SET utf8 NOT NULL,
  `filter_type` varchar(16) CHARACTER SET utf8 NOT NULL,
  `filter_label` varchar(64) CHARACTER SET utf8 DEFAULT NULL,
  `filter_default_sorting` varchar(32) CHARACTER SET utf8 NOT NULL DEFAULT 'latest',
  `filter_active` tinyint(1) NOT NULL DEFAULT '1',
  `auth` tinyint(1) NOT NULL DEFAULT '0',
  `filter_for_communication` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`filter_id`),
  KEY `custom_filters_users_user_id_fk` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `custom_filters_tags`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `custom_filters_tags` (
  `custom_filter_id` int(11) NOT NULL,
  `user_logged_in` tinyint(1) NOT NULL DEFAULT '0',
  `user_has_project` tinyint(1) DEFAULT NULL,
  `project_stage` smallint(5) DEFAULT NULL,
  `project_in_contest` tinyint(1) DEFAULT NULL,
  `user_is_alumn` tinyint(1) DEFAULT NULL,
  `display_in_main_view` tinyint(1) NOT NULL DEFAULT '1',
  `custom_filter_hidden` tinyint(1) NOT NULL DEFAULT '0',
  `applicable_from` char(5) CHARACTER SET latin1 NOT NULL DEFAULT '01-01',
  `applicable_till` char(5) CHARACTER SET latin1 NOT NULL DEFAULT '12-31',
  `display_order` int(10) unsigned NOT NULL,
  `cft_id` int(11) NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`cft_id`),
  KEY `custom_filters_tags_filter_id_fk` (`custom_filter_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `e_learnings`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `e_learnings` (
  `id` int(11) unsigned NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(300) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `icon` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `benefit` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `time` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `image_link` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `editions`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `editions` (
  `id` varchar(9) CHARACTER SET ascii NOT NULL,
  `start_date` datetime DEFAULT NULL,
  `end_date` datetime DEFAULT NULL,
  `current` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `email`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `email` (
  `email_id` bigint(19) unsigned NOT NULL AUTO_INCREMENT,
  `email_text` text,
  `email_html` text,
  `email_content` text,
  `email_recipient_email` varchar(255) NOT NULL,
  `email_recipient_name` varchar(255) NOT NULL,
  `email_sender_email` varchar(255) DEFAULT NULL,
  `email_sender_name` varchar(255) DEFAULT NULL,
  `email_subject` varchar(255) DEFAULT NULL,
  `email_created_at` datetime NOT NULL,
  `email_sent_at` datetime DEFAULT NULL,
  `email_status` int(11) NOT NULL,
  `email_type` varchar(255) NOT NULL,
  `email_template` varchar(255) NOT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `email_params` text,
  PRIMARY KEY (`email_id`),
  KEY `fk_email_users1_idx` (`user_id`),
  CONSTRAINT `fk_email_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `email_templates`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `email_templates` (
  `email_template_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `email_template_slug` varchar(64) CHARACTER SET utf8 NOT NULL,
  `email_template_file` varchar(64) CHARACTER SET utf8 NOT NULL,
  `email_template_required_fields` text CHARACTER SET utf8 NOT NULL,
  `email_template_name` varchar(64) CHARACTER SET utf8 NOT NULL,
  PRIMARY KEY (`email_template_id`),
  UNIQUE KEY `email_templates_email_template_slug_uindex` (`email_template_slug`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `email_tracking`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `email_tracking` (
  `user_id` int(10) unsigned NOT NULL,
  `message_id` int(10) unsigned NOT NULL,
  `view` tinyint(1) DEFAULT '0',
  `click` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`user_id`,`message_id`),
  KEY `email_tracking_communication_history_communication_history_id_fk` (`message_id`),
  KEY `email_tracking_user_id_index` (`user_id`),
  CONSTRAINT `email_tracking_message_id` FOREIGN KEY (`message_id`) REFERENCES `communication_history` (`communication_history_id`),
  CONSTRAINT `email_tracking_users_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `enea_contest`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `enea_contest` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `teacher_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `teacher_subjects_taught` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `teacher_phone` varchar(15) COLLATE utf8mb4_unicode_ci NOT NULL,
  `teacher_email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `team_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `rules_accept` tinyint(1) NOT NULL,
  `conditions_accept` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  `school_id` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `school_id` (`school_id`),
  CONSTRAINT `enea_contest_ibfk_1` FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `events_visits`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `events_visits` (
  `visit_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `visit_created_at` datetime NOT NULL,
  `visit_active` int(1) NOT NULL DEFAULT '1',
  `user_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`visit_id`),
  KEY `fk_events_visits_users1_idx` (`user_id`),
  KEY `fk_events_visits_projects1_idx` (`project_id`),
  CONSTRAINT `fk_events_visits_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_events_visits_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `exam`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `exam` (
  `exam_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `exam_created_at` datetime NOT NULL,
  `exam_started_at` datetime DEFAULT NULL,
  `exam_finished_at` datetime DEFAULT NULL,
  `exam_will_finish_at` datetime DEFAULT NULL,
  `exam_case_submitted_at` datetime DEFAULT NULL,
  `exam_case_autosubmit` tinyint(1) unsigned DEFAULT NULL,
  `exam_case_text` text,
  `exam_case_agree` tinyint(1) DEFAULT NULL,
  `exam_case_moderated_at` datetime DEFAULT NULL,
  `exam_case_comment` varchar(1000) DEFAULT NULL,
  `exam_case_status` tinyint(1) DEFAULT NULL,
  `case_id` int(10) unsigned DEFAULT NULL,
  `exam_address_street` varchar(255) DEFAULT NULL,
  `exam_address_apt_no` varchar(255) DEFAULT NULL,
  `exam_address_zip` varchar(255) DEFAULT NULL,
  `exam_address_city` varchar(255) DEFAULT NULL,
  `exam_address_phone` varchar(255) DEFAULT NULL,
  `exam_address_submitted_at` datetime DEFAULT NULL,
  `exam_cert_sent_at` datetime DEFAULT NULL,
  `exam_cert_sent_status` tinyint(1) DEFAULT NULL,
  `exam_timeout_notified_at` datetime DEFAULT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `exam_deadline` datetime DEFAULT NULL,
  PRIMARY KEY (`exam_id`),
  KEY `fk_exam_case1_idx` (`case_id`),
  KEY `fk_exam_course1_idx` (`course_id`),
  KEY `fk_exam_users1_idx` (`user_id`),
  KEY `fk_exam_projects1_idx` (`project_id`),
  CONSTRAINT `fk_exam_case1` FOREIGN KEY (`case_id`) REFERENCES `exam_case` (`case_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_course1` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_exam_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_exam_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `exam_case`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `exam_case` (
  `case_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `course_id` int(10) unsigned NOT NULL,
  `case_text` text NOT NULL,
  PRIMARY KEY (`case_id`),
  KEY `fk_exam_case_course1_idx` (`course_id`),
  CONSTRAINT `fk_exam_case_course1` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `exam_quiz`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `exam_quiz` (
  `quiz_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `exam_id` int(10) unsigned NOT NULL,
  `quiz_created_at` datetime NOT NULL,
  `quiz_result` int(11) DEFAULT NULL,
  `quiz_taken_on` datetime DEFAULT NULL,
  PRIMARY KEY (`quiz_id`),
  KEY `fk_exam_quiz_exam1_idx` (`exam_id`),
  CONSTRAINT `fk_exam_quiz_exam1` FOREIGN KEY (`exam_id`) REFERENCES `exam` (`exam_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `exam_quiz_answers`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `exam_quiz_answers` (
  `quiz_answer_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `answer_id` int(10) unsigned DEFAULT NULL,
  `quiz_id` int(10) unsigned NOT NULL,
  `question_id` int(10) unsigned NOT NULL,
  `answers_order` varchar(255) DEFAULT NULL,
  `exam_quiz_answerscol` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`quiz_answer_id`),
  KEY `fk_exam_quiz_answers_questions_answers1_idx` (`answer_id`),
  KEY `fk_exam_quiz_answers_exam_quiz1_idx` (`quiz_id`),
  KEY `fk_exam_quiz_answers_questions1_idx` (`question_id`),
  CONSTRAINT `fk_exam_quiz_answers_exam_quiz1` FOREIGN KEY (`quiz_id`) REFERENCES `exam_quiz` (`quiz_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_quiz_answers_questions1` FOREIGN KEY (`question_id`) REFERENCES `questions` (`question_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_exam_quiz_answers_questions_answers1` FOREIGN KEY (`answer_id`) REFERENCES `questions_answers` (`answer_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `facebook_shares`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `facebook_shares` (
  `share_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `share_post_id` varchar(255) NOT NULL,
  `share_created_at` datetime NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`share_id`),
  KEY `fk_facebook_shares_users1_idx` (`user_id`),
  CONSTRAINT `fk_facebook_shares_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `facebook_template`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `facebook_template` (
  `identity` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `type` varchar(64) NOT NULL,
  `slug` varchar(255) NOT NULL,
  `content` json NOT NULL,
  `for_linked` tinyint(1) NOT NULL DEFAULT '1',
  `position` int(11) NOT NULL DEFAULT '0',
  UNIQUE KEY `identity` (`identity`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `faq`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `faq` (
  `faq_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `faq_title` varchar(255) NOT NULL,
  `faq_desc` text NOT NULL,
  `faq_category_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`faq_id`),
  KEY `fk_faq_faq_category1_idx` (`faq_category_id`),
  CONSTRAINT `faq_ibfk_1` FOREIGN KEY (`faq_category_id`) REFERENCES `faq_category` (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `faq_category`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `faq_category` (
  `category_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `category_name` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `feedback`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `feedback` (
  `feedback_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `evaluative_user_id` int(10) unsigned NOT NULL,
  `evaluated_user_id` int(10) unsigned NOT NULL,
  `feedback_created_at` datetime DEFAULT NULL,
  `feedback_finished_at` datetime DEFAULT NULL,
  `feedback_started_at` datetime DEFAULT NULL,
  `feedback_type` varchar(45) DEFAULT NULL,
  `project_id` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`feedback_id`),
  KEY `fk_feedback_users1_idx` (`evaluative_user_id`),
  KEY `fk_feedback_users2_idx` (`evaluated_user_id`),
  KEY `fk_feedback_projects1_idx` (`project_id`),
  CONSTRAINT `fk_feedback_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_feedback_users1` FOREIGN KEY (`evaluative_user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_feedback_users2` FOREIGN KEY (`evaluated_user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `feedback_attributes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `feedback_attributes` (
  `attribute_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `attribute_name` varchar(255) DEFAULT NULL,
  `attribute_name_self` varchar(255) DEFAULT NULL,
  `category_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`attribute_id`),
  KEY `fk_feedback_attributes_feedback_attributes_categories2_idx` (`category_id`),
  CONSTRAINT `fk_feedback_attributes_feedback_attributes_categories2` FOREIGN KEY (`category_id`) REFERENCES `feedback_attributes_categories` (`category_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `feedback_attributes_categories`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `feedback_attributes_categories` (
  `category_id` int(10) unsigned NOT NULL,
  `category_name` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `feedback_results`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `feedback_results` (
  `result_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned DEFAULT NULL,
  `category_id` int(10) unsigned NOT NULL,
  `result_value` double NOT NULL,
  `result_self` tinyint(1) DEFAULT NULL,
  `feedback_type` varchar(45) DEFAULT NULL,
  `feedback_count` int(11) DEFAULT NULL,
  `feedback_complete` tinyint(1) DEFAULT '0',
  `project_id` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`result_id`),
  KEY `fk_feeedback_results_feedback_attributes_categories_idx` (`category_id`),
  KEY `fk_feeedback_results_users1_idx` (`user_id`),
  KEY `fk_feedback_results_projects1_idx` (`project_id`),
  CONSTRAINT `fk_feedback_results_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_feeedback_results_feedback_attributes_categories` FOREIGN KEY (`category_id`) REFERENCES `feedback_attributes_categories` (`category_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_feeedback_results_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `feedback_user_attributes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `feedback_user_attributes` (
  `feedback_id` int(10) unsigned NOT NULL,
  `attribute_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`feedback_id`,`attribute_id`),
  KEY `fk_feedback1_idxcvcv` (`feedback_id`),
  KEY `fk_attributes1_idxdfdf` (`attribute_id`),
  CONSTRAINT `fk_feedback_1xxx` FOREIGN KEY (`feedback_id`) REFERENCES `feedback` (`feedback_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_feedback_attributes1yyy` FOREIGN KEY (`attribute_id`) REFERENCES `feedback_attributes` (`attribute_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `files`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `files` (
  `file_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `internal_id` char(26) CHARACTER SET ascii DEFAULT NULL,
  `file_name` varchar(255) NOT NULL,
  `file_path` varchar(255) NOT NULL,
  `file_name_original` varchar(255) NOT NULL,
  `file_created_at` datetime DEFAULT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `file_type` varchar(255) DEFAULT NULL,
  `file_role` varchar(255) DEFAULT NULL,
  `file_mime` varchar(127) DEFAULT NULL,
  PRIMARY KEY (`file_id`),
  UNIQUE KEY `internal_id` (`internal_id`),
  KEY `fk_files_users1_idx` (`user_id`),
  CONSTRAINT `fk_files_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `hr_favorite_alumns`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `hr_favorite_alumns` (
  `favorite_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `hr_user_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`favorite_id`),
  KEY `fk_hr_favorite_alumns_users1_idx` (`hr_user_id`),
  KEY `fk_hr_favorite_alumns_users2_idx` (`user_id`),
  CONSTRAINT `fk_hr_favorite_alumns_users1` FOREIGN KEY (`hr_user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_hr_favorite_alumns_users2` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `hr_selected_alumns`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `hr_selected_alumns` (
  `picked_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `hr_user_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`picked_id`),
  KEY `fk_hr_selected_alumns_users1_idx` (`hr_user_id`),
  KEY `fk_hr_selected_alumns_users2_idx` (`user_id`),
  CONSTRAINT `fk_hr_selected_alumns_users1` FOREIGN KEY (`hr_user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_hr_selected_alumns_users2` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `interest_industries`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `interest_industries` (
  `industry_id` int(10) unsigned NOT NULL,
  `industry_name` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`industry_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `invitations`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `invitations` (
  `invitation_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `invitation_created_at` datetime NOT NULL,
  `project_id` int(10) unsigned DEFAULT NULL,
  `invitation_recipient_mail` varchar(255) DEFAULT NULL,
  `invitation_status` tinyint(1) unsigned NOT NULL,
  `invitation_registers` int(11) NOT NULL,
  `invitation_token` varchar(255) NOT NULL,
  `invitation_for_campaign` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`invitation_id`),
  KEY `fk_invitations_users1_idx` (`user_id`),
  KEY `fk_invitations_projects1_idx` (`project_id`),
  CONSTRAINT `fk_invitations_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_invitations_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `invitations_usage`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `invitations_usage` (
  `usage_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `invitation_id` int(10) unsigned NOT NULL,
  `usage_created_at` datetime NOT NULL,
  `usage_action_name` varchar(45) NOT NULL,
  `granted_discount` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`usage_id`),
  KEY `fk_invitations_usage_users1_idx` (`user_id`),
  KEY `fk_invitations_usage_invitations1_idx` (`invitation_id`),
  CONSTRAINT `fk_invitations_usage_invitations1` FOREIGN KEY (`invitation_id`) REFERENCES `invitations` (`invitation_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_invitations_usage_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `job_offers`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `job_offers` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(400) COLLATE utf8mb4_unicode_ci NOT NULL,
  `location` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `link` varchar(300) COLLATE utf8mb4_unicode_ci NOT NULL,
  `intern` tinyint(1) NOT NULL,
  `active` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `jobs`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `jobs` (
  `job_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned NOT NULL,
  `job_name` varchar(255) DEFAULT NULL,
  `job_expire_date` date NOT NULL,
  `job_done` tinyint(1) NOT NULL,
  `job_done_in_time` tinyint(1) NOT NULL DEFAULT '0',
  `job_previous_index` int(10) unsigned DEFAULT NULL,
  `status_created_at` datetime NOT NULL,
  PRIMARY KEY (`job_id`),
  KEY `fk_jobs_projects1_idx1` (`project_id`),
  CONSTRAINT `fk_jobs_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `landings`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `landings` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_name` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `user_email` varchar(255) COLLATE utf8_unicode_ci NOT NULL,
  `user_perm` tinyint(1) NOT NULL DEFAULT '0',
  `user_comment` text COLLATE utf8_unicode_ci,
  `user_city` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `user_school` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `form_type` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `type_teacher_pp` tinyint(1) DEFAULT '0',
  `type_director` tinyint(1) DEFAULT '0',
  `type_parent` tinyint(1) DEFAULT '0',
  `type_pedagogue` tinyint(1) DEFAULT '0',
  `type_teacher` tinyint(1) DEFAULT '0',
  `type_other` tinyint(1) DEFAULT '0',
  `email_send` tinyint(1) DEFAULT '0',
  `email_date` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `mentors`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `mentors` (
  `id` int(11) unsigned NOT NULL,
  `youtube_welcome_video_id` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `mentors_ibfk_1` FOREIGN KEY (`id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `migration_version_`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `migration_version_` (
  `version` bigint(20) NOT NULL,
  `id` int(11) NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`),
  UNIQUE KEY `version` (`version`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `news`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `news` (
  `news_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `news_title` varchar(255) NOT NULL,
  `news_intro` varchar(1023) NOT NULL,
  `news_text` text NOT NULL,
  `news_date` datetime DEFAULT NULL,
  `news_visual_file_id` int(10) unsigned DEFAULT NULL,
  `news_visual` varchar(255) DEFAULT NULL,
  `news_link` varchar(255) DEFAULT NULL,
  `news_layout` varchar(255) NOT NULL,
  `news_position` int(11) DEFAULT NULL,
  `news_visible` tinyint(1) NOT NULL DEFAULT '1',
  `news_targeting` json DEFAULT NULL,
  `news_notification` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`news_id`),
  KEY `fk_news_files1_idx` (`news_visual_file_id`),
  CONSTRAINT `fk_news_files1` FOREIGN KEY (`news_visual_file_id`) REFERENCES `files` (`file_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `newsletter_leads`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `newsletter_leads` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `email` varchar(250) COLLATE utf8mb4_unicode_ci NOT NULL,
  `campaign` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `data_processing_consent` tinyint(1) NOT NULL,
  `marketing_consent` tinyint(1) NOT NULL,
  `confirmation_token` varchar(32) CHARACTER SET ascii DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `confirmed_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`,`campaign`),
  UNIQUE KEY `confirmation_token` (`confirmation_token`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `notification`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `notification` (
  `notification_id` int(11) NOT NULL AUTO_INCREMENT,
  `notification_name` varchar(255) NOT NULL,
  `notification_template` varchar(200) DEFAULT NULL,
  `notification_subject` text CHARACTER SET utf8mb4 NOT NULL,
  `notification_action` json DEFAULT NULL,
  `notification_params` text,
  `notification_type` varchar(255) NOT NULL,
  `notification_create_date` datetime DEFAULT NULL,
  `notification_update_date` datetime DEFAULT NULL,
  PRIMARY KEY (`notification_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `notifications`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `notifications` (
  `notification_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `notification_text` varchar(4096) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `notification_action` json DEFAULT NULL,
  `notification_created_at` datetime NOT NULL,
  `notification_viewed_at` datetime DEFAULT NULL,
  `notification_type` varchar(255) DEFAULT NULL,
  `notification_saw` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`notification_id`),
  KEY `fk_notifications_users1_idx` (`user_id`),
  CONSTRAINT `fk_notifications_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `old_files`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `old_files` (
  `file_id_now` int(11) DEFAULT NULL,
  `file_id_last_year` int(11) DEFAULT NULL,
  `project_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `old_prizes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `old_prizes` (
  `project_id` int(11) DEFAULT NULL,
  `prize_level` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `old_projects`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `old_projects` (
  `project_id` int(11) DEFAULT NULL,
  `project_original_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `old_projects_meta`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `old_projects_meta` (
  `project_id` int(11) NOT NULL DEFAULT '0',
  `project_www` varchar(512) DEFAULT NULL,
  `project_city` varchar(512) DEFAULT NULL,
  PRIMARY KEY (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `old_schools`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `old_schools` (
  `school_id` int(11) DEFAULT NULL,
  `school_name` varchar(512) DEFAULT NULL,
  `school_voivodeship` varchar(512) DEFAULT NULL,
  `school_voivodeship_code` varchar(512) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `old_users`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `old_users` (
  `user_id` int(11) DEFAULT NULL,
  `user_email` varchar(255) DEFAULT '',
  `user_name` varchar(255) DEFAULT NULL,
  `user_surname` varchar(255) DEFAULT NULL,
  `user_current_email` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `partners`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `partners` (
  `id` varchar(255) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `name` varchar(255) NOT NULL,
  `logo` varchar(70) NOT NULL,
  `list_image` varchar(70) NOT NULL,
  `rules` varchar(70) NOT NULL,
  `facebook_link` varchar(255) NOT NULL,
  `color` varchar(7) NOT NULL,
  `description` varchar(150) NOT NULL,
  `deadline` date NOT NULL,
  `disable_enrollment` tinyint(1) NOT NULL DEFAULT '0',
  `show_on_list` tinyint(1) NOT NULL DEFAULT '1',
  `enable_on_list` tinyint(1) NOT NULL DEFAULT '1',
  `profits` json NOT NULL,
  `header` json NOT NULL,
  `offer` json NOT NULL,
  `role` json NOT NULL,
  `how_to_join` json NOT NULL,
  `why` json DEFAULT NULL,
  `next_steps` json DEFAULT NULL,
  `mentors` json DEFAULT NULL,
  `faq` json NOT NULL,
  `additional_form` varchar(255) NOT NULL DEFAULT '',
  `logo_alt_text` varchar(255) NOT NULL,
  `list_image_alt_text` varchar(255) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `partners_page_sections`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `partners_page_sections` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `type` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `data` json NOT NULL,
  `partner_id` varchar(255) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  PRIMARY KEY (`id`),
  KEY `partner_id` (`partner_id`),
  CONSTRAINT `partners_page_sections_ibfk_1` FOREIGN KEY (`partner_id`) REFERENCES `partners` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `payments`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `payments` (
  `payment_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `payment_status` varchar(45) NOT NULL,
  `payment_created_at` datetime NOT NULL,
  `payment_confirmed_at` datetime DEFAULT NULL,
  `payment_amount` int(10) unsigned NOT NULL,
  `payment_item` varchar(45) NOT NULL,
  `payment_token` varchar(45) NOT NULL,
  `payment_redirect_token` varchar(45) DEFAULT NULL,
  `payment_handling_info` varchar(2048) DEFAULT NULL,
  `p24_order_id` varchar(255) DEFAULT NULL,
  `p24_method` varchar(255) DEFAULT NULL,
  `p24_statement` varchar(255) DEFAULT NULL,
  `payment_virtual_money` int(11) NOT NULL DEFAULT '0',
  PRIMARY KEY (`payment_id`),
  KEY `fk_payments_users1_idx` (`user_id`),
  KEY `fk_payments_token` (`payment_token`),
  CONSTRAINT `fk_payments_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `payments_course`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `payments_course` (
  `payment_course_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `payment_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`payment_course_id`),
  KEY `fk_payments_course_payments1_idx` (`payment_id`),
  KEY `fk_payments_course_course1_idx` (`course_id`),
  KEY `fk_payments_course_projects1_idx` (`project_id`),
  CONSTRAINT `fk_payments_course_course1` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_payments_course_payments1` FOREIGN KEY (`payment_id`) REFERENCES `payments` (`payment_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_payments_course_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `phinxlog`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `phinxlog` (
  `version` bigint(20) NOT NULL,
  `migration_name` varchar(100) DEFAULT NULL,
  `start_time` timestamp NULL DEFAULT NULL,
  `end_time` timestamp NULL DEFAULT NULL,
  `breakpoint` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`version`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `pitch_contest_requests`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pitch_contest_requests` (
  `request_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `project_name` varchar(255) NOT NULL,
  `user_email` varchar(255) NOT NULL,
  `yt_link` varchar(255) NOT NULL,
  `user_agree1` tinyint(1) NOT NULL DEFAULT '0',
  `user_agree2` tinyint(1) NOT NULL DEFAULT '0',
  `request_made_at` datetime NOT NULL,
  PRIMARY KEY (`request_id`),
  KEY `fk_bzwbk_requests_users1` (`user_id`),
  CONSTRAINT `fk_bzwbk_requests_users10` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `points_categories`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `points_categories` (
  `category_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `category_name` varchar(255) CHARACTER SET utf8 NOT NULL,
  `category_type` varchar(255) CHARACTER SET utf8 NOT NULL,
  `base_type` varchar(40) CHARACTER SET utf8 NOT NULL,
  `image` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `points_projects`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `points_projects` (
  `point_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned NOT NULL,
  `point_value` float unsigned NOT NULL,
  `point_created_at` datetime NOT NULL,
  `point_type_id` int(10) unsigned NOT NULL,
  `point_units` bigint(20) NOT NULL,
  `point_level` int(1) NOT NULL DEFAULT '0',
  `project_course_id` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`point_id`),
  KEY `fk_points_projects_projects1_idx` (`project_id`),
  KEY `fk_points_projects_points_types1_idx` (`point_type_id`),
  KEY `project_course_id` (`project_course_id`),
  CONSTRAINT `fk_points_projects_points_types1` FOREIGN KEY (`point_type_id`) REFERENCES `points_types` (`type_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_points_projects_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `points_projects_project_course_project_course_id_fk` FOREIGN KEY (`project_course_id`) REFERENCES `project_course` (`project_course_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `points_types`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `points_types` (
  `type_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `type_name` varchar(255) NOT NULL,
  `type_unit_value` varchar(1024) NOT NULL,
  `type_max_unit` varchar(1024) DEFAULT NULL,
  `type_max_points` int(11) DEFAULT NULL,
  `type_category_id` int(10) unsigned NOT NULL,
  `type_badge_name` varchar(255) NOT NULL,
  `type_badge_desc` text NOT NULL,
  `type_badge_img` varchar(50) NOT NULL,
  `type_calculation_variant` varchar(50) NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `type_active` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`type_id`),
  UNIQUE KEY `type_name_UNIQUE` (`type_name`,`course_id`),
  KEY `fk_points_events_types_points_categories1_idx` (`type_category_id`),
  KEY `points_types_course_course_id_fk` (`course_id`),
  CONSTRAINT `fk_points_events_types_points_categories1` FOREIGN KEY (`type_category_id`) REFERENCES `points_categories` (`category_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `points_types_course_course_id_fk` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `prizes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `prizes` (
  `prize_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `prize_level` varchar(255) NOT NULL,
  `prize_level_int` int(11) NOT NULL,
  `prize_desc` text NOT NULL,
  `prize_icon` varchar(255) NOT NULL,
  `prize_edition` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`prize_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_ambassador`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_ambassador` (
  `project_id` int(10) unsigned NOT NULL,
  `ambassador_total_reach` int(11) DEFAULT NULL,
  `ambassador_promotion_supplies` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`project_id`),
  KEY `fk_project_ambassador_projects1_idx` (`project_id`),
  CONSTRAINT `fk_project_ambassador_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_course`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_course` (
  `project_course_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned DEFAULT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `course_id` int(10) unsigned DEFAULT NULL,
  `course_status` int(10) unsigned DEFAULT NULL,
  `course_payment_status` varchar(45) DEFAULT NULL,
  `member_active` tinyint(1) NOT NULL DEFAULT '1',
  `course_finished_at` datetime DEFAULT NULL,
  `course_primary` tinyint(1) NOT NULL DEFAULT '1',
  `member_created_at` datetime NOT NULL,
  PRIMARY KEY (`project_course_id`),
  KEY `fk_project_course_projects1_idx` (`project_id`),
  KEY `fk_project_course_users1_idx` (`user_id`),
  KEY `fk_project_course_course1_idx` (`course_id`),
  CONSTRAINT `fk_project_course_course1` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_project_course_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_project_course_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_course_article`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_course_article` (
  `article_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned DEFAULT NULL,
  `seen_at` datetime DEFAULT NULL,
  PRIMARY KEY (`article_id`,`user_id`),
  KEY `fk_articles_has_users_articles1_idx` (`article_id`),
  KEY `fk_project_course_article_projects1_idx` (`project_id`),
  KEY `fk_project_course_article_users1_idx` (`user_id`),
  CONSTRAINT `fk_articles_has_users_articles1` FOREIGN KEY (`article_id`) REFERENCES `articles` (`article_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_project_course_article_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_project_course_article_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_course_card`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_course_card` (
  `card_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned NOT NULL,
  `stage_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `card_data` json NOT NULL,
  `card_updated_at` datetime NOT NULL,
  PRIMARY KEY (`card_id`,`stage_id`),
  KEY `fk_project_course_card_projects1_idx` (`project_id`),
  KEY `fk_project_course_card_course_stage1_idx` (`stage_id`,`course_id`),
  CONSTRAINT `fk_project_course_card_course_stage1` FOREIGN KEY (`stage_id`, `course_id`) REFERENCES `course_stage` (`stage_id`, `course_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_project_course_card_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_data`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_data` (
  `project_id` int(10) unsigned NOT NULL,
  `project_beneficiary` int(11) DEFAULT '0',
  `project_budget` int(11) DEFAULT '0',
  `project_format` int(10) unsigned DEFAULT NULL,
  `project_topic` int(10) unsigned DEFAULT NULL,
  `project_desc` varchar(1000) DEFAULT NULL,
  `project_desc_long` text,
  `school_id` int(10) unsigned DEFAULT NULL,
  `logo_image` int(10) unsigned DEFAULT NULL,
  `project_competition` tinyint(1) DEFAULT '1',
  `project_name` varchar(255) DEFAULT NULL,
  `project_name_slug` varchar(255) DEFAULT NULL,
  `project_communication_reach` int(11) DEFAULT NULL,
  `project_facebook_link` varchar(255) DEFAULT NULL,
  `project_video_link` varchar(255) DEFAULT NULL,
  `project_beneficiary_planning` bigint(19) unsigned DEFAULT NULL,
  `project_budget_planning` bigint(20) DEFAULT NULL,
  `project_budget_other_sources` bigint(20) DEFAULT NULL,
  `project_communication_reach_planning` bigint(20) DEFAULT NULL,
  `project_jobs_count_planning` bigint(20) DEFAULT NULL,
  `project_jobs_count_execution` bigint(20) DEFAULT NULL,
  `project_partners_count_planning` bigint(20) DEFAULT NULL,
  `project_partners_count_execution` bigint(20) DEFAULT NULL,
  `project_reason` bigint(20) DEFAULT NULL,
  `project_media_articles_planning` bigint(20) DEFAULT NULL,
  `project_media_articles_execution` bigint(20) DEFAULT NULL,
  `project_communication_channels_count_planning` int(20) DEFAULT NULL,
  `project_communication_channels_count` int(20) DEFAULT NULL,
  PRIMARY KEY (`project_id`),
  KEY `fk_project_data_projects1_idx` (`project_id`),
  KEY `fk_project_data_schools1_idx` (`school_id`),
  KEY `fk_project_data_project_format1_idx` (`project_format`),
  KEY `fk_project_data_project_topic1_idx` (`project_topic`),
  KEY `project_name_slug` (`project_name_slug`),
  KEY `logo_image` (`logo_image`),
  CONSTRAINT `fk_project_data_project_format1` FOREIGN KEY (`project_format`) REFERENCES `project_format` (`format_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_project_data_project_topic1` FOREIGN KEY (`project_topic`) REFERENCES `project_topic` (`topic_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_project_data_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_project_data_schools1` FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `project_data_ibfk_1` FOREIGN KEY (`logo_image`) REFERENCES `files` (`file_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_format`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_format` (
  `format_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `format_name` varchar(45) NOT NULL,
  `format_active` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`format_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_leader`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_leader` (
  `project_id` int(10) unsigned NOT NULL,
  `project_attractions_count` int(11) DEFAULT NULL,
  `project_attenders_count` int(11) DEFAULT NULL,
  `event_name` varchar(255) DEFAULT NULL,
  `event_name_slug` varchar(255) DEFAULT NULL,
  `event_desc` varchar(1000) DEFAULT NULL,
  `event_place` varchar(255) DEFAULT NULL,
  `event_fb_link` varchar(255) DEFAULT NULL,
  `event_date` datetime DEFAULT NULL,
  `event_name_invite` varchar(255) DEFAULT NULL,
  `event_place_invite` varchar(255) DEFAULT NULL,
  `event_date_invite` varchar(255) DEFAULT NULL,
  `logo_image` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`project_id`),
  KEY `fk_project_leader_projects1_idx` (`project_id`),
  CONSTRAINT `fk_project_leader_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_members_invitations`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_members_invitations` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(11) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `response` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `responded_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `project_id` (`project_id`),
  CONSTRAINT `project_members_invitations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `project_members_invitations_ibfk_2` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_members_join_request`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_members_join_request` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(11) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `response` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `responded_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `project_id` (`project_id`),
  CONSTRAINT `project_members_join_request_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `project_members_join_request_ibfk_2` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_members_removes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_members_removes` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(11) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `reason` varchar(1000) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `project_id` (`project_id`),
  CONSTRAINT `project_members_removes_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `project_members_removes_ibfk_2` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_members_resignations`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_members_resignations` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(11) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `reason` varchar(1000) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  `resolution` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `responded_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `project_id` (`project_id`),
  CONSTRAINT `project_members_resignations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `project_members_resignations_ibfk_2` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_notes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_notes` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned NOT NULL,
  `note` varchar(1000) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  `created_by` int(10) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  KEY `project_id` (`project_id`),
  KEY `created_by` (`created_by`),
  CONSTRAINT `project_notes_ibfk_1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`),
  CONSTRAINT `project_notes_ibfk_2` FOREIGN KEY (`created_by`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_partners`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_partners` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned NOT NULL,
  `partner_id` varchar(15) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  `phone_no` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `reg_perm` tinyint(1) DEFAULT '1',
  `active` tinyint(1) DEFAULT '1',
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `moderation_status` varchar(8) COLLATE utf8_unicode_ci NOT NULL DEFAULT 'waiting',
  PRIMARY KEY (`id`),
  KEY `project_id` (`project_id`),
  KEY `partner_id` (`partner_id`),
  CONSTRAINT `project_partners_ibfk_1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE,
  CONSTRAINT `project_partners_ibfk_2` FOREIGN KEY (`partner_id`) REFERENCES `partners` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `project_topic`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `project_topic` (
  `topic_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `topic_name` varchar(45) NOT NULL,
  `topic_active` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects` (
  `project_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `internal_id` char(26) CHARACTER SET ascii DEFAULT NULL,
  `project_owner_user_id` int(10) unsigned NOT NULL,
  `project_mentor_user_id` int(10) unsigned DEFAULT NULL,
  `project_mentor_project_id` int(10) unsigned DEFAULT NULL,
  `project_name` varchar(255) DEFAULT NULL,
  `project_name_slug` varchar(255) DEFAULT NULL,
  `project_desc` text,
  `project_active` tinyint(1) NOT NULL DEFAULT '1',
  `project_visible` tinyint(1) NOT NULL DEFAULT '1',
  `project_type` varchar(45) DEFAULT NULL,
  `project_card_editable` tinyint(1) NOT NULL DEFAULT '1',
  `project_created_at` datetime NOT NULL,
  `project_blocked_at` datetime DEFAULT NULL,
  `project_blocked_by` int(10) unsigned DEFAULT NULL,
  `project_completed` tinyint(1) NOT NULL DEFAULT '0',
  `project_completed_at` datetime DEFAULT NULL,
  `project_deadline` date DEFAULT NULL,
  `project_deadline_prolonged` tinyint(1) NOT NULL DEFAULT '0',
  `project_started_at` datetime DEFAULT NULL,
  `project_points` float NOT NULL DEFAULT '0',
  `project_invitation_key` varchar(45) NOT NULL,
  `team_image` varchar(255) DEFAULT NULL,
  `logo_image` int(10) unsigned DEFAULT NULL,
  `project_partner_user_id` int(10) unsigned DEFAULT NULL,
  `project_competition` tinyint(1) NOT NULL DEFAULT '0',
  `project_topic` int(10) unsigned DEFAULT NULL,
  `project_format` int(10) unsigned DEFAULT NULL,
  `project_recruit` tinyint(1) NOT NULL DEFAULT '1',
  `project_stared` tinyint(1) NOT NULL DEFAULT '0',
  `project_can_join_stage` tinyint(1) NOT NULL DEFAULT '1',
  `project_can_join_members` tinyint(1) NOT NULL DEFAULT '1',
  `project_updated_at` datetime DEFAULT NULL,
  `school_id` int(10) unsigned DEFAULT NULL,
  `project_edition` varchar(40) DEFAULT NULL,
  `mentor` varchar(256) DEFAULT NULL,
  `g_normalized_name` varchar(255) GENERATED ALWAYS AS (if((isnull(`project_name_slug`) or (`project_name_slug` = '') or (replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(`project_name_slug`,'0',''),'1',''),'2',''),'3',''),'4',''),'5',''),'6',''),'7',''),'8',''),'9',''),'-',''),'+',''),',',''),'&',''),'?',''),'!',''),':',''),'(',''),')',''),'/',''),'\\',''),'„',''),'”',''),'_','') = '')),NULL,lower(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(`project_name_slug`,'0',''),'1',''),'2',''),'3',''),'4',''),'5',''),'6',''),'7',''),'8',''),'9',''),'-',''),'+',''),',',''),'&',''),'?',''),'!',''),':',''),'(',''),')',''),'/',''),'\\',''),'„',''),'”',''),'_','')))) STORED,
  PRIMARY KEY (`project_id`),
  UNIQUE KEY `internal_id` (`internal_id`),
  KEY `fk_projects_users_idx` (`project_owner_user_id`),
  KEY `fk_projects_users1_idx` (`project_blocked_by`),
  KEY `fk_projects_users2_idx` (`project_mentor_user_id`),
  KEY `fk_projects_users3_idx` (`project_partner_user_id`),
  KEY `project_type` (`project_type`),
  KEY `projects_schools_school_id_fk` (`school_id`),
  KEY `fk_projects_projects1_idx` (`project_mentor_project_id`),
  KEY `g_normalized_name` (`g_normalized_name`),
  KEY `project_name_slug` (`project_name_slug`),
  KEY `logo_image` (`logo_image`),
  KEY `project_topic` (`project_topic`),
  KEY `project_format` (`project_format`),
  FULLTEXT KEY `project_name` (`project_name`) /*!50100 WITH PARSER `ngram` */ ,
  CONSTRAINT `fk_projects_project_type` FOREIGN KEY (`project_type`) REFERENCES `course_base_type` (`base_type_name`) ON DELETE NO ACTION ON UPDATE CASCADE,
  CONSTRAINT `fk_projects_projects1` FOREIGN KEY (`project_mentor_project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_projects_users` FOREIGN KEY (`project_owner_user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_projects_users1` FOREIGN KEY (`project_blocked_by`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_projects_users2` FOREIGN KEY (`project_mentor_user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_projects_users3` FOREIGN KEY (`project_partner_user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `projects_ibfk_1` FOREIGN KEY (`logo_image`) REFERENCES `files` (`file_id`),
  CONSTRAINT `projects_ibfk_2` FOREIGN KEY (`project_topic`) REFERENCES `project_topic` (`topic_id`),
  CONSTRAINT `projects_ibfk_3` FOREIGN KEY (`project_format`) REFERENCES `project_format` (`format_id`),
  CONSTRAINT `projects_schools_school_id_fk` FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects_files`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects_files` (
  `file_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `file_type` varchar(255) NOT NULL,
  KEY `fk_project_files_files1_idx` (`file_id`),
  KEY `fk_project_files_projects1_idx` (`project_id`),
  CONSTRAINT `fk_project_files_files1` FOREIGN KEY (`file_id`) REFERENCES `files` (`file_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_project_files_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects_history`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects_history` (
  `project_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `project_original_id` bigint(20) NOT NULL,
  `project_name` varchar(255) NOT NULL,
  `project_edition` varchar(255) NOT NULL,
  `project_format` varchar(255) NOT NULL,
  `project_topic` varchar(255) NOT NULL,
  `project_active` tinyint(1) NOT NULL DEFAULT '1',
  `project_visible` tinyint(1) NOT NULL DEFAULT '1',
  `project_logo_file_id` int(10) unsigned DEFAULT NULL,
  `project_wolf` int(11) NOT NULL DEFAULT '0',
  `project_city` varchar(255) NOT NULL,
  `project_www` varchar(512) NOT NULL,
  `project_context_id` varchar(40) DEFAULT NULL,
  `project_desc` text,
  PRIMARY KEY (`project_id`),
  KEY `fk_projects_history_files1_idx` (`project_logo_file_id`),
  CONSTRAINT `fk_projects_history_files1` FOREIGN KEY (`project_logo_file_id`) REFERENCES `files` (`file_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects_history_members`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects_history_members` (
  `member_id` int(11) NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned NOT NULL,
  `member_active` tinyint(1) NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`member_id`),
  KEY `fk_projects_history_members_projects_history1_idx` (`project_id`),
  KEY `fk_projects_history_members_users1_idx` (`user_id`),
  CONSTRAINT `fk_projects_history_members_projects_history1` FOREIGN KEY (`project_id`) REFERENCES `projects_history` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_projects_history_members_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects_keepers`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects_keepers` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `teacher_id` int(11) unsigned NOT NULL,
  `project_id` int(11) unsigned NOT NULL,
  `created_at` datetime NOT NULL,
  `moderation_status` varchar(8) NOT NULL DEFAULT 'waiting',
  `last_updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `teacher_id` (`teacher_id`,`project_id`),
  KEY `project_id` (`project_id`),
  CONSTRAINT `projects_keepers_ibfk_1` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `projects_keepers_ibfk_2` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects_members_points`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects_members_points` (
  `point_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `point_value` float unsigned NOT NULL,
  `point_created_at` datetime NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `stage_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`point_id`),
  KEY `fk_project_members_points_users1_idx` (`user_id`),
  KEY `fk_project_members_points_projects1_idx` (`project_id`),
  KEY `fk_project_members_points_stages1_idx` (`stage_id`),
  CONSTRAINT `fk_project_members_points_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_project_members_points_stages1` FOREIGN KEY (`stage_id`) REFERENCES `course_stage` (`stage_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_project_members_points_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects_prizes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects_prizes` (
  `project_prize_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `project_prize_created_at` datetime NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `prize_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`project_prize_id`),
  KEY `fk_project_prizes_projects1_idx` (`project_id`),
  KEY `fk_project_prizes_prizes1_idx` (`prize_id`),
  CONSTRAINT `fk_project_prizes_prizes1` FOREIGN KEY (`prize_id`) REFERENCES `prizes` (`prize_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_project_prizes_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects_requests`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects_requests` (
  `request_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `request_inviting_user_id` int(10) unsigned DEFAULT NULL,
  `request_invited_user_id` int(10) unsigned DEFAULT NULL,
  `project_id` int(10) unsigned DEFAULT NULL,
  `request_created_at` datetime NOT NULL,
  `request_needs_owner_confirmation` tinyint(1) NOT NULL DEFAULT '0',
  `request_owner_confirmed` tinyint(1) DEFAULT NULL,
  `request_needs_invited_confirmation` tinyint(1) NOT NULL DEFAULT '0',
  `request_invited_confirmed` tinyint(1) DEFAULT NULL,
  `request_owner_answered_at` datetime DEFAULT NULL,
  `request_invited_answered_at` datetime DEFAULT NULL,
  `request_active` tinyint(1) NOT NULL,
  `request_course_id` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`request_id`),
  KEY `fk_projects_invitations_users1_idx` (`request_inviting_user_id`),
  KEY `fk_projects_invitations_users2_idx` (`request_invited_user_id`),
  KEY `fk_projects_invitations_projects1_idx` (`project_id`),
  KEY `fk_projects_invitations_courses1_idx` (`request_course_id`),
  CONSTRAINT `fk_projects_invitations_courses1` FOREIGN KEY (`request_course_id`) REFERENCES `course` (`course_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_projects_invitations_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_projects_invitations_users1` FOREIGN KEY (`request_inviting_user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_projects_invitations_users2` FOREIGN KEY (`request_invited_user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `projects_stage`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `projects_stage` (
  `project_stage_id` int(10) NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned NOT NULL,
  `stage_id` int(10) unsigned NOT NULL,
  `stage_created_at` datetime NOT NULL,
  `stage_current` tinyint(1) NOT NULL DEFAULT '0',
  `stage_status` varchar(45) NOT NULL,
  `stage_created_by` int(11) unsigned DEFAULT NULL,
  `stage_creator_role` varchar(10) DEFAULT 'student',
  PRIMARY KEY (`project_stage_id`),
  KEY `fk_projects_status_projects1_idx` (`project_id`),
  KEY `fk_projects_stage_stages1_idx` (`stage_id`),
  KEY `current` (`stage_current`),
  KEY `stage_created_by` (`stage_created_by`),
  KEY `project_id` (`project_id`,`stage_status`,`stage_id`),
  CONSTRAINT `fk_projects_stage_stages1` FOREIGN KEY (`stage_id`) REFERENCES `course_stage` (`stage_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_projects_status_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `projects_stage_ibfk_1` FOREIGN KEY (`stage_created_by`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `questions`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `questions` (
  `question_id` int(10) unsigned NOT NULL,
  `stage_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `question_text` varchar(510) NOT NULL,
  `question_type` varchar(45) NOT NULL DEFAULT 'single-choice',
  `question_active` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`question_id`),
  KEY `fk_questions_course_stage1_idx` (`stage_id`,`course_id`),
  CONSTRAINT `fk_questions_course_stage1` FOREIGN KEY (`stage_id`, `course_id`) REFERENCES `course_stage` (`stage_id`, `course_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `questions_answers`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `questions_answers` (
  `answer_id` int(10) unsigned NOT NULL,
  `question_id` int(10) unsigned NOT NULL,
  `answer_text` varchar(512) NOT NULL,
  `answer_order` tinyint(3) unsigned NOT NULL,
  `answer_valid` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`answer_id`),
  KEY `fk_questions_answers_questions1_idx` (`question_id`),
  CONSTRAINT `fk_questions_answers_questions1` FOREIGN KEY (`question_id`) REFERENCES `questions` (`question_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `quiz`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `quiz` (
  `quiz_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned DEFAULT NULL,
  `stage_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `quiz_created_at` datetime NOT NULL,
  `quiz_result` int(11) DEFAULT NULL,
  `quiz_taken_on` datetime DEFAULT NULL,
  `quiz_passed` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`quiz_id`),
  KEY `fk_quiz_users1_idx` (`user_id`),
  KEY `fk_quiz_course_stage1_idx` (`stage_id`,`course_id`),
  KEY `fk_quiz_projects1_idx` (`project_id`),
  CONSTRAINT `fk_quiz_course_stage1` FOREIGN KEY (`stage_id`, `course_id`) REFERENCES `course_stage` (`stage_id`, `course_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_quiz_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_quiz_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `quiz_answers`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `quiz_answers` (
  `quiz_answer_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `answer_id` int(10) unsigned DEFAULT NULL,
  `quiz_id` int(10) unsigned NOT NULL,
  `question_id` int(10) unsigned NOT NULL,
  `answers_order` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`quiz_answer_id`),
  KEY `fk_user_answers_questions_answers1_idx` (`answer_id`),
  KEY `fk_user_answers_quiz1_idx` (`quiz_id`),
  KEY `fk_user_answers_questions1_idx` (`question_id`),
  CONSTRAINT `fk_user_answers_questions1` FOREIGN KEY (`question_id`) REFERENCES `questions` (`question_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_user_answers_questions_answers1` FOREIGN KEY (`answer_id`) REFERENCES `questions_answers` (`answer_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_user_answers_quiz1` FOREIGN KEY (`quiz_id`) REFERENCES `quiz` (`quiz_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `reason_unsubscribe`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `reason_unsubscribe` (
  `identity` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `reason` text NOT NULL,
  `message_type` varchar(128) NOT NULL,
  `unsubscribe_date` date NOT NULL,
  `communication_history_id` int(10) DEFAULT NULL,
  PRIMARY KEY (`identity`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `registration_discount_changes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `registration_discount_changes` (
  `registration_discount_change_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `valid_from` datetime NOT NULL,
  `valid_till` datetime NOT NULL,
  `discount_amount` int(10) unsigned NOT NULL DEFAULT '20',
  `registering_user_text` varchar(128) NOT NULL DEFAULT 'Za dołączenie z polecenia znajomego',
  `inviting_user_text` varchar(128) NOT NULL DEFAULT 'Zaproszenie osoby, która ukończyła projekt',
  `wallet_hello_text` varchar(128) NOT NULL,
  `wallet_body_text` text NOT NULL,
  `wallet_bottom_text` text NOT NULL,
  `wallet_avatar_file_id` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`registration_discount_change_id`),
  KEY `wallet_avatar_file_id` (`wallet_avatar_file_id`),
  CONSTRAINT `registration_discount_changes_ibfk_1` FOREIGN KEY (`wallet_avatar_file_id`) REFERENCES `files` (`file_id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `removes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `removes` (
  `remove_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `remove_reason` text NOT NULL,
  `remove_created_at` datetime NOT NULL,
  `remove_active` tinyint(1) NOT NULL,
  `remove_answered_at` datetime DEFAULT NULL,
  `remove_user_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `removing_user_id` int(10) unsigned NOT NULL,
  `remove_answer` tinyint(1) DEFAULT NULL,
  `current_mentor_user_id` int(10) unsigned DEFAULT NULL,
  `current_stage_id` int(10) unsigned DEFAULT NULL,
  `course_id` int(10) unsigned DEFAULT NULL,
  `include_in_mentor_stats` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`remove_id`),
  KEY `fk_removes_users1_idx` (`remove_user_id`),
  KEY `fk_removes_projects1_idx` (`project_id`),
  KEY `fk_removes_users2_idx` (`removing_user_id`),
  KEY `fk_removes_users3_idx` (`current_mentor_user_id`),
  KEY `fk_removes_stages1_idx` (`current_stage_id`),
  KEY `fk_removes_courses1_idx` (`course_id`),
  CONSTRAINT `fk_removes_courses1` FOREIGN KEY (`course_id`) REFERENCES `course` (`course_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_removes_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_removes_stages1` FOREIGN KEY (`current_stage_id`) REFERENCES `course_stage` (`stage_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_removes_users1` FOREIGN KEY (`remove_user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_removes_users2` FOREIGN KEY (`removing_user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_removes_users3` FOREIGN KEY (`current_mentor_user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `resignations`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `resignations` (
  `resignation_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `resignation_created_at` datetime NOT NULL,
  `resignation_reason` text NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `new_owner_id` int(10) unsigned DEFAULT NULL,
  `resignation_answered_at` datetime DEFAULT NULL,
  `resignation_active` tinyint(1) NOT NULL,
  `resignation_answer` tinyint(1) DEFAULT NULL,
  `current_mentor_user_id` int(10) unsigned DEFAULT NULL,
  `current_stage_id` int(10) unsigned NOT NULL,
  `include_in_mentor_stats` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`resignation_id`),
  KEY `fk_resignations_projects1_idx` (`project_id`),
  KEY `fk_resignations_users1_idx` (`user_id`),
  KEY `fk_resignations_users2_idx` (`new_owner_id`),
  KEY `fk_resignations_users3_idx` (`current_mentor_user_id`),
  KEY `fk_resignations_stages1_idx` (`current_stage_id`),
  CONSTRAINT `fk_resignations_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_resignations_stages1` FOREIGN KEY (`current_stage_id`) REFERENCES `course_stage` (`stage_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_resignations_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_resignations_users2` FOREIGN KEY (`new_owner_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_resignations_users3` FOREIGN KEY (`current_mentor_user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `school_subjects`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `school_subjects` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `position` int(11) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `schools`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `schools` (
  `school_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `school_name` varchar(255) NOT NULL,
  `school_lat` varchar(255) DEFAULT NULL,
  `school_lng` varchar(255) DEFAULT NULL,
  `school_active` tinyint(1) NOT NULL,
  `school_address` varchar(255) DEFAULT NULL,
  `school_street` varchar(255) DEFAULT NULL,
  `school_apt_no` varchar(255) DEFAULT NULL,
  `school_postal_code` varchar(255) DEFAULT NULL,
  `school_phone` varchar(255) DEFAULT NULL,
  `school_www` varchar(255) DEFAULT NULL,
  `school_city` varchar(255) NOT NULL,
  `school_patron` varchar(255) DEFAULT NULL,
  `school_ext_id` varchar(255) DEFAULT NULL,
  `school_voivodeship_code` varchar(255) NOT NULL,
  `school_commune_code` varchar(255) DEFAULT NULL,
  `school_district_code` varchar(255) DEFAULT NULL,
  `school_address_for_google` varchar(255) DEFAULT NULL,
  `school_type_code` varchar(45) DEFAULT NULL,
  `school_complexity_code` varchar(45) DEFAULT NULL,
  `school_age_class_code` varchar(45) DEFAULT NULL,
  `school_fax` varchar(255) DEFAULT NULL,
  `school_post` varchar(45) DEFAULT NULL,
  `school_audience_code` varchar(45) DEFAULT NULL,
  `school_students_code` varchar(45) DEFAULT NULL,
  `school_speciality_code` varchar(45) DEFAULT NULL,
  `school_level` varchar(255) DEFAULT 'high-school',
  `school_mentor_type` varchar(256) DEFAULT NULL,
  `school_rspo` int(10) unsigned DEFAULT NULL,
  `school_flat_no` varchar(45) DEFAULT NULL,
  `school_email` varchar(255) DEFAULT NULL,
  `school_audience` varchar(255) DEFAULT NULL,
  `school_principal` varchar(255) DEFAULT NULL,
  `school_managing_entity` varchar(255) DEFAULT NULL,
  `school_complex` varchar(255) DEFAULT NULL,
  `school_students_count` int(11) DEFAULT '0',
  `school_students_count_2018` int(11) unsigned DEFAULT NULL,
  `type_for_analytics` varchar(30) NOT NULL DEFAULT 'high-school',
  PRIMARY KEY (`school_id`),
  KEY `school_lat` (`school_lat`),
  KEY `school_lng` (`school_lng`),
  KEY `school_voivodeship_code` (`school_voivodeship_code`),
  KEY `school_city` (`school_city`),
  FULLTEXT KEY `name_full` (`school_name`),
  CONSTRAINT `schools_ibfk_1` FOREIGN KEY (`school_voivodeship_code`) REFERENCES `voivodeships` (`voivodeship_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `schools_ambassadors_stats`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `schools_ambassadors_stats` (
  `school_id` int(10) unsigned NOT NULL,
  `project_id` int(10) unsigned NOT NULL,
  `guests_count` int(10) NOT NULL DEFAULT '0',
  PRIMARY KEY (`school_id`,`project_id`),
  KEY `fk_schools_ambassadors_stats_schools1_idx` (`school_id`),
  KEY `fk_schools_ambassadors_stats_projects1_idx` (`project_id`),
  CONSTRAINT `fk_schools_ambassadors_stats_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_schools_ambassadors_stats_schools1` FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `session`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `session` (
  `id` char(32) NOT NULL,
  `modified` int(11) DEFAULT NULL,
  `lifetime` int(11) DEFAULT NULL,
  `data` text,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `shortener_links`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `shortener_links` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `short_link` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `url` varchar(2500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `visit_counter` bigint(20) NOT NULL,
  `created_at` datetime NOT NULL,
  `created_by` int(11) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `short_link` (`short_link`),
  KEY `created_by` (`created_by`),
  CONSTRAINT `shortener_links_ibfk_1` FOREIGN KEY (`created_by`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `stage_notes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `stage_notes` (
  `project_stage_id` int(10) NOT NULL,
  `note` varchar(1000) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`project_stage_id`),
  CONSTRAINT `stage_notes_ibfk_1` FOREIGN KEY (`project_stage_id`) REFERENCES `projects_stage` (`project_stage_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `system_notifications`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `system_notifications` (
  `notification_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned DEFAULT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `notification_event` varchar(255) NOT NULL,
  `notification_created_at` datetime NOT NULL,
  `notification_data_hash` varchar(255) DEFAULT NULL,
  `notification_sent` tinyint(4) NOT NULL,
  PRIMARY KEY (`notification_id`),
  KEY `fk_system_notifications_projects1_idx` (`project_id`),
  KEY `fk_system_notifications_users1_idx` (`user_id`),
  CONSTRAINT `fk_system_notifications_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_system_notifications_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `teachers`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `teachers` (
  `id` int(11) unsigned NOT NULL,
  `internal_id` char(26) CHARACTER SET ascii NOT NULL,
  `business_economy_teacher` tinyint(1) DEFAULT NULL,
  `subject_taught` varchar(120) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `internal_id` (`internal_id`),
  CONSTRAINT `teachers_ibfk_1` FOREIGN KEY (`id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `teachers_e_learnings`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `teachers_e_learnings` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `teacher_id` int(11) unsigned NOT NULL,
  `e_learning_id` int(11) unsigned NOT NULL,
  `completed_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `teacher_id` (`teacher_id`,`e_learning_id`),
  KEY `e_learning_id` (`e_learning_id`),
  CONSTRAINT `teachers_e_learnings_ibfk_1` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `teachers_e_learnings_ibfk_2` FOREIGN KEY (`e_learning_id`) REFERENCES `e_learnings` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `teachers_participating_events`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `teachers_participating_events` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `teacher_id` int(11) unsigned NOT NULL,
  `event_id` int(11) unsigned NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `teacher_id` (`teacher_id`,`event_id`),
  CONSTRAINT `teachers_participating_events_ibfk_1` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `teachers_school_subjects`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `teachers_school_subjects` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `teacher_id` int(11) unsigned NOT NULL,
  `school_subject_id` int(11) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `teacher_id` (`teacher_id`,`school_subject_id`),
  KEY `school_subject_id` (`school_subject_id`),
  CONSTRAINT `teachers_school_subjects_ibfk_1` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`) ON UPDATE NO ACTION,
  CONSTRAINT `teachers_school_subjects_ibfk_2` FOREIGN KEY (`school_subject_id`) REFERENCES `school_subjects` (`id`) ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `teachers_schools`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `teachers_schools` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `teacher_id` int(11) unsigned NOT NULL,
  `school_id` int(11) unsigned NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `teacher_id` (`teacher_id`,`school_id`),
  KEY `school_id` (`school_id`),
  CONSTRAINT `teachers_schools_ibfk_1` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE,
  CONSTRAINT `teachers_schools_ibfk_2` FOREIGN KEY (`school_id`) REFERENCES `schools` (`school_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `teams`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `teams` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `header` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `icon` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(600) COLLATE utf8mb4_unicode_ci NOT NULL,
  `members` json NOT NULL,
  `link` varchar(300) COLLATE utf8mb4_unicode_ci NOT NULL,
  `link_text` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `tokens`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `tokens` (
  `token_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `token_hash` varchar(255) NOT NULL,
  `token_active` tinyint(4) NOT NULL,
  `token_created_at` datetime NOT NULL,
  `token_used_at` datetime DEFAULT NULL,
  PRIMARY KEY (`token_id`),
  KEY `fk_tokens_projects1_idx` (`project_id`),
  KEY `fk_tokens_users1_idx` (`user_id`),
  KEY `token_hash_index1` (`token_hash`),
  CONSTRAINT `fk_tokens_projects1` FOREIGN KEY (`project_id`) REFERENCES `projects` (`project_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_tokens_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `trained_teachers`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `trained_teachers` (
  `trained_teachers_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `trained_teachers_email` varchar(255) NOT NULL,
  `trained_teachers_created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`trained_teachers_id`),
  UNIQUE KEY `trained_teachers_email` (`trained_teachers_email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `translations`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `translations` (
  `identity` int(5) NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `text` text NOT NULL,
  `label` varchar(64) NOT NULL,
  PRIMARY KEY (`identity`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `user_news`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `user_news` (
  `news_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `for_logged_users` tinyint(1) DEFAULT '1',
  UNIQUE KEY `user_news_news_id_user_id_uindex` (`news_id`,`user_id`),
  KEY `user_news_users_user_id_fk` (`user_id`),
  CONSTRAINT `user_news_news_news_id_fk` FOREIGN KEY (`news_id`) REFERENCES `news` (`news_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `user_news_users_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `user_partners`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `user_partners` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `partner_id` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `active` tinyint(1) DEFAULT '1',
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `user_sso`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `user_sso` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(11) unsigned NOT NULL,
  `provider` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `token` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`,`provider`),
  UNIQUE KEY `provider` (`provider`,`token`),
  CONSTRAINT `user_sso_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `user_tokens`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `user_tokens` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `token` varchar(36) DEFAULT NULL,
  `purpose` varchar(50) NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `created_at` datetime NOT NULL,
  `used_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `token` (`token`,`purpose`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `user_tokens_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users` (
  `user_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id_fb` varchar(255) CHARACTER SET utf8 DEFAULT NULL,
  `user_name` varchar(255) CHARACTER SET utf8 NOT NULL,
  `user_surname` varchar(255) CHARACTER SET utf8 NOT NULL,
  `user_email` varchar(255) CHARACTER SET utf8 DEFAULT NULL,
  `user_pass_hash` varchar(255) CHARACTER SET utf8 DEFAULT NULL,
  `user_fb_token` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `user_city` varchar(255) CHARACTER SET utf8 DEFAULT NULL,
  `user_phone_no` varchar(9) CHARACTER SET utf8 DEFAULT NULL,
  `user_accept_1` tinyint(1) NOT NULL,
  `user_accept_2` tinyint(1) NOT NULL,
  `user_accept_3` tinyint(1) NOT NULL DEFAULT '0',
  `user_accept_4` tinyint(1) NOT NULL DEFAULT '0',
  `user_accept_5` tinyint(1) NOT NULL DEFAULT '0',
  `user_active` tinyint(1) NOT NULL DEFAULT '1',
  `user_created_at` datetime NOT NULL,
  `user_desc` text CHARACTER SET utf8,
  `user_avatar_file_id` int(10) unsigned DEFAULT NULL,
  `user_school_id` int(10) unsigned DEFAULT NULL,
  `user_registered_at` datetime DEFAULT NULL,
  `user_register_token` varchar(255) CHARACTER SET utf8 DEFAULT NULL,
  `user_register_mail_sent_at` datetime DEFAULT NULL,
  `user_invited_project_id` int(10) unsigned DEFAULT NULL,
  `user_invited_token` varchar(255) CHARACTER SET utf8 DEFAULT NULL,
  `user_remind_token` varchar(64) CHARACTER SET utf8 DEFAULT NULL,
  `user_remind_token_created_at` datetime DEFAULT NULL,
  `user_roles` json NOT NULL,
  `user_is_moderator` tinyint(1) NOT NULL DEFAULT '0',
  `user_last_login_at` datetime DEFAULT NULL,
  `user_seen_tutorials` varchar(1024) CHARACTER SET utf8 DEFAULT NULL,
  `user_mailing` tinyint(1) NOT NULL DEFAULT '1',
  `user_recruit` tinyint(1) NOT NULL DEFAULT '1',
  `user_psid_fb` varchar(32) CHARACTER SET utf8 DEFAULT NULL,
  `user_default_communication_channel` json DEFAULT NULL,
  `user_messenger_nick` varchar(32) COLLATE utf8_unicode_ci DEFAULT NULL,
  `user_virtual_money` int(11) NOT NULL DEFAULT '0',
  `user_birthday` date DEFAULT NULL,
  `user_visible` tinyint(1) NOT NULL DEFAULT '1',
  `user_popup_viewed` json DEFAULT NULL,
  `user_temporary_email` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `g_surname_name` varchar(511) CHARACTER SET utf8 COLLATE utf8_polish_ci GENERATED ALWAYS AS (convert(concat(`user_surname`,' ',`user_name`) using utf8)) STORED,
  `g_order_low_priority` int(1) GENERATED ALWAYS AS (if(((`user_surname` like '%.%') or (`user_surname` like '-%') or (`user_surname` like '%-') or (`user_surname` like 'a') or (`user_surname` like 'aa') or (`user_surname` like 'aaa') or (`user_surname` like 'abc') or (`user_surname` like '%0%') or (`user_surname` like '%1%') or (`user_surname` like '%2%') or (`user_surname` like '%3%') or (`user_surname` like '%4%') or (`user_surname` like '%5%') or (`user_surname` like '%6%') or (`user_surname` like '%7%') or (`user_surname` like '%8%') or (`user_surname` like '%9%') or (`user_name` like '%.%') or (`user_name` like '-%') or (`user_name` like '%-') or (`user_name` like 'a') or (`user_name` like 'aa') or (`user_name` like 'aaa') or (`user_name` like 'abc') or (`user_name` like '%0%') or (`user_name` like '%1%') or (`user_name` like '%2%') or (`user_name` like '%3%') or (`user_name` like '%4%') or (`user_name` like '%5%') or (`user_name` like '%6%') or (`user_name` like '%7%') or (`user_name` like '%8%') or (`user_name` like '%9%')),1,0)) STORED,
  `g_name_surname` varchar(511) CHARACTER SET utf8 COLLATE utf8_polish_ci GENERATED ALWAYS AS (convert(concat(trim(`user_name`),' ',trim(`user_surname`)) using utf8)) STORED,
  `g_is_activated_user` tinyint(1) GENERATED ALWAYS AS (((`user_active` = 1) and (`user_visible` = 1) and (`user_registered_at` is not null))) STORED,
  `g_is_teacher` tinyint(1) NOT NULL,
  `school_subjects_updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `user_email_UNIQUE` (`user_email`),
  UNIQUE KEY `user_id_fb_2` (`user_id_fb`),
  KEY `fk_users_files1_idx` (`user_avatar_file_id`),
  KEY `fk_users_schools1_idx` (`user_school_id`),
  KEY `fk_users_projects1_idx` (`user_invited_project_id`),
  KEY `user_visible_idx` (`user_visible`),
  KEY `g_surname_name` (`g_surname_name`),
  KEY `g_order_low_priority` (`g_order_low_priority`),
  KEY `user_id_fb` (`user_id_fb`),
  KEY `user_register_token` (`user_register_token`),
  KEY `g_is_teacher` (`g_is_teacher`),
  FULLTEXT KEY `g_name_surname` (`g_name_surname`),
  CONSTRAINT `fk_users_files1` FOREIGN KEY (`user_avatar_file_id`) REFERENCES `files` (`file_id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_users_projects1` FOREIGN KEY (`user_invited_project_id`) REFERENCES `projects` (`project_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_users_schools1` FOREIGN KEY (`user_school_id`) REFERENCES `schools` (`school_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users_certificates`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users_certificates` (
  `user_certificate_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `certificate_id` varchar(255) NOT NULL,
  `certificate_granted_at` datetime NOT NULL,
  `certificate_active` tinyint(1) NOT NULL DEFAULT '1',
  `certificate_edition` varchar(255) NOT NULL,
  `certificate_first_generate_at` datetime DEFAULT NULL,
  `certificate_user_name` varchar(255) DEFAULT NULL,
  `certificate_user_surname` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`user_certificate_id`),
  KEY `fk_users_certificates_certificates1_idx` (`certificate_id`),
  KEY `fk_users_certificates_users1_idx` (`user_id`),
  CONSTRAINT `fk_users_certificates_certificates1` FOREIGN KEY (`certificate_id`) REFERENCES `certificates` (`certificate_id`) ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_users_certificates_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users_history_prizes`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users_history_prizes` (
  `history_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned DEFAULT NULL,
  `user_prize_desc` varchar(255) NOT NULL,
  `user_prize_edition` varchar(255) NOT NULL,
  `user_prize_level` varchar(255) NOT NULL,
  `user_prize_level_int` int(11) NOT NULL,
  `user_experience_desc` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`history_id`),
  KEY `fk_users_history_prizes_users1_idx` (`user_id`),
  CONSTRAINT `fk_users_history_prizes_users1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `virtual_money_history`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `virtual_money_history` (
  `history_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `virtual_money_amount` int(11) NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `history_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `history_description` varchar(255) NOT NULL,
  PRIMARY KEY (`history_id`),
  KEY `virtual_money_history_users_user_id_fk` (`user_id`),
  CONSTRAINT `virtual_money_history_users_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `voivodeships`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `voivodeships` (
  `voivodeship_id` varchar(5) NOT NULL,
  `voivodeship_name` varchar(128) NOT NULL,
  PRIMARY KEY (`voivodeship_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `work_industries`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `work_industries` (
  `industry_id` int(10) unsigned NOT NULL,
  `industry_name` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`industry_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!50112 SET @disable_bulk_load = IF (@is_rocksdb_supported, 'SET SESSION rocksdb_bulk_load = @old_rocksdb_bulk_load', 'SET @dummy_rocksdb_bulk_load = 0') */;
/*!50112 PREPARE s FROM @disable_bulk_load */;
/*!50112 EXECUTE s */;
/*!50112 DEALLOCATE PREPARE s */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-06 13:29:35
