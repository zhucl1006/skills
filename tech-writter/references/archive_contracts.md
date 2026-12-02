# 双端归档与异常处置协议

本文档定义 `tech-writter` 完成 `/archify` 图表产出与正文撰稿后的双端归档契约：Notion 归档（模式 A）与本地 Markdown 归档（模式 B），以及异常处置矩阵。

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

- **禁止写入非受支持 HTML 标签**：不得出现 `<div>`、`<details>`、`<figure>`、`<small>`、`<sup>`、`<sub>`、`<mark>`（Notion 会将其当成纯文本字面量保存）。
- **代码块嵌套规则**：外层围栏长度必须严格大于内部最长反引号长度。例如包含三反引号示例时，外层使用四反引号（```` ```` ````）。不可使用缩进代码块。
- **管线表转义**：普通表格使用 Markdown 管线表，单元格内的字面量 `|` 必须转义为 `\|`；样式表格使用 Notion XML `<table>`，二者不可混用。
- **标题不重复**：页面标题写入 `properties.title`（或数据库 Title 字段），不在 `content` 顶部重复写一级标题。
- **实体引用**：引用现有 Notion 页面、数据库或成员时优先使用 `<mention url="...">Label</mention>`；外部链接使用标准 `[text](https://...)`。

### 1.4 图表 HTML 上传与 `<embed>` 嵌入协议

通过 `/archify finalize` 产出的 standalone HTML（通常超过 200 KiB）严禁以源码形式粘贴进页面，统一走 File Upload API 上传并内嵌：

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

## 2. 模式 B：Markdown 归档协议

### 2.1 输出路径与目录规范

- 正文 `.md` 落盘至用户指定路径或仓库约定目录（如 `docs/architecture/<slug>.md`、`docs/api/<slug>.md`）。
- 静态图表资源统一存放在 Markdown 同级 `assets/` 目录：`<md-dir>/assets/<diagram-slug>.svg`。

### 2.2 静态 SVG 导出前检查与执行

1. **导出前存在性检查（强制）**：
   - 运行导出命令前，先检查 `<md-dir>/assets/<diagram-slug>.svg` 是否已存在。
   - `export-svg.mjs` 会对已存在的目标文件直接报错 `Output already exists` 并退出；同时直接覆盖既有图片会破坏用户已有资产。
   - 若目标 `.svg` 已存在：暂停并向用户确认是覆盖旧图还是改用带版本/主题后缀的新文件名，获批后再执行。
2. **执行官方导出命令**：
   ```bash
   node <archify-skill-dir>/bin/export-svg.mjs <diagram.html> <md-dir>/assets/<diagram-slug>.svg auto
   ```
3. **产物校验**：
   - 确认命令退出码为 `0`；
   - 确认生成的 `.svg` 文件非空，首部包含 `<svg`（可带 XML 声明）且尾部以 `</svg>` 结束。

### 2.3 图文混排引用规范

- 在 `.md` 中使用相对路径单独成段嵌入：
  ```markdown
  ![<图表标题：一句话核心结论>](./assets/<diagram-slug>.svg)
  ```
- 每张图紧邻下方必须配对一段简明读图路径与文字结论（说明输入起点、主路径、关键分支与边界条件），禁止只贴图不解释。

### 2.4 无 Chrome 与平台不支持 SVG 的兜底路径

以下两种场景必须严格区分处理，不得混为一谈：

1. **场景一：目标平台不支持 SVG（本机具备可用 Chrome / Chromium）**：
   - 经用户确认改用栅格图后，调用统一入口 `archify.mjs visual-check`（内部调度 `bin/visual-check.mjs`）：
     ```bash
     node <archify-skill-dir>/bin/archify.mjs visual-check <diagram.html> --out-dir <review-dir> --summary --require-provenance
     ```
   - **关键落盘步骤**：`visual-check` 仅会在 `<review-dir>` 下产出 `<diagram-slug>.visual-check.1440x900.light.png`（及暗色/其他视口截图），**不会自动写入 `<md-dir>/assets/<diagram-slug>.png`**。必须人工或脚本将选定视口与主题对应的截图文件复制/重命名为 `<md-dir>/assets/<diagram-slug>.png`（检查不覆盖既有文件）并校验存在后，方可在 `.md` 中引用：
     ```markdown
     ![<图表标题：一句话核心结论>](./assets/<diagram-slug>.png)
     ```
   - 在交付说明中注明改用 PNG 兜底的原因。
2. **场景二：本机彻底缺少 Chrome / Chromium**：
   - `export-svg.mjs` 会退出报错 `Chrome or Chromium not found; set ARCHIFY_CHROME to its executable`。
   - **严禁在无浏览器环境下盲跑 `visual-check`**（`visual-check` 同样依赖 Chrome/Chromium）。
   - 保留已通过 `/archify finalize` 校验的 `<diagram>.html` 成品路径，转入 `BLOCKED_WITH_ERROR` 并向用户报告缺失浏览器可执行文件的具体报错，提示设置 `ARCHIFY_CHROME=/path/to/chrome` 后重跑导出命令（或由用户在有浏览器的机器打开 `.html` 导出 PNG）。

---

## 3. 双端异常处置矩阵

发生以下异常时，状态机立即转入 `BLOCKED_WITH_ERROR` 或执行对应的显式确认流程，**严禁静默降级**：

| 异常场景 | 允许动作 | 严禁动作 |
| --- | --- | --- |
| `/archify finalize` 失败且 2 轮定向修复后仍未通过 | 转入 `BLOCKED_WITH_ERROR`，汇报失败阶段（`validate`/`deliver`/`check`/`browser-check`）与完整诊断码 | **严禁**回退为裸文本代码块绘图或交付未过门禁的 HTML |
| Notion MCP 不可用、未授权或目标页面/数据库无写入权限 | 保留本地 Markdown 与 `.html` 草稿路径并转入 `BLOCKED_WITH_ERROR`，汇报缺失权限详情，建议补齐权限或切换模式 B（本地 Markdown 归档） | **严禁**把长篇 HTML 源码塞进 Notion 代码块，或擅自写入未授权空间 |
| Notion `notion-create-file-upload` 或 `POST upload_url` 失败 / 超 20 MiB / 非 `uploaded` 状态 | 保留已通过门禁的本地 `.html` 成品路径与已撰正文草稿，转入 `BLOCKED_WITH_ERROR` 汇报具体 HTTP 状态码与体积问题，建议切换模式 B | **严禁**写入失效的 `file-upload://` 引用或把 HTML 文本贴入正文 |
| `export-svg.mjs` 目标 `.svg` 已存在 | 暂停导出，询问用户确认覆盖或更换 `<diagram-slug>` | **严禁**未经确认删除或覆盖既有用户图片 |
| 本机彻底缺少 Chrome / Chromium | 保留已通过门禁的 `.html` 成品路径，转入 `BLOCKED_WITH_ERROR` 报错并引导设置 `ARCHIFY_CHROME=/path/to/chrome` 重跑 | **严禁**在无浏览器环境盲跑 `visual-check`、静默删图或回退文本块绘图 |
| 目标平台不支持 SVG（本机具备 Chrome） | 经用户确认后执行 `archify.mjs visual-check`，将 `<review-dir>` 生成的 PNG 复制至 `<md-dir>/assets/<diagram-slug>.png` 后改用 PNG 引用并注明原因 | **严禁**留下指向无效或不被渲染 `.svg` 的死链，或未复制截图即直接引用不存在的 `.png` 路径 |
| 仓库源码存在外部黑盒（如私有协议未在当前仓库） | 将缺失事实写入 `Known Gaps / Assumptions` 并继续交付已验证部分 | **严禁**虚构端点、字段、错误码或架构依赖 |
