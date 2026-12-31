-- =====================================================================
-- 科研项目管理系统（项目1：前后端分离的 Web 应用系统）数据库建表脚本
-- 参考 vueworkdb_teach.sql 的用户/角色/菜单/日志表命名，并按任务书要求
-- 重新设计业务表（科研项目、论文）与规范化 RBAC 中间表，满足第三范式。
-- 数据库：MySQL 8.0+，字符集 utf8mb4，存储引擎 InnoDB
-- =====================================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE DATABASE IF NOT EXISTS `vueworkdb_teach`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;
USE `vueworkdb_teach`;

DROP TABLE IF EXISTS `log_opers`;
DROP TABLE IF EXISTS `research_paper`;
DROP TABLE IF EXISTS `research_project`;
DROP TABLE IF EXISTS `sys_role_menus`;
DROP TABLE IF EXISTS `sys_menus`;
DROP TABLE IF EXISTS `sys_user_roles`;
DROP TABLE IF EXISTS `sys_users`;
DROP TABLE IF EXISTS `sys_roles`;
DROP TABLE IF EXISTS `sys_depts`;

-- ---------------------------------------------------------------------
-- 1. 部门表
-- ---------------------------------------------------------------------
CREATE TABLE `sys_depts` (
  `dept_id` bigint NOT NULL AUTO_INCREMENT COMMENT '部门ID',
  `dept_name` varchar(128) NOT NULL COMMENT '部门名称',
  `leader` varchar(64) DEFAULT NULL COMMENT '部门负责人',
  `sort` int NOT NULL DEFAULT 0 COMMENT '排序',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '状态：0正常 1停用',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`dept_id`),
  UNIQUE KEY `uk_dept_name` (`dept_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统部门表';

-- ---------------------------------------------------------------------
-- 2. 角色表
-- ---------------------------------------------------------------------
CREATE TABLE `sys_roles` (
  `role_id` bigint NOT NULL AUTO_INCREMENT COMMENT '角色ID',
  `role_name` varchar(128) NOT NULL COMMENT '角色名称',
  `role_key` varchar(64) NOT NULL COMMENT '角色标识：admin/researcher',
  `remark` varchar(255) DEFAULT NULL COMMENT '备注',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '状态：0正常 1停用',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`role_id`),
  UNIQUE KEY `uk_role_key` (`role_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统角色表';

-- ---------------------------------------------------------------------
-- 3. 用户表
-- ---------------------------------------------------------------------
CREATE TABLE `sys_users` (
  `user_id` bigint NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `username` varchar(64) NOT NULL COMMENT '登录账号',
  `password` varchar(255) NOT NULL COMMENT '密码哈希（PBKDF2-SHA256）',
  `nick_name` varchar(128) DEFAULT NULL COMMENT '姓名/昵称',
  `dept_id` bigint DEFAULT NULL COMMENT '所属部门ID',
  `email` varchar(128) DEFAULT NULL COMMENT '邮箱',
  `phone` varchar(20) DEFAULT NULL COMMENT '手机号',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '状态：0正常 1停用',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `uk_username` (`username`),
  KEY `idx_users_dept` (`dept_id`),
  CONSTRAINT `fk_users_dept` FOREIGN KEY (`dept_id`) REFERENCES `sys_depts` (`dept_id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统用户表';

-- ---------------------------------------------------------------------
-- 4. 用户-角色关联表（多对多，消除 sys_users.role_ids 的冗余）
-- ---------------------------------------------------------------------
CREATE TABLE `sys_user_roles` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` bigint NOT NULL COMMENT '用户ID',
  `role_id` bigint NOT NULL COMMENT '角色ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_role` (`user_id`, `role_id`),
  KEY `idx_ur_role` (`role_id`),
  CONSTRAINT `fk_ur_user` FOREIGN KEY (`user_id`) REFERENCES `sys_users` (`user_id`) ON DELETE CASCADE,
  CONSTRAINT `fk_ur_role` FOREIGN KEY (`role_id`) REFERENCES `sys_roles` (`role_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户角色关联表';

-- ---------------------------------------------------------------------
-- 5. 菜单/权限表
-- ---------------------------------------------------------------------
CREATE TABLE `sys_menus` (
  `menu_id` bigint NOT NULL COMMENT '菜单ID',
  `menu_name` varchar(128) NOT NULL COMMENT '菜单名称',
  `parent_id` bigint NOT NULL DEFAULT 0 COMMENT '父菜单ID，0为顶级',
  `sort` int NOT NULL DEFAULT 0 COMMENT '排序',
  `icon` varchar(128) DEFAULT NULL COMMENT '图标',
  `path` varchar(128) DEFAULT NULL COMMENT '路由地址',
  `component` varchar(255) DEFAULT NULL COMMENT '前端组件路径',
  `menu_type` char(1) NOT NULL DEFAULT 'C' COMMENT 'M目录 C菜单 F按钮',
  `permission` varchar(64) DEFAULT NULL COMMENT '权限标识，如 project:add',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '状态：0正常 1停用',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`menu_id`),
  KEY `idx_menu_parent` (`parent_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='系统菜单与权限表';

-- ---------------------------------------------------------------------
-- 6. 角色-菜单关联表
-- ---------------------------------------------------------------------
CREATE TABLE `sys_role_menus` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `role_id` bigint NOT NULL COMMENT '角色ID',
  `menu_id` bigint NOT NULL COMMENT '菜单ID',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_role_menu` (`role_id`, `menu_id`),
  KEY `idx_rm_menu` (`menu_id`),
  CONSTRAINT `fk_rm_role` FOREIGN KEY (`role_id`) REFERENCES `sys_roles` (`role_id`) ON DELETE CASCADE,
  CONSTRAINT `fk_rm_menu` FOREIGN KEY (`menu_id`) REFERENCES `sys_menus` (`menu_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='角色菜单关联表';

-- ---------------------------------------------------------------------
-- 7. 科研项目表（任务书“科研项目管理表”）
-- ---------------------------------------------------------------------
CREATE TABLE `research_project` (
  `project_id` varchar(20) NOT NULL COMMENT '项目编号，如 KY-2026-001',
  `project_name` varchar(100) NOT NULL COMMENT '项目名称',
  `category` varchar(20) NOT NULL COMMENT '项目类别：国家级/省部级/横向/校级',
  `leader` varchar(64) NOT NULL COMMENT '项目负责人（关联 sys_users.username）',
  `start_date` date NOT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `budget` decimal(12,2) NOT NULL DEFAULT 0.00 COMMENT '经费预算（万元）',
  `status` varchar(10) NOT NULL DEFAULT '进行中' COMMENT '状态：进行中/已结题/延期/终止',
  `attachment` varchar(200) DEFAULT NULL COMMENT '附件相对路径',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`project_id`),
  KEY `idx_project_name` (`project_name`),
  KEY `idx_project_category` (`category`),
  KEY `idx_project_status` (`status`),
  KEY `idx_project_leader` (`leader`),
  KEY `idx_project_start` (`start_date`),
  CONSTRAINT `fk_project_leader` FOREIGN KEY (`leader`) REFERENCES `sys_users` (`username`) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT `chk_project_category` CHECK (`category` IN ('国家级','省部级','横向','校级')),
  CONSTRAINT `chk_project_status` CHECK (`status` IN ('进行中','已结题','延期','终止')),
  CONSTRAINT `chk_project_budget` CHECK (`budget` >= 0),
  CONSTRAINT `chk_project_dates` CHECK (`end_date` IS NULL OR `end_date` >= `start_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='科研项目表';

-- ---------------------------------------------------------------------
-- 8. 论文管理表（任务书“论文管理表”）
-- ---------------------------------------------------------------------
CREATE TABLE `research_paper` (
  `paper_id` bigint NOT NULL AUTO_INCREMENT COMMENT '论文ID',
  `title` varchar(200) NOT NULL COMMENT '论文标题',
  `authors` varchar(200) NOT NULL COMMENT '作者列表（逗号分隔）',
  `journal` varchar(100) DEFAULT NULL COMMENT '发表期刊/会议名称',
  `publication_year` int DEFAULT NULL COMMENT '发表年份',
  `doi` varchar(50) DEFAULT NULL COMMENT 'DOI号',
  `project_id` varchar(20) DEFAULT NULL COMMENT '所属项目（关联科研项目表，可为空）',
  `file_url` varchar(200) DEFAULT NULL COMMENT 'PDF全文链接',
  `is_representative` tinyint(1) NOT NULL DEFAULT 0 COMMENT '是否代表性成果：1是 0否',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`paper_id`),
  KEY `idx_paper_title` (`title`),
  KEY `idx_paper_year` (`publication_year`),
  KEY `idx_paper_project` (`project_id`),
  CONSTRAINT `fk_paper_project` FOREIGN KEY (`project_id`) REFERENCES `research_project` (`project_id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='论文管理表';

-- ---------------------------------------------------------------------
-- 9. 操作日志表（沿用 vueworkdb_teach 的 log_opers 字段风格）
-- ---------------------------------------------------------------------
CREATE TABLE `log_opers` (
  `oper_id` bigint NOT NULL AUTO_INCREMENT COMMENT '日志ID',
  `title` varchar(128) DEFAULT NULL COMMENT '操作模块',
  `business_type` int NOT NULL DEFAULT 0 COMMENT '0其他 1新增 2修改 3删除 4登录 5上传 6退出',
  `method` varchar(255) DEFAULT NULL COMMENT '请求方法',
  `oper_name` varchar(64) DEFAULT NULL COMMENT '操作人',
  `oper_url` varchar(255) DEFAULT NULL COMMENT '请求URL',
  `oper_ip` varchar(64) DEFAULT NULL COMMENT '操作IP',
  `oper_param` varchar(1024) DEFAULT NULL COMMENT '请求参数/描述',
  `status` char(1) NOT NULL DEFAULT '0' COMMENT '0正常 1异常',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
  PRIMARY KEY (`oper_id`),
  KEY `idx_log_time` (`create_time`),
  KEY `idx_log_name` (`oper_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='操作日志表';

SET FOREIGN_KEY_CHECKS = 1;
