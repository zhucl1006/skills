# API 文档撰写规范

## 目录
1. [端点描述规范](#1-端点描述规范)
2. [参数表格规范](#2-参数表格规范)
3. [请求与响应示例](#3-请求与响应示例)
4. [错误码对照表](#4-错误码对照表)
5. [认证说明](#5-认证说明)
6. [版本变更记录](#6-版本变更记录)

---

## 1. 端点描述规范

每个 API 端点必须包含：

| 项目 | 说明 | 示例 |
|------|------|------|
| HTTP Method | GET/POST/PUT/DELETE/PATCH | `POST` |
| 路径 | RESTful 风格路径 | `/api/v1/users/{id}` |
| 简述 | 一句话描述功能 | 获取指定用户资料 |
| 详细说明 | 业务逻辑、前置条件、副作用 | 需要 admin 权限... |
| 状态标记 | stable / beta / deprecated | `stable` |
| 认证要求 | 是否需要 Token、权限等级 | Bearer Token, role: admin |

### 端点命名规范

```text
GET    /api/v1/{resource}          # 列表查询
GET    /api/v1/{resource}/{id}     # 单笔查询
POST   /api/v1/{resource}          # 新增
PUT    /api/v1/{resource}/{id}     # 全量更新
PATCH  /api/v1/{resource}/{id}     # 部分更新
DELETE /api/v1/{resource}/{id}     # 删除
```

---

## 2. 参数表格规范

### 请求参数表格格式

| 字段 | 说明 |
|------|------|
| 参数名称 | 使用 camelCase 或 snake_case（保持一致） |
| 类型 | string, integer, boolean, array, object, float, date, datetime |
| 必填 | Required / Optional |
| 默认值 | 未传时的默认值 |
| 约束 | 长度限制、正则、范围、枚举值 |
| 说明 | 参数用途描述 |

### 约束描述示例

```markdown
| 参数名称 | 类型 | 必填 | 约束 | 说明 |
|----------|------|------|------|------|
| username | string | Required | 3-32 chars, ^[a-zA-Z0-9_]+$ | 用户名称 |
| age | integer | Optional | 0-150, default: null | 年龄 |
| role | string | Required | enum: ["admin","user","guest"] | 角色 |
| email | string | Required | RFC 5322 format | 电子邮箱 |
| tags | array[string] | Optional | max 10 items, each max 50 chars | 标签列表 |
| metadata | object | Optional | max depth 3, max 50 keys | 自定义元数据 |
```

### 响应参数表格格式

同请求参数，额外包含：
- **嵌套结构**：使用缩进或 `.` 表示法（如 `data.user.name`）
- **分页信息**：`total`, `page`, `pageSize`, `hasMore`

---

## 3. 请求与响应示例

每个端点至少提供：
1. **成功请求示例**：包含完整 headers 和 body
2. **成功响应示例**：包含 status code 和完整 body
3. **错误响应示例**：至少一个常见错误场景

### 示例格式

```text
### Request
POST /api/v1/users
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...

{
  "username": "john_doe",
  "email": "john@example.com",
  "role": "user"
}

### Response 201 Created
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 12345,
    "username": "john_doe",
    "email": "john@example.com",
    "role": "user",
    "createdAt": "2025-01-15T08:30:00Z"
  }
}

### Response 409 Conflict
{
  "code": 40901,
  "message": "Username already exists",
  "details": {
    "field": "username",
    "value": "john_doe"
  }
}
```

### cURL 示例

每个端点提供可直接执行的 cURL 命令：

```bash
curl -X POST https://api.example.com/api/v1/users \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "role": "user"
  }'
```

---

## 4. 错误码对照表

### 统一错误响应格式

```json
{
  "code": 40001,
  "message": "Human-readable error message",
  "details": {}
}
```

### 错误码编码规则

| 范围 | 类别 | 说明 |
|------|------|------|
| 0 | 成功 | 请求成功 |
| 400xx | 请求错误 | 参数验证失败、格式错误 |
| 401xx | 认证错误 | Token 无效、过期 |
| 403xx | 授权错误 | 权限不足 |
| 404xx | 资源不存在 | 找不到指定资源 |
| 409xx | 冲突 | 资源已存在、状态冲突 |
| 429xx | 限流 | 请求频率超限 |
| 500xx | 服务器错误 | 内部错误 |

---

## 5. 认证说明

文档应包含：
- 认证方式（Bearer Token / API Key / OAuth2 / Session）
- Token 获取方式和有效期
- 刷新机制
- 权限等级和角色说明
- 各端点所需的最低权限

---

## 6. 版本变更记录

### 格式

```markdown
## v2.1.0 (2025-03-15)

### 新增
- POST /api/v1/users/batch - 批量创建用户

### 变更
- GET /api/v1/users - 新增 `status` 筛选参数

### 弃用
- GET /api/v1/user/{id} - 请改用 /api/v1/users/{id}

### 移除
- DELETE /api/v1/users/purge - 已移除，改用软删除

### Breaking Changes
- POST /api/v1/users 响应格式变更：`data.name` -> `data.username`
```
