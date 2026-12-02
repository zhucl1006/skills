# Jira Execution

## 目标

将确认并通过 DoR 自检的用户故事可靠地落到 Jira，而不是只停留在聊天内容中。

## 工具选择

优先使用以下 Jira MCP 工具：

- 新建 Story：`jira_create_issue`
- 更新已有卡片：`jira_update_issue`
- 关联上级 Epic：`jira_link_to_epic`
- 需要补充评论时：`jira_add_comment`
- 需要建立依赖关系时：`jira_create_issue_link`

## 创建还是更新

### 创建
满足以下任一条件时，优先创建：
- 用户明确说“创建 Jira 卡片”
- 当前没有现成 Jira Key
- 这是一个全新的用户故事

### 更新
满足以下任一条件时，优先更新：
- 用户明确给出 Jira Key
- 用户要求“更新已有 Story”
- 当前讨论是在已有卡片基础上补全标题、描述、验收标准、Out of Scope 或标签

## 创建流程

1. 确认用户已经认可故事内容且通过 DoR 检查
2. 生成 Summary、Description、Labels（及 Epic Key，如有）
3. 调用 `jira_create_issue`
4. 若有上级 Epic Key，调用 `jira_link_to_epic` 关联
5. 返回创建结果，并简述写入内容

推荐参数：
- `project_key`: `<PROJECT_KEY>`（使用用户指定的项目 Key）
- `issue_type`: `Story`
- `summary`: 使用精简标题
- `description`: 使用完整用户故事

`description` 推荐结构：

```md
## 背景与价值
<为什么做 / 关联的 Epic 目标>

## 用户故事
作为 <角色>
我想要 <目标>
以便于 <业务价值>

## 验收标准
1. AC-01（主流程）：Given ... When ... Then ...
2. AC-02（异常/边界）：Given ... When ... Then ...

## 范围与边界（备注）
- 明确不包含（Out of Scope）：...
- 约束：...
- 依赖项：...
```

## 更新流程

1. 读取已有 Jira Key
2. 重新确认这次要更新哪些字段
3. 优先组织成 ADF 描述结构
4. 调用 `jira_update_issue`
5. 返回更新结果，并简述修改内容

推荐更新策略：
- `summary` 有变化时一并更新
- `description` 使用结构化内容整体替换，避免局部拼接导致格式失衡
- `labels` 只增补与当前故事强相关的标签

## ADF 更新规则

当执行更新时，默认优先使用 ADF 风格组织描述内容。即使工具参数表现为字符串，也要先在内部按照 ADF 的章节结构组织内容，再写入。

章节顺序固定为：
1. 背景与价值
2. 用户故事
3. 验收标准（保留 `AC-01..N` 编号）
4. 范围与边界（含 Out of Scope、约束、依赖项）

验收标准使用有序列表表达。范围与边界中的项使用无序列表表达。详细骨架见 [jira-adf.md](./jira-adf.md)。

## Labels 建议

默认至少带一个通用标签：`feature`。按语义追加 1–2 个：
- 前端主导：`frontend`
- 后端主导：`backend`
- 外部系统对接：`integration`
- 管理后台类：`admin`
- 数据展示类：`reporting`
- 认证鉴权类：`auth`

通常 1–3 个足够，不堆砌无关标签。

## 返回格式

执行 Jira 操作后，返回内容至少包含：
- Jira Key（及关联的 Epic Key，如有）
- Summary
- 执行动作：已创建 / 已更新
- 写入的核心变更摘要

## 注意事项

- 创建前必须得到用户明确确认
- 不要因为用户给了一个模糊想法就直接建卡
- 不要把 React、API、数据库表结构等实现细节写入 Story 描述
- 如果需求明显过大，先垂直拆分再逐项确认建卡
