-- MySQL dump 10.13  Distrib 9.6.0, for macos26.2 (arm64)
--
-- Host: localhost    Database: cricket_tournament
-- ------------------------------------------------------
-- Server version	9.6.0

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
SET @MYSQLDUMP_TEMP_LOG_BIN = @@SESSION.SQL_LOG_BIN;
SET @@SESSION.SQL_LOG_BIN= 0;

--
-- GTID state at the beginning of the backup 
--

SET @@GLOBAL.GTID_PURGED=/*!80000 '+'*/ '00711e6c-241f-11f1-b278-58380d9be3a1:1-143';

--
-- Table structure for table `BattingScorecard`
--

DROP TABLE IF EXISTS `BattingScorecard`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `BattingScorecard` (
  `scorecard_id` int NOT NULL AUTO_INCREMENT,
  `match_id` int NOT NULL,
  `player_id` int NOT NULL,
  `team_id` int NOT NULL,
  `runs_scored` int DEFAULT '0',
  `balls_faced` int DEFAULT '0',
  `fours` int DEFAULT '0',
  `sixes` int DEFAULT '0',
  `dismissal_type` enum('Bowled','Caught','LBW','Run Out','Stumped','Not Out','Retired') DEFAULT 'Not Out',
  `strike_rate` decimal(6,2) GENERATED ALWAYS AS ((case when (`balls_faced` > 0) then ((`runs_scored` / `balls_faced`) * 100) else 0 end)) STORED,
  PRIMARY KEY (`scorecard_id`),
  KEY `team_id` (`team_id`),
  KEY `idx_batting_match` (`match_id`),
  KEY `idx_batting_player` (`player_id`),
  CONSTRAINT `battingscorecard_ibfk_1` FOREIGN KEY (`match_id`) REFERENCES `Matches` (`match_id`) ON DELETE CASCADE,
  CONSTRAINT `battingscorecard_ibfk_2` FOREIGN KEY (`player_id`) REFERENCES `Players` (`player_id`),
  CONSTRAINT `battingscorecard_ibfk_3` FOREIGN KEY (`team_id`) REFERENCES `Teams` (`team_id`)
) ENGINE=InnoDB AUTO_INCREMENT=161 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `BowlingScorecard`
--

DROP TABLE IF EXISTS `BowlingScorecard`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `BowlingScorecard` (
  `scorecard_id` int NOT NULL AUTO_INCREMENT,
  `match_id` int NOT NULL,
  `player_id` int NOT NULL,
  `team_id` int NOT NULL,
  `overs_bowled` decimal(4,1) DEFAULT '0.0',
  `runs_given` int DEFAULT '0',
  `wickets` int DEFAULT '0',
  `maidens` int DEFAULT '0',
  `economy` decimal(5,2) GENERATED ALWAYS AS ((case when (`overs_bowled` > 0) then (`runs_given` / `overs_bowled`) else 0 end)) STORED,
  PRIMARY KEY (`scorecard_id`),
  KEY `match_id` (`match_id`),
  KEY `player_id` (`player_id`),
  KEY `team_id` (`team_id`),
  KEY `idx_bowling_wickets` (`wickets`),
  CONSTRAINT `bowlingscorecard_ibfk_1` FOREIGN KEY (`match_id`) REFERENCES `Matches` (`match_id`) ON DELETE CASCADE,
  CONSTRAINT `bowlingscorecard_ibfk_2` FOREIGN KEY (`player_id`) REFERENCES `Players` (`player_id`),
  CONSTRAINT `bowlingscorecard_ibfk_3` FOREIGN KEY (`team_id`) REFERENCES `Teams` (`team_id`)
) ENGINE=InnoDB AUTO_INCREMENT=190 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `Matches`
--

DROP TABLE IF EXISTS `Matches`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Matches` (
  `match_id` int NOT NULL AUTO_INCREMENT,
  `team1_id` int DEFAULT NULL,
  `team2_id` int DEFAULT NULL,
  `venue_id` int NOT NULL,
  `match_date` date NOT NULL,
  `match_type` enum('League','Quarter-Final','Semi-Final','Final') DEFAULT 'League',
  `toss_winner_id` int DEFAULT NULL,
  `toss_decision` enum('Bat','Bowl') DEFAULT NULL,
  `winner_id` int DEFAULT NULL,
  `result_margin` varchar(50) DEFAULT NULL,
  `status` enum('Scheduled','Ongoing','Completed','No Result') DEFAULT 'Scheduled',
  PRIMARY KEY (`match_id`),
  KEY `team1_id` (`team1_id`),
  KEY `team2_id` (`team2_id`),
  KEY `venue_id` (`venue_id`),
  KEY `toss_winner_id` (`toss_winner_id`),
  KEY `winner_id` (`winner_id`),
  KEY `idx_match_date` (`match_date`),
  CONSTRAINT `matches_ibfk_1` FOREIGN KEY (`team1_id`) REFERENCES `Teams` (`team_id`),
  CONSTRAINT `matches_ibfk_2` FOREIGN KEY (`team2_id`) REFERENCES `Teams` (`team_id`),
  CONSTRAINT `matches_ibfk_3` FOREIGN KEY (`venue_id`) REFERENCES `Venues` (`venue_id`),
  CONSTRAINT `matches_ibfk_4` FOREIGN KEY (`toss_winner_id`) REFERENCES `Teams` (`team_id`),
  CONSTRAINT `matches_ibfk_5` FOREIGN KEY (`winner_id`) REFERENCES `Teams` (`team_id`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `MatchUmpires`
--

DROP TABLE IF EXISTS `MatchUmpires`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `MatchUmpires` (
  `match_id` int NOT NULL,
  `umpire_id` int NOT NULL,
  `role` enum('On-Field','Third Umpire','Match Referee') DEFAULT NULL,
  PRIMARY KEY (`match_id`,`umpire_id`),
  KEY `umpire_id` (`umpire_id`),
  CONSTRAINT `matchumpires_ibfk_1` FOREIGN KEY (`match_id`) REFERENCES `Matches` (`match_id`),
  CONSTRAINT `matchumpires_ibfk_2` FOREIGN KEY (`umpire_id`) REFERENCES `Umpires` (`umpire_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `Players`
--

DROP TABLE IF EXISTS `Players`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Players` (
  `player_id` int NOT NULL AUTO_INCREMENT,
  `team_id` int NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `role` enum('Batsman','Bowler','All-Rounder','Wicket-Keeper') NOT NULL,
  `jersey_no` int DEFAULT NULL,
  `is_captain` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`player_id`),
  KEY `idx_player_team` (`team_id`),
  CONSTRAINT `players_ibfk_1` FOREIGN KEY (`team_id`) REFERENCES `Teams` (`team_id`) ON DELETE CASCADE,
  CONSTRAINT `chk_jersey` CHECK ((`jersey_no` between 1 and 99))
) ENGINE=InnoDB AUTO_INCREMENT=132 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `PointsTable`
--

DROP TABLE IF EXISTS `PointsTable`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `PointsTable` (
  `team_id` int NOT NULL,
  `played` int DEFAULT '0',
  `won` int DEFAULT '0',
  `lost` int DEFAULT '0',
  `no_result` int DEFAULT '0',
  `points` int DEFAULT '0',
  `nrr` decimal(6,3) DEFAULT '0.000',
  PRIMARY KEY (`team_id`),
  CONSTRAINT `pointstable_ibfk_1` FOREIGN KEY (`team_id`) REFERENCES `Teams` (`team_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `Teams`
--

DROP TABLE IF EXISTS `Teams`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Teams` (
  `team_id` int NOT NULL AUTO_INCREMENT,
  `team_name` varchar(100) NOT NULL,
  `city` varchar(100) DEFAULT NULL,
  `coach` varchar(100) DEFAULT NULL,
  `founded_yr` year DEFAULT NULL,
  PRIMARY KEY (`team_id`),
  UNIQUE KEY `team_name` (`team_name`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `Umpires`
--

DROP TABLE IF EXISTS `Umpires`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Umpires` (
  `umpire_id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) NOT NULL,
  `country` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`umpire_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `Users`
--

DROP TABLE IF EXISTS `Users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Users` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password` varchar(100) NOT NULL,
  `role` enum('admin','user') DEFAULT 'user',
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `Venues`
--

DROP TABLE IF EXISTS `Venues`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Venues` (
  `venue_id` int NOT NULL AUTO_INCREMENT,
  `venue_name` varchar(150) NOT NULL,
  `city` varchar(100) DEFAULT NULL,
  `capacity` int DEFAULT NULL,
  PRIMARY KEY (`venue_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Temporary view structure for view `vw_standings`
--

DROP TABLE IF EXISTS `vw_standings`;
/*!50001 DROP VIEW IF EXISTS `vw_standings`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_standings` AS SELECT 
 1 AS `team_name`,
 1 AS `played`,
 1 AS `won`,
 1 AS `lost`,
 1 AS `no_result`,
 1 AS `points`,
 1 AS `nrr`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_topbatsmen`
--

DROP TABLE IF EXISTS `vw_topbatsmen`;
/*!50001 DROP VIEW IF EXISTS `vw_topbatsmen`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_topbatsmen` AS SELECT 
 1 AS `full_name`,
 1 AS `team_name`,
 1 AS `total_runs`,
 1 AS `highest_score`,
 1 AS `innings`,
 1 AS `avg_runs`,
 1 AS `total_sixes`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_topbowlers`
--

DROP TABLE IF EXISTS `vw_topbowlers`;
/*!50001 DROP VIEW IF EXISTS `vw_topbowlers`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_topbowlers` AS SELECT 
 1 AS `full_name`,
 1 AS `team_name`,
 1 AS `total_wickets`,
 1 AS `total_overs`,
 1 AS `total_runs_given`,
 1 AS `avg_economy`*/;
SET character_set_client = @saved_cs_client;

--
-- Dumping routines for database 'cricket_tournament'
--
/*!50003 DROP FUNCTION IF EXISTS `GetPlayerTotalRuns` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` FUNCTION `GetPlayerTotalRuns`(p_id INT) RETURNS int
    DETERMINISTIC
BEGIN
    DECLARE total INT;
    SELECT SUM(runs_scored) INTO total
    FROM BattingScorecard
    WHERE player_id = p_id;
    RETURN IFNULL(total,0);
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP FUNCTION IF EXISTS `GetPlayerTotalWickets` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` FUNCTION `GetPlayerTotalWickets`(p_id INT) RETURNS int
    DETERMINISTIC
BEGIN
    DECLARE total INT;
    SELECT SUM(wickets) INTO total
    FROM BowlingScorecard
    WHERE player_id = p_id;
    RETURN IFNULL(total,0);
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `GetMatchScorecard` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `GetMatchScorecard`(IN p_match_id INT)
BEGIN
    SELECT p.full_name, t.team_name, bs.runs_scored,
           bs.balls_faced, bs.strike_rate, bs.fours, bs.sixes, bs.dismissal_type
    FROM BattingScorecard bs
    JOIN Players p ON bs.player_id = p.player_id
    JOIN Teams   t ON p.team_id    = t.team_id
    WHERE bs.match_id = p_match_id
    ORDER BY bs.runs_scored DESC;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Final view structure for view `vw_standings`
--

/*!50001 DROP VIEW IF EXISTS `vw_standings`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_standings` AS select `t`.`team_name` AS `team_name`,`pt`.`played` AS `played`,`pt`.`won` AS `won`,`pt`.`lost` AS `lost`,`pt`.`no_result` AS `no_result`,`pt`.`points` AS `points`,`pt`.`nrr` AS `nrr` from (`pointstable` `pt` join `teams` `t` on((`pt`.`team_id` = `t`.`team_id`))) order by `pt`.`points` desc,`pt`.`nrr` desc */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_topbatsmen`
--

/*!50001 DROP VIEW IF EXISTS `vw_topbatsmen`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_topbatsmen` AS select `p`.`full_name` AS `full_name`,`t`.`team_name` AS `team_name`,sum(`bs`.`runs_scored`) AS `total_runs`,max(`bs`.`runs_scored`) AS `highest_score`,count(`bs`.`scorecard_id`) AS `innings`,round(avg(`bs`.`runs_scored`),2) AS `avg_runs`,sum(`bs`.`sixes`) AS `total_sixes` from ((`battingscorecard` `bs` join `players` `p` on((`bs`.`player_id` = `p`.`player_id`))) join `teams` `t` on((`p`.`team_id` = `t`.`team_id`))) group by `p`.`player_id` order by `total_runs` desc */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_topbowlers`
--

/*!50001 DROP VIEW IF EXISTS `vw_topbowlers`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_topbowlers` AS select `p`.`full_name` AS `full_name`,`t`.`team_name` AS `team_name`,sum(`bw`.`wickets`) AS `total_wickets`,sum(`bw`.`overs_bowled`) AS `total_overs`,sum(`bw`.`runs_given`) AS `total_runs_given`,round(avg(`bw`.`economy`),2) AS `avg_economy` from ((`bowlingscorecard` `bw` join `players` `p` on((`bw`.`player_id` = `p`.`player_id`))) join `teams` `t` on((`p`.`team_id` = `t`.`team_id`))) group by `p`.`player_id` order by `total_wickets` desc */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
SET @@SESSION.SQL_LOG_BIN = @MYSQLDUMP_TEMP_LOG_BIN;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-06-14 14:05:02
