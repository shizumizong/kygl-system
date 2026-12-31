# 接口文档（项目 1：科研项目管理系统）

> 机器可读的 OpenAPI 3.0 描述见同目录 `openapi.json`，可直接导入 Apifox / Postman / Swagger Editor 在线浏览与调试。

- 基础地址：`http://127.0.0.1:5000`（前端开发环境经 Vite 代理为 `/api`）
- 接口前缀：`/api/v1`，遵循 RESTful 风格
- 请求/响应格式：`application/json; charset=utf-8`（文件上传为 `multipart/form-data`）
- 认证方式：登录接口返回 JWT，后续请求在请求头携带 `AUTH-TOKEN: <token>`（兼容 `Authorization: Bearer <token>`）
- 统一响应体：

```json
{ "code": 200, "msg": "success", "data": {} }
```

- 分页响应 `data`：`{ "data": [], "pageSize": 10, "pageNum": 1, "total": 19 }`（与 `flask-teach` 的 `PageResponse.success(total, page_num, page_size, data_list)` 一致）
- 常见业务码：`200` 成功；`400` 参数/业务校验失败；`401` 未登录或 token 失效；`403` 权限不足；`404` 资源不存在；`500` 服务器内部错误

## 1. 认证接口

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| POST | `/api/v1/auth/login` | 公开 | 登录，返回 token、用户信息、角色、权限、菜单树 |
| POST | `/api/v1/auth/logout` | 登录 | 退出登录（写入操作日志） |
| GET | `/api/v1/auth/profile` | 登录 | 当前登录用户信息 |

**POST `/api/v1/auth/login`** 请求体：

```json
{ "username": "admin", "password": "admin123" }
```

响应 `data`：

```json
{
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "expire": 1798720000,
  "user": {
    "userId": 1, "username": "admin", "nickName": "系统管理员",
    "deptId": 1, "deptName": "信息工程学院", "email": "admin@cjlu.edu.cn",
    "phone": "13800000001", "roleId": 1, "roleKeys": ["admin"], "roleNames": ["超级管理员"]
  },
  "roles": ["admin"],
  "permissions": ["dashboard:view", "project:list", "project:add", "..."],
  "menus": [{ "menuId": 1, "menuName": "首页看板", "path": "/dashboard", "children": [] }]
}
```

## 2. 科研项目接口

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/v1/projects` | 登录 | 分页列表（模糊搜索、筛选、排序） |
| GET | `/api/v1/projects/options` | 登录 | 项目下拉选项（编号/名称/状态） |
| GET | `/api/v1/projects/{projectId}` | 登录 | 项目详情（含关联论文列表 `papers`） |
| POST | `/api/v1/projects` | `project:add` | 新增项目 |
| PUT | `/api/v1/projects/{projectId}` | `project:edit` | 修改项目（项目编号不可改） |
| DELETE | `/api/v1/projects/{projectId}` | `project:delete` | 删除项目（关联论文保留且 `projectId` 置空） |
| POST | `/api/v1/projects/{projectId}/attachment` | `project:upload` | 上传项目附件（`multipart/form-data`，字段名 `file`） |
| GET | `/api/v1/files/{path}` | 公开 | 访问已上传附件（UUID 文件名） |

**GET `/api/v1/projects` 查询参数**

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `pageNum` / `pageSize` | int | 页码（默认 1）/ 每页条数（默认 10，最大 100） |
| `keyword` | string | 项目名称或项目编号模糊搜索 |
| `category` | string | 类别：`国家级` / `省部级` / `横向` / `校级` |
| `status` | string | 状态：`进行中` / `已结题` / `延期` / `终止` |
| `leader` | string | 负责人账号 |
| `sortField` | string | `createTime`（默认）/ `projectId` / `startDate` / `endDate` / `budget` |
| `sortOrder` | string | `desc`（默认）/ `asc` |

**POST `/api/v1/projects` 请求体**

```json
{
  "project_id": "KY-2026-005",
  "project_name": "矿物图像智能识别方法研究",
  "category": "省部级",
  "leader": "zhangsan",
  "start_date": "2026-03-01",
  "end_date": "2027-12-31",
  "budget": 25.5,
  "status": "进行中",
  "attachment": null
}
```

校验规则：`project_id` 格式 `^[A-Z]{2,6}-\\d{4}-\\d{3,4}$` 且唯一；`project_name` 非空 ≤100 字；`category`/`status` 为枚举值；`leader` 必须为存在的正常用户；`end_date` 不得早于 `start_date`；`budget` ≥ 0（万元，两位小数）。

**附件上传**：支持 `pdf/doc/docx/xls/xlsx/ppt/pptx/zip/rar/png/jpg/jpeg`，大小 ≤10MB；返回 `{"projectId", "attachment", "url"}`。

## 3. 论文接口

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/v1/papers` | 登录 | 分页列表（模糊搜索、筛选、排序） |
| GET | `/api/v1/papers/{paperId}` | 登录 | 论文详情 |
| POST | `/api/v1/papers` | `paper:add` | 新增论文 |
| PUT | `/api/v1/papers/{paperId}` | `paper:edit` | 修改论文 |
| DELETE | `/api/v1/papers/{paperId}` | `paper:delete` | 删除论文 |

**GET `/api/v1/papers` 查询参数**

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `pageNum` / `pageSize` | int | 分页参数 |
| `keyword` | string | 标题 / 作者 / 期刊 / DOI / 所属项目名称 模糊搜索（`projectName` 可单独按项目名称模糊过滤） |
| `projectId` | string | 所属项目编号精确筛选 |
| `projectName` | string | 所属项目名称模糊筛选 |
| `category` | string | 所属项目类别筛选 |
| `status` | string | 所属项目状态筛选 |
| `isRepresentative` | bool | `true` / `false` 是否代表性成果 |
| `year` | int | 发表年份 |
| `sortField` | string | `createTime`（默认）/ `year` / `title` / `paperId` |
| `sortOrder` | string | `desc`（默认）/ `asc` |

**POST / PUT 请求体**

```json
{
  "title": "基于YOLO26的矿物图像实时分类方法",
  "authors": "张三, 李四",
  "journal": "中国图象图形学报",
  "publication_year": 2026,
  "doi": "10.11834/jig.2026.0102",
  "project_id": "KY-2026-001",
  "file_url": "https://doi.org/10.11834/jig.2026.0102",
  "is_representative": true
}
```

规则：`title`、`authors` 非空；`publication_year` 1900–2100；`project_id` 可为 `null`（不关联项目），非空时必须是已存在项目。

## 4. Dashboard 与操作日志接口

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/v1/dashboard/overview` | 登录 | 看板聚合数据（卡片、三类图表、近期动态） |
| GET | `/api/v1/logs` | `log:list` | 操作日志分页列表（`keyword`、`businessType`、分页参数） |
| GET | `/api/v1/users/options` | 登录 | 用户下拉选项（负责人选择） |
| GET | `/api/v1/health` | 公开 | 健康检查 |

**GET `/api/v1/dashboard/overview` 响应 `data` 结构**

```json
{
  "cards": { "projectTotal": 19, "paperTotal": 36, "ongoingProjects": 10, "thisYearPapers": 9, "currentYear": 2026 },
  "paperTrend": [{ "year": "2022", "count": 4 }, { "year": "2023", "count": 6 }],
  "categoryDistribution": [{ "name": "国家级", "value": 5 }, { "name": "省部级", "value": 4 }],
  "leaderRanking": [{ "leader": "zhangsan", "name": "张三", "dept": "计算机系", "count": 4 }],
  "recentLogs": [{
    "operId": 10, "title": "科研项目", "businessType": 1, "businessLabel": "新增",
    "method": "POST", "operName": "admin", "operUrl": "/api/v1/projects",
    "operIp": "127.0.0.1", "operParam": "...", "createTime": "2026-12-31 12:00:00"
  }]
}
```

说明：卡片、近 5 年论文趋势（含当前年份）、类别分布、负责人排行均实时查询 MySQL；`recentLogs` 取最近 10 条操作日志，按时间倒序。

日志 `businessType`：`0 其他`、`1 新增`、`2 修改`、`3 删除`、`4 登录`、`5 上传`、`6 退出`。

## 5. 权限标识一览

| 权限标识 | 说明 | 管理员 | 科研人员 |
| --- | --- | --- | --- |
| `dashboard:view` | 查看首页看板 | ✓ | ✓ |
| `project:list` | 查看项目 | ✓ | ✓ |
| `project:add` | 新增项目 | ✓ | ✓ |
| `project:edit` | 编辑项目 | ✓ | ✓ |
| `project:delete` | 删除项目 | ✓ | ✗ |
| `project:upload` | 上传项目附件 | ✓ | ✓ |
| `paper:list` | 查看论文 | ✓ | ✓ |
| `paper:add` | 新增论文 | ✓ | ✓ |
| `paper:edit` | 编辑论文 | ✓ | ✓ |
| `paper:delete` | 删除论文 | ✓ | ✗ |
| `log:list` | 查看操作日志 | ✓ | ✗ |

## 6. 错误响应示例

```json
{ "code": 400, "msg": "project_id: String should match pattern '^[A-Z]{2,6}-\\d{4}-\\d{3,4}$'", "data": null }
```

```json
{ "code": 401, "msg": "未登录或登录状态已失效，请重新登录", "data": null }
```

```json
{ "code": 403, "msg": "权限不足，无法执行该操作", "data": null }
```
