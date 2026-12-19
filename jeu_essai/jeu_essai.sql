-- MySQL dump 10.13  Distrib 8.0.46, for Linux (aarch64)
--
-- Host: localhost    Database: studia_jeu_essai
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',3,'add_permission'),(6,'Can change permission',3,'change_permission'),(7,'Can delete permission',3,'delete_permission'),(8,'Can view permission',3,'view_permission'),(9,'Can add group',2,'add_group'),(10,'Can change group',2,'change_group'),(11,'Can delete group',2,'delete_group'),(12,'Can view group',2,'view_group'),(13,'Can add user',4,'add_user'),(14,'Can change user',4,'change_user'),(15,'Can delete user',4,'delete_user'),(16,'Can view user',4,'view_user'),(17,'Can add content type',5,'add_contenttype'),(18,'Can change content type',5,'change_contenttype'),(19,'Can delete content type',5,'delete_contenttype'),(20,'Can view content type',5,'view_contenttype'),(21,'Can add session',6,'add_session'),(22,'Can change session',6,'change_session'),(23,'Can delete session',6,'delete_session'),(24,'Can view session',6,'view_session'),(25,'Can add conversation',7,'add_conversation'),(26,'Can change conversation',7,'change_conversation'),(27,'Can delete conversation',7,'delete_conversation'),(28,'Can view conversation',7,'view_conversation'),(29,'Can add message',9,'add_message'),(30,'Can change message',9,'change_message'),(31,'Can delete message',9,'delete_message'),(32,'Can view message',9,'view_message'),(33,'Can add matiere',8,'add_matiere'),(34,'Can change matiere',8,'change_matiere'),(35,'Can delete matiere',8,'delete_matiere'),(36,'Can view matiere',8,'view_matiere');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user`
--

DROP TABLE IF EXISTS `auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user`
--

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
INSERT INTO `auth_user` VALUES (1,'pbkdf2_sha256$1200000$aqApFHKsdhYMf7cVkjBbvr$oP62EEr+KJOF0pxjYz0qWKXKGxx2kALHyHR6d73GsNA=',NULL,0,'lea.martin','Léa','Martin','lea.martin@example.test',0,1,'2026-12-19 15:07:04.829724'),(2,'pbkdf2_sha256$1200000$2uKqxqr89tkNqUHNBtlP7b$6sNaFosve0gptrMcm2Ifjpidze/qdfUEgQkZZQXvhDA=',NULL,0,'hugo.bernard','Hugo','Bernard','hugo.bernard@example.test',0,1,'2026-12-19 15:07:05.082986'),(3,'pbkdf2_sha256$1200000$Vg0xbeEty3nTYpXT0ryOAE$azHIALKbFZAfhrOu4X+MrKQsmPExaDn4EqDgvaxirHk=',NULL,0,'sara.benali','Sara','Benali','sara.benali@example.test',0,1,'2026-12-19 15:07:05.331523'),(4,'pbkdf2_sha256$1200000$a8uKFae1ccdcpVNjzvG0iu$fQT7+rF2MA/QZFDge488NMcAVPkJb9QQKzZaEfJ7cnM=',NULL,0,'nouveau.venu','Nina','Nouvelle','nouveau.venu@example.test',0,1,'2026-12-19 15:07:05.571944');
/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_groups`
--

DROP TABLE IF EXISTS `auth_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_groups`
--

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_user_permissions`
--

DROP TABLE IF EXISTS `auth_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_user_permissions`
--

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(2,'auth','group'),(3,'auth','permission'),(4,'auth','user'),(5,'contenttypes','contenttype'),(6,'sessions','session'),(7,'studia_app','conversation'),(8,'studia_app','matiere'),(9,'studia_app','message');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2026-12-19 15:07:02.511342'),(2,'auth','0001_initial','2026-12-19 15:07:02.781259'),(3,'admin','0001_initial','2026-12-19 15:07:02.857138'),(4,'admin','0002_logentry_remove_auto_add','2026-12-19 15:07:02.862239'),(5,'admin','0003_logentry_add_action_flag_choices','2026-12-19 15:07:02.866406'),(6,'contenttypes','0002_remove_content_type_name','2026-12-19 15:07:02.916028'),(7,'auth','0002_alter_permission_name_max_length','2026-12-19 15:07:02.951281'),(8,'auth','0003_alter_user_email_max_length','2026-12-19 15:07:02.964453'),(9,'auth','0004_alter_user_username_opts','2026-12-19 15:07:02.969095'),(10,'auth','0005_alter_user_last_login_null','2026-12-19 15:07:02.993316'),(11,'auth','0006_require_contenttypes_0002','2026-12-19 15:07:02.994787'),(12,'auth','0007_alter_validators_add_error_messages','2026-12-19 15:07:02.999440'),(13,'auth','0008_alter_user_username_max_length','2026-12-19 15:07:03.032587'),(14,'auth','0009_alter_user_last_name_max_length','2026-12-19 15:07:03.068202'),(15,'auth','0010_alter_group_name_max_length','2026-12-19 15:07:03.078784'),(16,'auth','0011_update_proxy_permissions','2026-12-19 15:07:03.087505'),(17,'auth','0012_alter_user_first_name_max_length','2026-12-19 15:07:03.121908'),(18,'sessions','0001_initial','2026-12-19 15:07:03.149645'),(19,'studia_app','0001_initial','2026-12-19 15:07:03.280896'),(20,'studia_app','0002_alter_conversation_matiere_and_more','2026-12-19 15:07:03.487575'),(21,'studia_app','0003_add_matiere_table','2026-12-19 15:07:03.566642'),(22,'studia_app','0004_matiere_utilisateur','2026-12-19 15:07:03.605479'),(23,'studia_app','0005_conversation_pratique_langue','2026-12-19 15:07:03.643253'),(24,'studia_app','0006_remove_conversation_pratique_langue','2026-12-19 15:07:03.669800'),(25,'studia_app','0007_conversation_unique_par_utilisateur_matiere','2026-12-19 15:07:03.685354');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `studia_app_conversation`
--

DROP TABLE IF EXISTS `studia_app_conversation`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `studia_app_conversation` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `utilisateur_id` int NOT NULL,
  `matiere_id` varchar(50) NOT NULL,
  `cours_nom` varchar(255) DEFAULT NULL,
  `cours_texte` longtext,
  PRIMARY KEY (`id`),
  UNIQUE KEY `conversation_unique_par_utilisateur_matiere` (`utilisateur_id`,`matiere_id`),
  KEY `studia_app_conversation_matiere_id_c9a08fde` (`matiere_id`),
  CONSTRAINT `studia_app_conversat_matiere_id_c9a08fde_fk_studia_ap` FOREIGN KEY (`matiere_id`) REFERENCES `studia_app_matiere` (`slug`),
  CONSTRAINT `studia_app_conversation_utilisateur_id_a1dd0035_fk_auth_user_id` FOREIGN KEY (`utilisateur_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `studia_app_conversation`
--

LOCK TABLES `studia_app_conversation` WRITE;
/*!40000 ALTER TABLE `studia_app_conversation` DISABLE KEYS */;
INSERT INTO `studia_app_conversation` VALUES (1,'2026-12-19 15:07:05.820506','2026-12-19 15:07:05.820904',1,'maths','cours_derivees.txt','Cours : dérivées\nLe nombre dérivé de f en a est la limite de (f(a+h) - f(a)) / h quand h tend vers 0.\nDérivées usuelles : (x^n)\' = n x^(n-1) ; (e^x)\' = e^x ; (ln x)\' = 1/x.\nTangente en a : y = f\'(a)(x - a) + f(a).'),(2,'2026-12-19 15:07:05.824878','2026-12-19 15:07:05.825287',1,'espagnol-lea',NULL,NULL),(3,'2026-12-19 15:07:05.827796','2026-12-19 15:07:05.828161',2,'maths',NULL,NULL),(4,'2026-12-19 15:07:05.830447','2026-12-19 15:07:05.830701',2,'informatique','intro_python.txt','Introduction à Python\nUne variable se crée par affectation : age = 17.\nUne boucle for parcourt une séquence : for i in range(3): print(i).\nUne fonction se définit avec def.'),(5,'2026-12-19 15:07:05.832740','2026-12-19 15:07:05.832974',3,'philosophie',NULL,NULL);
/*!40000 ALTER TABLE `studia_app_conversation` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `studia_app_matiere`
--

DROP TABLE IF EXISTS `studia_app_matiere`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `studia_app_matiere` (
  `slug` varchar(50) NOT NULL,
  `nom` varchar(100) NOT NULL,
  `couleur` varchar(20) NOT NULL,
  `initiales` varchar(10) NOT NULL,
  `description` varchar(255) NOT NULL,
  `utilisateur_id` int DEFAULT NULL,
  PRIMARY KEY (`slug`),
  KEY `studia_app_matiere_utilisateur_id_611d486f_fk_auth_user_id` (`utilisateur_id`),
  CONSTRAINT `studia_app_matiere_utilisateur_id_611d486f_fk_auth_user_id` FOREIGN KEY (`utilisateur_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `studia_app_matiere`
--

LOCK TABLES `studia_app_matiere` WRITE;
/*!40000 ALTER TABLE `studia_app_matiere` DISABLE KEYS */;
INSERT INTO `studia_app_matiere` VALUES ('anglais','Anglais','#ff3b30','An','Langue anglaise',NULL),('espagnol-lea','Espagnol','#34c759','Es','Matière personnalisée',1),('francais','Français','#5856d6','Fr','Grammaire, littérature, rédaction',NULL),('guitare-hugo','Guitare','#ff9500','Gu','Matière personnalisée',2),('histoire-geo','Histoire-Géo','#ff9500','HG','Histoire et géographie',NULL),('informatique','Informatique','#1d1d1f','Info','Programmation et algorithmique',NULL),('maths','Maths','#0071e3','M','Algèbre, géométrie, analyse',NULL),('philosophie','Philosophie','#af52de','Ph','Philosophie et argumentation',NULL),('physique-chimie','Physique-Chimie','#34c759','PC','Physique et chimie',NULL),('svt','SVT','#5ac8fa','SVT','Sciences de la vie et de la Terre',NULL);
/*!40000 ALTER TABLE `studia_app_matiere` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `studia_app_message`
--

DROP TABLE IF EXISTS `studia_app_message`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `studia_app_message` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `role` varchar(10) NOT NULL,
  `contenu` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `conversation_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `studia_app_message_conversation_id_44de5e90_fk_studia_ap` (`conversation_id`),
  CONSTRAINT `studia_app_message_conversation_id_44de5e90_fk_studia_ap` FOREIGN KEY (`conversation_id`) REFERENCES `studia_app_conversation` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `studia_app_message`
--

LOCK TABLES `studia_app_message` WRITE;
/*!40000 ALTER TABLE `studia_app_message` DISABLE KEYS */;
INSERT INTO `studia_app_message` VALUES (1,'user','Je ne comprends pas ce qu\'est un nombre dérivé.','2026-12-19 15:07:05.822522',1),(2,'assistant','Bonne question ! Imagine une voiture : que mesure son compteur de vitesse à un instant précis ?','2026-12-19 15:07:05.822802',1),(3,'user','La vitesse à cet instant.','2026-12-19 15:07:05.823047',1),(4,'assistant','Exactement. Le nombre dérivé joue le même rôle pour une fonction. Qu\'obtient-on quand h devient très petit ?','2026-12-19 15:07:05.823276',1),(5,'user','Un taux de variation très proche de la pente ?','2026-12-19 15:07:05.823508',1),(6,'assistant','Oui, la pente de la tangente. Peux-tu l\'écrire avec la formule du cours ?','2026-12-19 15:07:05.823735',1),(7,'user','¿Cómo se dice « j\'ai faim » ?','2026-12-19 15:07:05.826091',2),(8,'assistant','Essaie avec le verbe « tener » : « Yo ... hambre ». Que mettrais-tu à la place des points ?','2026-12-19 15:07:05.826346',2),(9,'user','Comment factoriser x² - 9 ?','2026-12-19 15:07:05.828819',3),(10,'assistant','Reconnais-tu une identité remarquable ? Pense à a² - b².','2026-12-19 15:07:05.829010',3),(11,'user','(x - 3)(x + 3) ?','2026-12-19 15:07:05.829199',3),(12,'assistant','Bravo, c\'est correct. Peux-tu vérifier en développant ?','2026-12-19 15:07:05.829416',3),(13,'user','Pourquoi ma boucle affiche 0, 1, 2 et pas 3 ?','2026-12-19 15:07:05.831288',4),(14,'assistant','`range(3)` s\'arrête **avant** 3. Que donnerait `range(1, 4)` ?','2026-12-19 15:07:05.831477',4),(15,'user','<script>alert(\'xss\')</script> est-ce que ça marche dans print ?','2026-12-19 15:07:05.831662',4),(16,'assistant','Dans `print`, c\'est juste du texte. Voyons ce que ton programme affiche.','2026-12-19 15:07:05.831832',4),(17,'user','Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours. Je ne comprends pas comment relier cette notion à l\'exemple du cours.','2026-12-19 15:07:05.833529',5),(18,'assistant','Reformulons ensemble : quelle est la thèse que tu cherches à défendre ? 🤔','2026-12-19 15:07:05.833781',5);
/*!40000 ALTER TABLE `studia_app_message` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-19 15:07:06
