-- =====================================================================
-- 科研项目管理系统 数据库一键导入脚本（建表 + 基础数据 + 演示数据）
-- 由 scripts/gen_combined_sql.py 于 2026-12-31 12:25:59 生成
-- 适用：MySQL 8.0+，字符集 utf8mb4；可直接在 Navicat / mysql 客户端执行
-- =====================================================================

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

-- --------------------------- 基础与演示数据 ---------------------------

-- =====================================================================
-- 科研项目管理系统 基础数据 + 演示数据（种子脚本）
-- 基础数据：admin 用户、角色、菜单/权限、部门；演示数据：项目、论文、日志
-- 默认密码：admin / admin123，其余用户 / 123456（PBKDF2-SHA256 哈希存储）
-- =====================================================================

SET NAMES utf8mb4;
USE `vueworkdb_teach`;

-- ---------------------------------------------------------------------
-- 部门
-- ---------------------------------------------------------------------
INSERT INTO `sys_depts` (`dept_id`, `dept_name`, `leader`, `sort`) VALUES
(1, '信息工程学院', '陈院长', 1),
(2, '计算机系', '张三', 2),
(3, '电子信息系', '王五', 3),
(4, '自动化系', '赵六', 4);

-- ---------------------------------------------------------------------
-- 角色
-- ---------------------------------------------------------------------
INSERT INTO `sys_roles` (`role_id`, `role_name`, `role_key`, `remark`) VALUES
(1, '超级管理员', 'admin', '拥有系统全部菜单与操作权限'),
(2, '科研人员', 'researcher', '可查看看板、维护科研项目与论文，不能删除数据或查看操作日志');

-- ---------------------------------------------------------------------
-- 用户（admin / admin123；其余用户 / 123456）
-- ---------------------------------------------------------------------
INSERT INTO `sys_users` (`user_id`, `username`, `password`, `nick_name`, `dept_id`, `email`, `phone`, `status`) VALUES
(1, 'admin', 'pbkdf2:sha256:600000$q7PFDPeaudFwH3lU$9a4568d8afe45db75e5a20dfa1dde8e13a8e08958b98a30723b6f9733b3388da', '系统管理员', 1, 'admin@cjlu.edu.cn', '13800000001', '0'),
(2, 'zhangsan', 'pbkdf2:sha256:600000$ztsmWgXCOnNrUUAe$ef2487bc6d4d01080e8c0fd5d8e696f63414a90c8cf81b5d7428d3ef69ec42a2', '张三', 2, 'zhangsan@cjlu.edu.cn', '13800000002', '0'),
(3, 'lisi', 'pbkdf2:sha256:600000$ztsmWgXCOnNrUUAe$ef2487bc6d4d01080e8c0fd5d8e696f63414a90c8cf81b5d7428d3ef69ec42a2', '李四', 2, 'lisi@cjlu.edu.cn', '13800000003', '0'),
(4, 'wangwu', 'pbkdf2:sha256:600000$ztsmWgXCOnNrUUAe$ef2487bc6d4d01080e8c0fd5d8e696f63414a90c8cf81b5d7428d3ef69ec42a2', '王五', 3, 'wangwu@cjlu.edu.cn', '13800000004', '0'),
(5, 'zhaoliu', 'pbkdf2:sha256:600000$ztsmWgXCOnNrUUAe$ef2487bc6d4d01080e8c0fd5d8e696f63414a90c8cf81b5d7428d3ef69ec42a2', '赵六', 4, 'zhaoliu@cjlu.edu.cn', '13800000005', '0'),
(6, 'sunqi', 'pbkdf2:sha256:600000$ztsmWgXCOnNrUUAe$ef2487bc6d4d01080e8c0fd5d8e696f63414a90c8cf81b5d7428d3ef69ec42a2', '孙七', 1, 'sunqi@cjlu.edu.cn', '13800000006', '0');

INSERT INTO `sys_user_roles` (`user_id`, `role_id`) VALUES
(1, 1),
(2, 2), (3, 2), (4, 2), (5, 2), (6, 2);

-- ---------------------------------------------------------------------
-- 菜单与权限（C 菜单 / F 按钮）
-- ---------------------------------------------------------------------
INSERT INTO `sys_menus` (`menu_id`, `menu_name`, `parent_id`, `sort`, `icon`, `path`, `component`, `menu_type`, `permission`) VALUES
(1, '首页看板', 0, 1, 'DataBoard', '/dashboard', 'dashboard/index', 'C', 'dashboard:view'),
(2, '科研项目', 0, 2, 'Folder', '/projects', 'project/index', 'C', 'project:list'),
(21, '新增项目', 2, 1, '', '', '', 'F', 'project:add'),
(22, '编辑项目', 2, 2, '', '', '', 'F', 'project:edit'),
(23, '删除项目', 2, 3, '', '', '', 'F', 'project:delete'),
(24, '上传附件', 2, 4, '', '', '', 'F', 'project:upload'),
(3, '论文管理', 0, 3, 'Document', '/papers', 'paper/index', 'C', 'paper:list'),
(31, '新增论文', 3, 1, '', '', '', 'F', 'paper:add'),
(32, '编辑论文', 3, 2, '', '', '', 'F', 'paper:edit'),
(33, '删除论文', 3, 3, '', '', '', 'F', 'paper:delete'),
(4, '操作日志', 0, 4, 'Tickets', '/logs', 'log/index', 'C', 'log:list');

-- 管理员：全部；科研人员：除删除与日志外的权限
INSERT INTO `sys_role_menus` (`role_id`, `menu_id`) VALUES
(1, 1), (1, 2), (1, 21), (1, 22), (1, 23), (1, 24), (1, 3), (1, 31), (1, 32), (1, 33), (1, 4),
(2, 1), (2, 2), (2, 21), (2, 22), (2, 24), (2, 3), (2, 31), (2, 32);

-- ---------------------------------------------------------------------
-- 科研项目（19 项，覆盖 2022—2026 年、四种类别、四种状态）
-- ---------------------------------------------------------------------
INSERT INTO `research_project` (`project_id`, `project_name`, `category`, `leader`, `start_date`, `end_date`, `budget`, `status`, `create_time`) VALUES
('KY-2022-001', '多模态工业图像智能检测关键技术研究', '国家级', 'zhangsan', '2022-01-01', '2024-12-31', 68.00, '已结题', '2022-01-05 09:00:00'),
('KY-2022-002', '面向精密制造的边缘视觉检测系统', '横向', 'wangwu', '2022-03-01', '2023-12-31', 45.00, '已结题', '2022-03-06 10:00:00'),
('KY-2022-003', '新工科背景下人工智能课程教学改革', '校级', 'zhaoliu', '2022-09-01', '2023-08-31', 8.00, '已结题', '2022-09-03 09:30:00'),
('KY-2023-001', '复杂场景下的小样本目标识别方法研究', '国家级', 'zhangsan', '2023-01-01', '2026-12-31', 85.00, '进行中', '2023-01-04 09:00:00'),
('KY-2023-002', '基于深度学习的矿物图像分类关键技术', '省部级', 'lisi', '2023-06-01', '2025-05-31', 32.00, '已结题', '2023-06-05 09:00:00'),
('KY-2023-003', '智慧校园多源数据融合平台研发', '横向', 'sunqi', '2023-03-15', '2024-09-30', 60.00, '已结题', '2023-03-16 14:00:00'),
('KY-2023-004', '传统图像处理实验教学改革与实践', '校级', 'sunqi', '2023-09-01', '2024-08-31', 3.00, '终止', '2023-09-02 09:00:00'),
('KY-2024-001', '面向遥感影像的地物要素智能解译方法', '国家级', 'zhaoliu', '2024-01-01', '2027-12-31', 92.00, '进行中', '2024-01-03 09:00:00'),
('KY-2024-002', '工业质检视觉大模型轻量化部署研究', '省部级', 'wangwu', '2024-04-01', '2026-03-31', 28.00, '延期', '2024-04-02 09:00:00'),
('KY-2024-003', '面向中小企业的设备故障预测系统', '横向', 'lisi', '2024-06-01', '2025-12-31', 38.00, '已结题', '2024-06-03 09:00:00'),
('KY-2024-004', '人工智能专业产教融合实践教学研究', '校级', 'sunqi', '2024-09-01', '2025-08-31', 6.50, '已结题', '2024-09-02 09:00:00'),
('KY-2025-001', '面向开放环境的鲁棒视觉感知理论与方法', '国家级', 'zhangsan', '2025-01-01', '2028-12-31', 110.00, '进行中', '2025-01-02 09:00:00'),
('KY-2025-002', '多光谱图像融合的目标检测算法研究', '省部级', 'zhaoliu', '2025-03-01', '2027-02-28', 30.00, '进行中', '2025-03-03 09:00:00'),
('KY-2025-003', '智能制造产线视觉检测平台升级', '横向', 'wangwu', '2025-05-01', '2026-10-31', 55.00, '进行中', '2025-05-06 09:00:00'),
('KY-2025-004', '本科生科研创新能力培养模式研究', '校级', 'lisi', '2025-09-01', '2026-08-31', 5.00, '进行中', '2025-09-01 09:00:00'),
('KY-2026-001', '基于YOLO26的矿物图像智能识别系统研发', '省部级', 'zhangsan', '2026-01-01', '2027-12-31', 25.00, '进行中', '2026-01-04 09:00:00'),
('KY-2026-002', '面向矿区场景的无人机巡检图像分析系统', '横向', 'sunqi', '2026-02-01', '2026-12-31', 40.00, '进行中', '2026-02-02 09:00:00'),
('KY-2026-003', '高光谱图像分类中的域自适应方法研究', '国家级', 'lisi', '2026-03-01', '2029-02-28', 78.00, '进行中', '2026-03-02 09:00:00'),
('KY-2026-004', '嵌入式边缘计算课程实验平台建设', '校级', 'wangwu', '2026-06-01', '2026-12-31', 4.50, '进行中', '2026-06-01 09:00:00');

-- ---------------------------------------------------------------------
-- 论文（36 篇，2022—2026 年逐年增长，部分为代表性成果）
-- ---------------------------------------------------------------------
INSERT INTO `research_paper` (`title`, `authors`, `journal`, `publication_year`, `doi`, `project_id`, `file_url`, `is_representative`, `create_time`) VALUES
('基于改进YOLOv5的工业表面缺陷检测方法', '张三, 李四, 王五', '计算机学报', 2022, '10.11897/SP.J.1016.2022.01001', 'KY-2022-001', 'https://doi.org/10.11897/SP.J.1016.2022.01001', 1, '2022-03-15 10:00:00'),
('多尺度特征融合的精密零件视觉检测系统', '王五, 赵六', '仪器仪表学报', 2022, '10.19650/j.cnki.cjsi.2022.0201', 'KY-2022-002', 'https://doi.org/10.19650/j.cnki.cjsi.2022.0201', 0, '2022-06-20 10:00:00'),
('新工科背景下人工智能课程混合式教学模式探索', '赵六, 孙七', '高教论坛', 2022, '10.16697/j.cnki.2022.0901', 'KY-2022-003', '', 0, '2022-09-10 10:00:00'),
('小样本条件下目标识别方法综述', '李四, 张三', '计算机科学', 2022, '10.11896/jsjkx.220500101', NULL, '', 1, '2022-11-05 10:00:00'),
('基于对比学习的小样本图像分类算法', '张三, 李四', '自动化学报', 2023, '10.16383/j.aas.2023.0301', 'KY-2023-001', 'https://doi.org/10.16383/j.aas.2023.0301', 1, '2023-03-18 10:00:00'),
('面向矿物显微图像的多尺度分类网络', '李四, 孙七, 张三', '中国图象图形学报', 2023, '10.11834/jig.2023.0502', 'KY-2023-002', '', 0, '2023-05-22 10:00:00'),
('智慧校园多源异构数据融合模型研究', '孙七, 赵六', '计算机工程与应用', 2023, '10.3778/j.issn.1002-8331.2023.0703', 'KY-2023-003', '', 0, '2023-07-12 10:00:00'),
('基于轻量化卷积网络的嵌入式缺陷检测', '王五, 李四', '电子测量与仪器学报', 2023, '10.13382/j.jemi.2023.0807', 'KY-2022-002', '', 0, '2023-08-25 10:00:00'),
('面向精密制造的质量追溯数据管理方法', '王五, 孙七', '制造业自动化', 2023, '10.3969/j.issn.1009-0134.2023.0904', 'KY-2023-003', '', 0, '2023-09-14 10:00:00'),
('基于注意力机制的矿物图像分类方法', '李四, 张三', '计算机应用研究', 2023, '10.19734/j.issn.1001-3695.2023.1005', 'KY-2023-002', '', 1, '2023-10-30 10:00:00'),
('面向遥感影像的地物要素语义分割方法', '赵六, 孙七', '遥感学报', 2024, '10.11834/jrs.2024.0108', 'KY-2024-001', 'https://doi.org/10.11834/jrs.2024.0108', 1, '2024-01-26 10:00:00'),
('融合边缘特征的工业质检轻量化模型', '王五, 张三', '仪器仪表学报', 2024, '10.19650/j.cnki.cjsi.2024.0402', 'KY-2024-002', '', 0, '2024-04-17 10:00:00'),
('小样本目标识别的元学习方法研究', '张三, 李四', 'IEEE Transactions on Industrial Informatics', 2024, '10.1109/TII.2024.0501', 'KY-2023-001', 'https://doi.org/10.1109/TII.2024.0501', 1, '2024-05-09 10:00:00'),
('基于时序特征融合的设备故障预测方法', '李四, 王五', '振动、测试与诊断', 2024, '10.16450/j.cnki.issn.1004-6801.2024.0603', 'KY-2024-003', '', 0, '2024-06-21 10:00:00'),
('产教融合背景下人工智能专业实践教学体系构建', '孙七, 赵六', '实验室研究与探索', 2024, '10.19927/j.cnki.syjy.2024.0805', 'KY-2024-004', '', 0, '2024-08-15 10:00:00'),
('面向中小企业设备运维的故障预警系统设计', '李四, 孙七', '计算机工程与设计', 2024, '10.16208/j.issn1000-7024.2024.0906', 'KY-2024-003', '', 0, '2024-09-12 10:00:00'),
('复杂场景下目标检测的鲁棒性增强方法', '张三, 王五', '模式识别与人工智能', 2024, '10.16451/j.cnki.issn1003-6059.2024.1002', 'KY-2023-001', '', 0, '2024-10-24 10:00:00'),
('开放环境下视觉感知的域适应方法', '张三, 李四', '自动化学报', 2025, '10.16383/j.aas.2025.0201', 'KY-2025-001', 'https://doi.org/10.16383/j.aas.2025.0201', 1, '2025-02-19 10:00:00'),
('多光谱与可见光图像融合目标检测', '赵六, 王五', '光学精密工程', 2025, '10.37188/OPE.2025.0304', 'KY-2025-002', '', 0, '2025-03-21 10:00:00'),
('基于知识蒸馏的轻量化质检模型研究', '王五, 张三', '计算机辅助设计与图形学学报', 2025, '10.3724/SP.J.1089.2025.0407', 'KY-2025-003', '', 1, '2025-04-11 10:00:00'),
('数据驱动的产线视觉检测平台架构设计', '王五, 李四', '组合机床与自动化加工技术', 2025, '10.13462/j.cnki.mmtamt.2025.0503', 'KY-2025-003', '', 0, '2025-05-16 10:00:00'),
('面向矿物识别的卷积神经网络可解释性分析', '李四, 孙七', '中国图象图形学报', 2025, '10.11834/jig.2025.0602', 'KY-2023-002', '', 0, '2025-06-12 10:00:00'),
('基于无监督域自适应的遥感影像分类', '赵六, 张三', '测绘学报', 2025, '10.11947/j.AGCS.2025.0701', 'KY-2025-002', '', 1, '2025-07-08 10:00:00'),
('新工科视域下本科生科研创新能力培养路径', '孙七, 赵六', '高等工程教育研究', 2025, '10.16085/j.cnki.1001-4233.2025.0803', 'KY-2025-004', '', 0, '2025-08-20 10:00:00'),
('面向边缘设备的实时目标检测算法', '张三, 王五', 'IEEE Transactions on Industrial Informatics', 2025, '10.1109/TII.2025.0905', 'KY-2025-001', 'https://doi.org/10.1109/TII.2025.0905', 1, '2025-09-26 10:00:00'),
('多尺度注意力网络在矿物图像分类中的应用', '李四, 张三', '模式识别与人工智能', 2025, '10.16451/j.cnki.issn1003-6059.2025.1006', 'KY-2023-002', '', 0, '2025-10-15 10:00:00'),
('基于生成对抗网络的小样本数据增强', '李四, 赵六', '计算机科学', 2025, '10.11896/jsjkx.250800102', NULL, '', 0, '2025-11-03 10:00:00'),
('基于YOLO26的矿物图像实时分类方法', '张三, 李四', '中国图象图形学报', 2026, '10.11834/jig.2026.0102', 'KY-2026-001', 'https://doi.org/10.11834/jig.2026.0102', 1, '2026-01-15 10:00:00'),
('面向矿区巡检的无人机图像目标检测', '孙七, 王五', '无人系统技术', 2026, '10.20256/j.cnki.2026.0201', 'KY-2026-002', '', 0, '2026-02-10 10:00:00'),
('高光谱图像分类中的跨域自适应研究', '李四, 赵六', '遥感学报', 2026, '10.11834/jrs.2026.0305', 'KY-2026-003', '', 1, '2026-03-06 10:00:00'),
('开放环境视觉感知的鲁棒特征学习', '张三, 赵六', 'IEEE Transactions on Pattern Analysis and Machine Intelligence', 2026, '10.1109/TPAMI.2026.0301', 'KY-2025-001', 'https://doi.org/10.1109/TPAMI.2026.0301', 1, '2026-03-22 10:00:00'),
('边缘计算平台在嵌入式教学中的应用', '王五, 孙七', '实验技术与管理', 2026, '10.16791/j.cnki.sjg.2026.0403', 'KY-2026-004', '', 0, '2026-04-12 10:00:00'),
('面向智能制造的视觉质检系统设计', '王五, 张三', '仪器仪表学报', 2026, '10.19650/j.cnki.cjsi.2026.0408', 'KY-2025-003', '', 0, '2026-04-25 10:00:00'),
('多模态特征融合的矿物识别方法', '李四, 张三, 孙七', 'Expert Systems with Applications', 2026, '10.1016/j.eswa.2026.0501', 'KY-2026-001', '', 0, '2026-05-09 10:00:00'),
('高光谱遥感影像的轻量化分类网络', '赵六, 李四', '光学精密工程', 2026, '10.37188/OPE.2026.0506', 'KY-2026-003', '', 0, '2026-05-28 10:00:00'),
('小样本视觉识别的原型网络改进方法', '张三, 李四', '软件学报', 2026, '10.13328/j.cnki.jos.2026.0602', 'KY-2023-001', '', 0, '2026-06-08 10:00:00');

-- ---------------------------------------------------------------------
-- 操作日志（演示数据，系统运行后还会持续记录）
-- ---------------------------------------------------------------------
INSERT INTO `log_opers` (`title`, `business_type`, `method`, `oper_name`, `oper_url`, `oper_ip`, `oper_param`, `status`, `create_time`) VALUES
('科研项目', 1, 'POST', 'admin', '/api/v1/projects', '127.0.0.1', '新增项目 KY-2026-004 嵌入式边缘计算课程实验平台建设', '0', '2026-12-26 09:12:00'),
('论文管理', 1, 'POST', 'zhangsan', '/api/v1/papers', '127.0.0.1', '新增论文《多模态特征融合的矿物识别方法》', '0', '2026-12-26 10:35:00'),
('科研项目', 2, 'PUT', 'admin', '/api/v1/projects/KY-2026-001', '127.0.0.1', '修改项目 KY-2026-001 的经费预算与结束日期', '0', '2026-12-27 08:50:00'),
('科研项目', 5, 'POST', 'zhangsan', '/api/v1/projects/KY-2026-001/attachment', '127.0.0.1', '项目 KY-2026-001 上传任务书附件', '0', '2026-12-29 15:20:00'),
('论文管理', 2, 'PUT', 'lisi', '/api/v1/papers/34', '127.0.0.1', '修改论文《多模态特征融合的矿物识别方法》的发表信息', '0', '2026-12-30 09:05:00'),
('科研项目', 1, 'POST', 'admin', '/api/v1/projects', '127.0.0.1', '新增项目 KY-2026-001 基于YOLO26的矿物图像智能识别系统研发', '0', '2026-12-30 10:10:00'),
('用户登录', 4, 'POST', 'zhangsan', '/api/v1/auth/login', '127.0.0.1', '用户 zhangsan 登录系统', '0', '2026-12-30 14:20:00'),
('用户登录', 4, 'POST', 'admin', '/api/v1/auth/login', '127.0.0.1', '用户 admin 登录系统', '0', '2026-12-31 08:30:00');
