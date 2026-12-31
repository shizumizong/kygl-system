# 科研项目管理系统（项目1：前后端分离的 Web 应用系统）

基于 `vue3-teach`（前端）与 `flask-teach`（后端）教学模板的分层结构，按《工程案例》项目任务书项目 1 的要求重新实现的科研项目与论文成果管理系统。系统采用前后端分离架构：Vue3 单页应用通过 RESTful API 访问 Flask 后端，数据持久化到 MySQL 8.0；所有接口以 `/api/v1/` 开头，使用 **JWT + 装饰器** 完成认证与 RBAC 权限校验。

## 一、功能清单（对应任务书）

| 任务书要求 | 实现情况 |
| --- | --- |
| 科研项目管理 | 列表支持按项目名称/编号模糊搜索、按类别/状态/负责人筛选、按开始日期/结束日期/经费排序；新增、编辑、删除；详情页展示全部字段与关联论文列表；附件上传（PDF/Office/压缩包/图片，≤10MB） |
| 论文管理 | 列表支持按标题/作者/期刊/DOI 模糊搜索，按所属项目、项目类别、项目状态、代表性成果、发表年份筛选，按年份/创建时间/标题排序；详情弹窗展示全部字段；新增、编辑、删除；所属项目可为空 |
| Dashboard 看板 | 统计卡片（项目总数、论文总数、进行中项目数、今年论文数，实时查库）；ECharts 图表：近 5 年论文发表趋势（折线图）、项目类别分布（环形图）、负责人项目数量排行（柱状图）；近期动态展示最近 10 条操作日志（含时间、操作人） |
| 技术选型 | 前端 Vue3 + Vite + Element Plus + ECharts；后端 Flask 2.3 + SQLAlchemy 2.0 + Pydantic；数据库 MySQL 8.0；RESTful API；JWT + 装饰器 |
| 接口规范 | 统一 `/api/v1/` 前缀；统一响应体 `{code, msg, data}`；统一异常处理与 Pydantic 表单校验 |
| 数据库设计 | 9 张表、满足第三范式；陈氏（Chen）E-R 图见 `docs/figures/fig_er.png`，建表 + 基础数据脚本 `sql/schema.sql`、`sql/seed.sql` |
| 认证授权 | JWT（HS256，8 小时有效）+ `@jwt_required` / `@require_perm` 装饰器；RBAC：用户—角色—菜单权限五表模型；密码 PBKDF2-SHA256 哈希存储 |
| 版本控制与文档 | Git 仓库（等待确认后推送远程）；本 README + `docs/api.md` 接口文档 + `docs/er_diagram.md` |

## 二、技术栈

- **前端**：Vue 3.5、Vite 5、Vue Router 4、Element Plus 2.8、ECharts 5.5、Axios（`AUTH-TOKEN` 请求头拦截器）
- **后端**：Flask 2.3、SQLAlchemy 2.0、PyMySQL、Pydantic v2 + pydantic-settings、PyJWT、waitress（生产 WSGI）
- **数据库**：MySQL 8.0.46（本地独立实例，端口 3306，库名 `vueworkdb_teach`，utf8mb4 / InnoDB）
- **测试**：pytest（接口自动化 7 组用例）+ Edge 无头浏览器端到端流程验证

## 三、目录结构

```
kygl-system/
├── backend/                       # Flask 后端（参考 flask-teach 分层）
│   ├── src/
│   │   ├── main.py                # 入口：python src/main.py（开发）/ kygl-prod（waitress）
│   │   ├── apps/                  # 应用层：Flask 初始化、JWT 装饰器、路由
│   │   │   ├── __init__.py        # 模块级 Flask 应用、DDetBlueprint、get_app()、全局异常处理、蓝图导入
│   │   │   ├── auth.py            # create_access_token / jwt_required / require_perm
│   │   │   ├── errors.py          # ApiError
│   │   │   ├── routes/            # auth_routes / project_routes / paper_routes / misc_routes
│   │   │   └── schemas/           # *_vm.py（Pydantic 模型，继承 BaseResponse）+ common.py（CommonResponse / PageResponse）
│   │   ├── config/                # pydantic-settings 配置与日志
│   │   └── db/
│   │       ├── __init__.py        # engine / Session（sqlalchemy.orm.Session）
│   │       ├── misc.py            # initialize_database()（按模型建表）
│   │       ├── models/            # 9 张表的 ORM 模型
│   │       └── services/          # 业务服务（静态方法，参考 flask-teach）
│   ├── tests/test_api.py          # pytest 接口测试
│   ├── uploads/                   # 项目附件上传目录
│   ├── .env / .env.example        # 环境变量（数据库、JWT、上传目录）
│   ├── pyproject.toml             # 依赖与脚本入口（pip install -e .）
│   └── requirements.txt
├── frontend/                      # Vue3 前端（参考 vue3-teach 结构）
│   ├── src/
│   │   ├── api/                   # 接口封装（auth/project/paper/dashboard）
│   │   ├── utils/request.ts       # axios 实例（VITE_API_URL）+ 拦截器（AUTH-TOKEN、统一错误处理）
│   │   ├── utils/storage.ts       # Local / Session 缓存工具（沿用 vue3-teach）
│   │   ├── utils/auth.ts          # 登录态（Session）与权限判断
│   │   ├── router/index.ts        # 路由与登录/权限守卫
│   │   ├── layout/index.vue       # 侧边栏 + 顶栏布局
│   │   ├── views/                 # login / dashboard / project / paper / log
│   │   └── styles/index.css       # 全局主题样式
│   ├── vite.config.ts             # 从 .env 读取端口，/api 代理到 127.0.0.1:5000
│   ├── .env / .env.development / .env.production   # VITE_PORT、VITE_API_URL 等
│   └── package.json
├── sql/
│   ├── schema.sql                 # 建表脚本（9 张表、外键、CHECK、索引）
│   ├── seed.sql                   # 基础数据（admin、角色、菜单）+ 演示数据（19 项目/36 论文/日志）
│   └── vueworkdb_teach.sql        # 合并版一键导入脚本
├── scripts/
│   ├── init_db.py                 # 执行 schema.sql + seed.sql 初始化数据库
│   ├── start_mysql.bat            # 启动本地 MySQL（端口 3306）
│   ├── gen_combined_sql.py        # 生成 sql/vueworkdb_teach.sql
├── docs/
│   ├── api.md / openapi.json      # 接口文档（Markdown 说明 + OpenAPI 3.0，可导入 Apifox/Postman/Swagger）
│   ├── er_diagram.md              # 数据库设计说明（3NF 论证）
│   └── figures/                   # 架构图、E-R 图、用例图、时序图与运行截图
├── tools/mysql-8.0.46-winx64/     # 本地 MySQL 程序（数据目录 tools/mysql-data）
└── .venv/                         # Python 虚拟环境（工作区内部）
```

## 四、快速启动

> 约定：MySQL 端口 `3306`，后端 `http://127.0.0.1:5000`，前端 `http://127.0.0.1:5173`。所有依赖均安装在工作区内（`.venv`、`frontend/node_modules`）。

### 1. 启动 MySQL

```bat
scripts\start_mysql.bat
```

或手动执行：

```bat
tools\mysql-8.0.46-winx64\bin\mysqld.exe --defaults-file=E:/free/gongchenganli/kygl-system/tools/my.ini --console
```

### 2. 初始化数据库（可选，重建表与演示数据）

```bat
.venv\Scripts\python.exe scripts\init_db.py
```

脚本会执行 `sql/schema.sql` 与 `sql/seed.sql`（**会清空并重建业务表**）。也可以将 `sql/vueworkdb_teach.sql` 直接导入 Navicat / MySQL 客户端。

### 3. 启动后端（端口 5000）

```bat
cd backend
..\.venv\Scripts\python.exe src\main.py
```

生产模式：先在 `backend` 下执行 `..\.venv\Scripts\python.exe -m pip install -e .`，再运行 `..\.venv\Scripts\kygl-prod.exe`（waitress）。

### 4. 启动前端（端口 5173）

```bat
cd frontend
npm install
npm run dev
```

浏览器访问 `http://127.0.0.1:5173`。Vite 将 `/api` 代理到后端 `http://127.0.0.1:5000`，无需额外跨域配置。

### 5. 演示账号

| 账号 | 密码 | 角色 | 权限说明 |
| --- | --- | --- | --- |
| `admin` | `admin123` | 超级管理员 | 全部菜单与操作权限（含删除、操作日志） |
| `zhangsan` | `123456` | 科研人员 | 看板、项目/论文查看与新增、编辑、上传附件；无删除与日志权限 |

> 其余演示用户：`lisi` / `wangwu` / `zhaoliu` / `sunqi`，密码均为 `123456`。

## 五、接口文档

- 接口文档：`docs/api.md`（Markdown 说明，含请求/响应示例、错误码、权限说明）+ `docs/openapi.json`（OpenAPI 3.0 描述文件，可直接导入 Apifox / Postman / Swagger Editor 进行在线浏览与调试）
- 所有接口统一前缀 `/api/v1/`，认证接口返回的 JWT 需放入请求头 `AUTH-TOKEN`（兼容 `Authorization: Bearer <token>`）
- 统一响应格式：`{"code": 200, "msg": "success", "data": ...}`（`CommonResponse`）；分页数据：`data = {data, pageSize, pageNum, total}`（`PageResponse`，与 flask-teach / vue3-teach 模板一致，前端列表读取 `res.data.data`）

示例：

```bash
# 登录
curl -X POST http://127.0.0.1:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"admin\",\"password\":\"admin123\"}"

# 携带 token 查询项目列表
curl "http://127.0.0.1:5000/api/v1/projects?keyword=矿物&pageNum=1&pageSize=10" \
  -H "AUTH-TOKEN: <token>"
```

## 六、数据库设计

- 数据库：`vueworkdb_teach`（沿用 `vueworkdb_teach.sql` 的库名与 `sys_users / sys_roles / sys_menus / sys_role_menus / log_opers` 命名习惯）
- 9 张表：`sys_depts`、`sys_roles`、`sys_users`、`sys_user_roles`、`sys_menus`、`sys_role_menus`、`research_project`、`research_paper`、`log_opers`
- 规范化：删除 `sys_users.role_ids / post_ids` 冗余列，改用 `sys_user_roles` 中间表；菜单与角色通过 `sys_role_menus` 关联，满足第三范式（详见 `docs/er_diagram.md`）
- 业务表 `research_project`、`research_paper` 按任务书字段设计，含外键（负责人 → `sys_users.username`；论文.所属项目 → `research_project.project_id`，`ON DELETE SET NULL`）、唯一键、索引与 CHECK 约束（类别/状态枚举、经费非负、日期先后）
- E-R 图（陈氏记号）：`docs/figures/fig_er.png`

## 七、权限模型（RBAC）

- 用户 N:M 角色（`sys_users`—`sys_user_roles`—`sys_roles`）
- 角色 N:M 菜单/权限（`sys_roles`—`sys_role_menus`—`sys_menus`，`menu_type` 为 `C` 菜单 / `F` 按钮）
- 登录时按角色聚合菜单树与权限标识（如 `project:add`、`paper:delete`）；`admin` 角色直通全部权限
- 后端每个写接口使用 `@require_perm("...")` 装饰器校验权限，前端同时根据权限隐藏按钮与菜单（双重控制）

## 八、测试与验证

```bat
cd backend
..\.venv\Scripts\python.exe -m pytest -q
```

覆盖内容：登录与 JWT（错误密码 400、未带/伪造 token 401）、项目校验与 CRUD、模糊搜索/筛选/日期排序、附件上传（含中文文件名与类型拦截）、论文 CRUD 与筛选、删除项目保留论文并置空关联、科研人员越权 403、看板统计与日志倒序。

前端构建：`cd frontend && npm run build`（已通过）。

## 九、与教学模板的对应关系

- 后端沿用 `flask-teach` 的 `apps / config / db` 分层与 `DDetBlueprint` 蓝图注册方式；新增业务表遵循《python后台注意》中的五步：`db/models` 增加实体类 → `db/services` 增加 service → `apps/schemas` 增加 `*_vm.py`（并在 `__init__.py` 导入）→ `apps/routes` 增加接口文件 → `apps/__init__.py` 中 `from apps.routes.xxx import *` 完成注册；配置沿用 `pydantic-settings` + `.env`。
- 前端沿用 `vue3-teach` 的 `src/api` 接口模块、`src/utils/request.ts` 拦截器（`AUTH-TOKEN` 请求头）、`/@` 路径别名与后台管理布局思路，并按本项目精简为登录、看板、项目、论文、日志五个模块。
- 数据库沿用 `vueworkdb_teach.sql` 的库表命名，按任务书重新设计业务表与规范化 RBAC 中间表。

## 十、后续事项

- 密码默认口令仅用于演示，部署前请修改 `admin` 等账号密码及 `JWT_SECRET`
- 附件下载接口 `/api/v1/files/<path>` 使用随机 UUID 文件名，未加鉴权；如需严格权限可在前端改为携带 token 请求 Blob
- 远程 Git 仓库（GitHub）尚未推送，等待确认后提交
