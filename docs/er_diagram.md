# 数据库设计说明（项目 1）

- 数据库：`vueworkdb_teach`（MySQL 8.0+，utf8mb4 / InnoDB）
- 建表脚本：`sql/schema.sql`；基础数据与演示数据：`sql/seed.sql`；合并导入脚本：`sql/vueworkdb_teach.sql`
- 陈氏 E-R 图：`docs/figures/fig_er.png`

## 一、表清单（9 张）

| 表名 | 中文名 | 说明 |
| --- | --- | --- |
| `sys_depts` | 部门表 | 部门名称、负责人、排序 |
| `sys_roles` | 角色表 | 角色名称、角色标识（`admin` / `researcher`） |
| `sys_users` | 用户表 | 账号、密码哈希（PBKDF2-SHA256）、姓名、部门外键 |
| `sys_user_roles` | 用户角色关联表 | 用户 N:M 角色（联合唯一键） |
| `sys_menus` | 菜单/权限表 | 菜单（`C`）与按钮权限（`F`），权限标识如 `project:add` |
| `sys_role_menus` | 角色菜单关联表 | 角色 N:M 菜单（联合唯一键） |
| `research_project` | 科研项目表 | 任务书“科研项目管理表” |
| `research_paper` | 论文管理表 | 任务书“论文管理表” |
| `log_opers` | 操作日志表 | 登录、新增、修改、删除、上传、退出操作记录 |

## 二、主要业务表字段

### research_project（科研项目表）

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `project_id` | varchar(20) | 主键 | 项目编号，如 `KY-2026-001` |
| `project_name` | varchar(100) | 非空，索引 | 项目名称 |
| `category` | varchar(20) | 非空，CHECK 枚举 | 国家级 / 省部级 / 横向 / 校级 |
| `leader` | varchar(64) | 非空，外键 → `sys_users.username` | 项目负责人 |
| `start_date` | date | 非空 | 开始日期 |
| `end_date` | date | 可空，CHECK ≥ start_date | 结束日期 |
| `budget` | decimal(12,2) | 非空，CHECK ≥ 0 | 经费预算（万元） |
| `status` | varchar(10) | 非空，CHECK 枚举 | 进行中 / 已结题 / 延期 / 终止 |
| `attachment` | varchar(200) | 可空 | 附件相对路径 |
| `create_time` | datetime | 默认当前时间 | 创建时间 |
| `update_time` | datetime | 自动更新 | 更新时间 |

### research_paper（论文管理表）

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `paper_id` | bigint | 主键自增 | 论文 ID |
| `title` | varchar(200) | 非空 | 论文标题 |
| `authors` | varchar(200) | 非空 | 作者列表（逗号分隔） |
| `journal` | varchar(100) | 可空 | 发表期刊/会议 |
| `publication_year` | int | 可空，索引 | 发表年份 |
| `doi` | varchar(50) | 可空 | DOI 号 |
| `project_id` | varchar(20) | 可空，外键 → `research_project.project_id`（ON DELETE SET NULL） | 所属项目 |
| `file_url` | varchar(200) | 可空 | PDF 全文链接 |
| `is_representative` | tinyint(1) | 非空，默认 0 | 是否代表性成果 |
| `create_time` / `update_time` | datetime | 默认当前时间 / 自动更新 | 创建、更新时间 |

## 三、联系与基数（陈氏 E-R 记号）

| 联系 | 实体 | 基数 | 实现 |
| --- | --- | --- | --- |
| 包含 | 部门 — 用户 | 1 : n | `sys_users.dept_id` 外键 |
| 拥有 | 用户 — 角色 | m : n | 中间表 `sys_user_roles` |
| 授权 | 角色 — 菜单权限 | m : n | 中间表 `sys_role_menus` |
| 负责 | 用户 — 科研项目 | 1 : n | `research_project.leader` → `sys_users.username` |
| 关联 | 科研项目 — 论文 | 1 : n（论文可为空） | `research_paper.project_id`，删除项目时置空 |
| 产生 | 用户 — 操作日志 | 1 : n | `log_opers.oper_name` 记录操作人账号 |

图中矩形表示实体，椭圆表示属性（下划线为主键），菱形表示联系，连线上标注联系基数 `1 / n / m`。

## 四、第三范式（3NF）说明

1. **1NF**：所有字段均为不可再分的原子值；作者列表按任务书约定以逗号分隔存储于单列（应用层展示拆分），不设重复组；多对多关系（用户—角色、角色—菜单）拆分为独立中间表，不把多值集合塞进单列。
2. **2NF**：每张表均以单列主键（业务表 `project_id`、自增 `paper_id` 等）标识，非主属性完全函数依赖于主键；中间表使用自增主键 + 联合唯一键，不存在部分依赖。
3. **3NF**：消除传递依赖——部门名称只存于 `sys_depts`，用户表仅保存 `dept_id`；负责人姓名、部门名称通过外键/关联查询获得，不在项目表冗余；角色名称只存于 `sys_roles`，权限标识只存于 `sys_menus`；菜单名称不冗余存储于角色表。项目表的 `leader` 引用 `sys_users.username`（唯一键），论文表通过 `project_id` 引用项目，不存在非主属性对非主属性的依赖。

与参考库 `vueworkdb_teach.sql` 相比的主要规范化调整：移除 `sys_users.role_ids / post_ids / role_id / salt` 等冗余或历史列，改为 `sys_user_roles` 中间表；移除 `sys_role_menus.role_name` 冗余列；业务表按任务书字段重新设计（原 `project_info`、`research_paper` 字段不足以支撑任务书要求）。

## 五、基础数据

- 部门 4 个：信息工程学院、计算机系、电子信息系、自动化系
- 角色 2 个：`admin`（超级管理员）、`researcher`（科研人员）
- 用户 6 个：`admin / admin123`，`zhangsan`、`lisi`、`wangwu`、`zhaoliu`、`sunqi` 密码均为 `123456`（PBKDF2-SHA256 哈希存储）
- 菜单 11 条：4 个页面菜单 + 7 个按钮权限；`sys_role_menus` 中 admin 拥有全部 11 项，researcher 拥有 8 项（无删除与日志权限）
- 演示数据：19 个科研项目（2022—2026 年、四种类别、四种状态）、36 篇论文（2022—2026 年逐年增长，部分代表性成果、部分未关联项目）、8 条操作日志
