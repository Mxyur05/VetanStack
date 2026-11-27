/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.20-12.3.3-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: employee_payroll
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;

--
-- Table structure for table `attendance`
--

DROP TABLE IF EXISTS `attendance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `attendance` (
  `id` int NOT NULL AUTO_INCREMENT,
  `emp_id` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `date` date NOT NULL,
  `time` time NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `hours` decimal(5,2) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `emp_id` (`emp_id`),
  CONSTRAINT `1` FOREIGN KEY (`emp_id`) REFERENCES `employees` (`emp_id`)
) ENGINE=InnoDB AUTO_INCREMENT=81 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `attendance`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `attendance` WRITE;
/*!40000 ALTER TABLE `attendance` DISABLE KEYS */;
INSERT INTO `attendance` VALUES
(1,'ES101','BBB','2026-08-31','11:35:24','Present',8.00),
(2,'ES103','SBBB','2026-08-31','12:01:38','Present',12.00),
(3,'E001','AAA','2026-08-31','12:01:49','Present',10.00),
(4,'ES102','SAAA','2026-08-31','12:02:02','Present',12.00),
(5,'E002','ABBB','2026-08-31','12:02:08','Absent',0.00),
(6,'E003','CCC','2026-08-31','12:02:16','Present',11.00),
(7,'E001','AAA','2026-09-02','10:29:49','Present',9.00),
(8,'E002','ABBB','2026-09-02','10:31:22','Present',8.00),
(9,'ES101','BBB','2026-09-02','10:31:56','Present',10.00),
(10,'ES102','SAAA','2026-09-02','10:32:07','Absent',0.00),
(11,'ES103','SBBB','2026-09-02','10:32:15','Absent',0.00),
(12,'E003','CCC','2026-09-02','13:01:06','Present',10.00),
(13,'E001','AAA','2026-09-03','12:10:49','Present',9.00),
(14,'ES101','BBB','2026-09-03','12:11:04','Present',8.00),
(15,'ES102','SAAA','2026-09-03','12:11:27','Present',10.00),
(16,'E002','ABBB','2026-09-03','12:11:41','Absent',0.00),
(17,'ES103','SBBB','2026-09-03','12:11:50','Present',10.00),
(18,'E003','CCC','2026-09-03','12:12:06','Present',9.00),
(19,'E001','AAA','2026-09-04','14:15:39','Present',8.00),
(20,'ES101','BBB','2026-09-04','14:15:48','Present',8.00),
(21,'E002','ABBB','2026-09-04','14:16:01','Present',9.00),
(22,'ES102','SAAA','2026-09-04','14:16:16','Present',8.00),
(23,'ES103','SBBB','2026-09-04','14:16:44','Present',10.00),
(24,'E003','CCC','2026-09-04','14:16:56','Present',8.00),
(25,'E001','AAA','2026-09-05','11:22:17','Present',8.00),
(26,'E002','ABBB','2026-09-05','11:22:30','Present',10.00),
(27,'E003','CCC','2026-09-05','11:22:39','Present',9.00),
(28,'ES101','BBB','2026-09-05','11:23:07','Present',8.00),
(29,'ES103','SBBB','2026-09-05','11:23:17','Present',10.00),
(30,'ES102','SAAA','2026-09-05','11:23:26','Present',12.00),
(31,'E001','AAA','2026-09-07','10:14:14','Present',8.00),
(32,'E002','ABBB','2026-09-07','10:14:38','Present',8.00),
(33,'E003','CCC','2026-09-07','10:14:53','Present',8.00),
(34,'ES101','BBB','2026-09-07','10:15:10','Present',6.00),
(35,'ES103','SBBB','2026-09-07','10:15:38','Present',8.00),
(36,'ES102','SAAA','2026-09-07','10:18:25','Present',10.00),
(37,'P001','Temp','2026-09-07','13:50:55','Present',8.00),
(38,'E001','AAA','2026-09-08','10:49:30','Present',9.00),
(39,'E002','ABBB','2026-09-08','10:49:43','Present',9.00),
(40,'E003','CCC','2026-09-08','10:49:56','Present',8.00),
(41,'ES101','BBB','2026-09-08','10:50:24','Present',6.00),
(42,'ES103','CCC','2026-09-08','10:50:40','Present',5.00),
(43,'ES102','PAAA','2026-09-08','10:50:52','Present',8.00),
(44,'P001','Temp','2026-09-08','10:51:10','Present',10.00),
(45,'E001','AAA','2026-09-10','10:23:45','Present',8.00),
(46,'E002','ABBB','2026-09-10','10:24:05','Present',9.00),
(47,'E003','CCC','2026-09-10','10:24:16','Present',8.00),
(48,'ES101','BBB','2026-09-10','10:24:27','Present',8.00),
(49,'ES102','PAAA','2026-09-10','10:24:38','Present',10.00),
(50,'ES103','CCC','2026-09-10','10:24:50','Present',8.00),
(51,'P001','Temp','2026-09-10','10:25:08','Present',10.00),
(52,'E001','AAA','2026-09-11','11:01:18','Present',8.00),
(53,'E002','ABBB','2026-09-11','11:02:03','Present',8.00),
(54,'E003','CCC','2026-09-11','11:02:34','Present',8.00),
(55,'ES101','BBB','2026-09-11','11:02:42','Present',8.00),
(56,'ES102','PAAA','2026-09-11','11:02:51','Present',9.00),
(57,'ES103','CCC','2026-09-11','11:03:01','Present',8.00),
(58,'P001','Temp','2026-09-11','11:03:11','Present',9.00),
(59,'E001','AAA','2026-09-12','11:45:24','Present',8.00),
(60,'E002','ABBB','2026-09-12','11:46:52','Present',8.00),
(61,'E003','CCC','2026-09-12','11:46:59','Present',8.00),
(62,'ES101','BBB','2026-09-12','11:47:07','Present',8.00),
(63,'ES102','PAAA','2026-09-12','11:47:16','Present',9.00),
(64,'ES103','CCC','2026-09-12','11:47:24','Present',8.00),
(65,'P001','Temp','2026-09-12','11:47:48','Present',10.00),
(66,'a01','aa','2026-09-12','18:52:15','Present',9.00),
(67,'E001','AAA','2026-09-16','10:35:23','Present',9.00),
(68,'E002','ABBB','2026-09-16','10:35:35','Present',8.00),
(69,'E003','CCC','2026-09-16','10:36:16','Present',10.00),
(70,'ES103','CCC','2026-09-16','10:36:33','Present',9.00),
(71,'ES102','PAAA','2026-09-16','10:36:43','Present',10.00),
(72,'ES101','BBB','2026-09-16','10:36:51','Present',9.00),
(73,'P001','Temp','2026-09-16','10:37:02','Present',10.00),
(74,'E001','AAA','2026-09-17','10:58:34','Present',8.00),
(75,'E002','ABBB','2026-09-17','10:58:45','Present',8.00),
(76,'E003','CCC','2026-09-17','10:58:53','Present',8.00),
(77,'ES101','BBB','2026-09-17','10:59:00','Present',8.00),
(78,'ES103','CCC','2026-09-17','10:59:13','Present',8.00),
(79,'ES102','PAAA','2026-09-17','10:59:22','Present',8.00),
(80,'ES0001','ACCA','2026-09-17','11:00:53','Present',7.00);
/*!40000 ALTER TABLE `attendance` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `employees`
--

DROP TABLE IF EXISTS `employees`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `employees` (
  `emp_id` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `pay` decimal(10,2) NOT NULL,
  `type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Active',
  PRIMARY KEY (`emp_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `employees`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `employees` WRITE;
/*!40000 ALTER TABLE `employees` DISABLE KEYS */;
INSERT INTO `employees` VALUES
('a01','aa',10.00,'Full-Time','Inactive'),
('E001','AAA',20000.00,'Full-Time','Active'),
('E002','ABBB',21000.00,'Full-Time','Active'),
('E003','CCC',40000.00,'Full-Time','Active'),
('ES0001','ACCA',250.00,'Part-Time','Active'),
('ES101','BBB',35000.00,'Full-Time','Active'),
('ES102','PAAA',150.00,'Part-Time','Active'),
('ES103','CCC',15000.00,'Full-Time','Active'),
('P001','Temp',150.00,'Part-Time','Inactive');
/*!40000 ALTER TABLE `employees` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `payroll`
--

DROP TABLE IF EXISTS `payroll`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `payroll` (
  `id` int NOT NULL AUTO_INCREMENT,
  `emp_id` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `basic_pay` decimal(10,2) NOT NULL,
  `overtime_hours` decimal(5,2) DEFAULT '0.00',
  `overtime_pay` decimal(10,2) DEFAULT '0.00',
  `total_pay` decimal(10,2) NOT NULL,
  `payroll_month` date NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_employee_month` (`emp_id`,`payroll_month`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payroll`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `payroll` WRITE;
/*!40000 ALTER TABLE `payroll` DISABLE KEYS */;
INSERT INTO `payroll` VALUES
(1,'ES102',300.00,4.00,400.00,700.00,'2026-08-01'),
(2,'ES103',30.00,4.00,400.00,430.00,'2026-08-01'),
(3,'E001',20000.00,2.00,200.00,20200.00,'2026-08-01'),
(4,'E002',21000.00,0.00,0.00,21000.00,'2026-08-01'),
(5,'E003',40000.00,3.00,300.00,40300.00,'2026-08-01'),
(6,'ES101',35000.00,2.00,200.00,35200.00,'2026-08-01'),
(7,'E001',20000.00,4.00,400.00,20400.00,'2026-09-01'),
(8,'E002',21000.00,5.00,500.00,21500.00,'2026-09-01'),
(9,'E003',40000.00,6.00,600.00,40600.00,'2026-09-01'),
(10,'ES101',35000.00,3.00,300.00,35300.00,'2026-09-01'),
(11,'ES102',14100.00,14.00,1400.00,15500.00,'2026-09-01'),
(12,'ES103',15000.00,7.00,700.00,15700.00,'2026-09-01'),
(13,'P001',8550.00,9.00,900.00,9450.00,'2026-09-01'),
(14,'ES0001',1750.00,0.00,0.00,1750.00,'2026-09-01');
/*!40000 ALTER TABLE `payroll` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Dumping events for database 'employee_payroll'
--

--
-- Dumping routines for database 'employee_payroll'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

-- Dump completed on 2026-09-17 12:41:32
