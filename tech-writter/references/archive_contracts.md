# 双端归档与异常处置协议

本文档定义 `tech-writter` 按归档目标完成双模画图与正文撰稿后的双端归档契约：Notion 归档（模式 A：`/archify` HTML 上传内嵌）与本地 Markdown 归档（模式 B：免 `/archify`，内嵌原生 Mermaid 或结构化表格），以及异常处置矩阵。

---

## 1. 模式 A：Notion 归档协议

### 1.1 前置检查

开始归档前，确认当前会话具备以下 Notion MCP 工具可用权限：

- `notion-fetch`
- `notion-create-pages` 与 `notion-update-page`
- `notion-create-file-upload`
- 按需辅助：`notion-search`、`notion-get-async-task`

首次写入 Notion 页面正文前，读取 MCP 资源 `notion://docs/notion-flavored-markdown-spec`（客户端不支持资源接口时改用 `notion-fetch` 读取该 URI）以核对最新格式约束。

### 1.2 目标位置解析（严禁硬编码）

1. **严禁**在技能、脚本或默认配置中硬编码任何 Notion 页面 URL 或 32 位数据库/页面 ID。
2. 若用户已指定目标页面 URL/ID 或数据库 URL/ID：
   - 调用 `notion-fetch` 读取目标实体；
   - 若目标为数据库，从返回的 `<database>` / `<data-source url="collection://...">` 提取 `data_source_id`、准确字段名、Title 属性名及是否存在 `Files` 类型属性；创建页面时使用 `data_source_id` 作为 `parent`（不使用裸数据库 ID 应对多数据源数据库）。
   - 若目标为普通页面，使用 `page_id` 作为 `parent`（创建子页面）或通过 `notion-update-page` 定向更新。
3. 若用户未指定目标位置：
   - 在 `CLARIFYING` 阶段询问目标页面/数据库位置，或显式确认是否以 `creation_mode: "draft"` 创建工作区私人草稿页（即 `notion_destination = "private_draft_confirmed"`）；
   - 仅在用户明确确认后方可使用 `creation_mode: "draft"`（且不可同时传入 `parent`），创建后在回复中告知页面当前为私人草稿并询问是否需要移动。

### 1.3 Notion-flavored Markdown 写作约束

- **禁止裸 Mermaid 代码块**：Notion 模式下不使用裸 `mermaid` 代码块；所有非 `text_first` 图表一律经 `/archify finalize` 生成独立可交互 HTML 后按 `1.4` 走 File Upload + `<embed>` 内嵌。
- **禁止写入非受支持 HTML 标签**：不得出现 `<div>`、`<details>`、`<figure>`、`<small>`、`<sup>`、`<sub>`、`<mark>`（Notion 会将其当成纯文本字面量保存）。
- **代码块嵌套规则**：外层围栏长度必须严格大于内部最长反引号长度。例如包含三反引号示例时，外层使用四反引号（```` ```` ````）。不可使用缩进代码块。
- **管线表转义**：普通表格使用 Markdown 管线表，单元格内的字面量 `|` 必须转义为 `\|`；样式表格使用 Notion XML `<table>`，二者不可混用。
- **标题不重复**：页面标题写入 `properties.title`（或数据库 Title 字段），不在 `content` 顶部重复写一级标题。
- **实体引用**：引用现有 Notion 页面、数据库或成员时优先使用 `<mention url="...">Label</mention>`；外部链接使用标准 `[text](https://...)`。

### 1.4 图表 HTML 上传与 `<embed>` 嵌入协议

当 `archive_target == "notion"` 且 `diagram_density != "text_first"` 时，通过 `/archify finalize` 产出的 standalone HTML（通常超过 200 KiB）严禁以源码形式粘贴进页面，统一走 File Upload API 上传并内嵌（当 `diagram_density == "text_first"` 时跳过本节）：

1. **创建上传会话**：调用 `notion-create-file-upload`，参数仅传：
   ```json
   { "filename": "<diagram-slug>.html" }
   ```
   **必须省略 `content_type`**，由 Notion 根据扩展名推断类型，避免 MIME 不一致导致渲染异常。
2. **执行二进制上传**：向工具返回的 `upload_url` 发送单次 `multipart/form-data` `POST` 请求：
   - 表单字段名固定为 `file`，填入本地 `<diagram-slug>.html` 文件内容；
   - 请求头必须完整携带工具返回的全部 `upload_headers`；
   - 单次文件大小不得超过 `20 MiB`（同时受工作区文件大小上限约束）。
3. **校验上传状态**：确认上传响应返回 `status: "uploaded"`，记录 `file_upload_id` 与工具/响应提供的 `suggested_markdown`（格式形如 `<embed source="file-upload://<file_upload_id>" />`）。
4. **写入页面正文与属性**：
   - 将 `<embed source="file-upload://<file_upload_id>" />` **单独成段**写入页面正文（前后各保留一个空行），并在紧邻段落附上该图的读图路径与核心结论；
   - 若写入数据库且 Schema 包含 `Files` 属性，可在 `properties` 的对应数组字段同步附加：
     ```json
     { "type": "file_upload", "file_upload": { "id": "<file_upload_id>" } }
     ```

---

## 2. 模式 B：Markdown 归档协议（免 `/archify`）

### 2.1 输出路径与覆盖保护

- 正文 `.md` 落盘至用户指定路径或仓库约定目录（如 `docs/architecture/<slug>.md`、`docs/api/<slug>.md`）。
- 本地 Markdown 模式**不使用 `/archify`**（不运行 `finalize` 等任何 `/archify` 脚本，不生成独立 `.html` 或外部图片资产目录）。
- 落盘前先检查目标 `.md` 文件是否已存在；若同名文件已存在且用户未明确要求更新覆盖该文件，先暂停并向用户确认是覆盖更新还是改用新文件名，避免破坏既有文档。

### 2.2 原生 Mermaid 与结构化表格绘图规范

当 `diagram_density != "text_first"` 时，直接在 `.md` 文档内使用语法合规的原生 ```` ```mermaid ```` 代码块或结构化 Markdown 管线表绘制图表（当 `diagram_density == "text_first"` 时不写入任何图表代码块，仅保留文字与契约表格）：

1. **受支持图类型选型**：
   - 架构拓扑、模块依赖、请求与数据流：`flowchart TD` / `flowchart LR`
   - 跨组件调用与认证刷新时序：`sequenceDiagram`
   - 生命周期与状态迁移：`stateDiagram-v2`
   - 数据库表结构与实体关系：`erDiagram`
   - 类与领域模型结构：`classDiagram`
   - 阶段演进、时间线或矩阵映射：优先使用有向流程图（`flowchart LR` / `flowchart TD`）或结构化 Markdown 表格，不使用非标准扩展图语法。
2. **语法防错硬性检查**：
   - **特殊字符标签强制加双引号**：凡节点标签包含圆括号 `()`、方括号 `[]`、花括号 `{}`、斜杠 `/`、冒号 `:`、分号 `;` 或空格时，必须使用双引号包裹，例如 `auth["Auth Middleware (JWT)"]`，严禁裸写 `auth[Auth Middleware (JWT)]`；
   - **禁止内嵌 HTML 标签**：不得在节点标签或连线说明中写入 `<br/>`、`<b>` 等 HTML 标签；
   - **围栏与空行闭合**：`mermaid` 代码块反引号围栏必须完整成对闭合，且与上下正文段落各保留一个空行。

### 2.3 图文混排与结论配对规范

- 每段 `mermaid` 代码块（或核心架构表格）紧邻下方必须配对一段简明读图路径与文字结论（说明输入起点、主路径、关键分支与边界条件），禁止只贴图不解释。

---

## 3. 双端异常处置矩阵

发生以下异常时，状态机立即转入 `BLOCKED_WITH_ERROR` 或执行对应的显式确认流程，**严禁静默降级**：

| 异常场景 | 允许动作 | 严禁动作 |
| --- | --- | --- |
| Notion 模式下 `/archify finalize` 失败且 2 轮定向修复后仍未通过 | 转入 `BLOCKED_WITH_ERROR`，汇报失败阶段（`validate`/`deliver`/`check`/`browser-check`）与完整诊断码 | **严禁**在 Notion 模式下回退为裸 `mermaid` 代码块或交付未过门禁的 HTML |
| Notion MCP 不可用、未授权或目标页面/数据库无写入权限 | 保留本地草稿与 `.html` 成品路径并转入 `BLOCKED_WITH_ERROR`，汇报缺失权限详情，建议补齐权限或经用户确认切换模式 B（本地 Markdown 归档） | **严禁**把长篇 HTML 源码塞进 Notion 代码块，或擅自写入未授权空间 |
| Notion `notion-create-file-upload` 或 `POST upload_url` 失败 / 超 20 MiB / 非 `uploaded` 状态 | 保留已通过门禁的本地 `.html` 成品路径与已撰正文草稿，转入 `BLOCKED_WITH_ERROR` 汇报具体 HTTP 状态码与体积问题，建议重试或经用户确认切换模式 B | **严禁**写入失效的 `file-upload://` 引用或把 HTML 文本贴入正文 |
| 本地 Markdown 目标 `.md` 已存在且用户未明确指示覆盖 | 暂停写入，询问用户确认覆盖更新既有文件或改用新路径 | **严禁**未经确认静默覆盖既有用户文档 |
| 仓库源码存在外部黑盒（如私有协议未在当前仓库） | 将缺失事实写入 `Known Gaps / Assumptions` 并继续交付已验证部分 | **严禁**虚构端点、字段、错误码或架构依赖 |
