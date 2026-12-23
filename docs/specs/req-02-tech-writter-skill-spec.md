# [SKILLS-REQ-2] tech-writter 技术档案编写技能 Executable Spec

> <b>上游 User Story</b>：<mention url="https://app.notion.com/p/42a7c56b0c0f817398c8fb10b978f94f">ORCA-2：新建技术档案编写技能 tech-writter（接入 archify 与 Notion/Markdown 双模归档并替换本机）</mention>（<code>ApprovalStatus = Approved 已批准</code>）<br /><b>Backlog 任务</b>：<mention url="https://app.notion.com/p/42a7c56b0c0f8122b176ed0979d48e08">[SKILLS-REQ-2] 新建技术档案编写技能 tech-writter（接入 archify 与 Notion/Markdown 双模归档并替换本机）</mention><br /><b>目标仓库 / 平台</b>：<code>zhucl1006/skills</code>（<code>github</code>，无外部 Jira 同步）<br /><b>状态</b>：<code>Approved 已批准</code>

## 1. 目标与范围红线

- <b>核心目标</b>：在公开仓库 <code>zhucl1006/skills</code> 新建并发布 <code>tech-writter</code> 技能包（并同步替换本机 <code>~/.agents/skills/tech-writter</code> 且保持跨客户端软链有效），实现「先源码取证 → 单题澄清锁定 → <code>/archify</code> 校验出图 → Diátaxis/<code>unslop</code> 撰稿 → Notion 内嵌 / Markdown SVG 双端归档」的标准化技术档案生产链路。
- <b>In Scope</b>：
  - <code>zhucl1006/skills</code> 新增 <code>tech-writter/</code> 技能目录并同步更新根目录 <code>README.md</code>。
  - 保留并脱敏通用化 <code>references/api_doc_spec.md</code>；移除旧版 <code>assets/template.html</code>、<code>references/diagram_guide.md</code>、<code>scripts/html_to_pdf.py</code>、<code>scripts/html_to_docx.py</code>。
  - 融合 <code>technical-writing</code>（Diátaxis 象限分离、<code>unslop</code> 克制表达）与原 <code>tech-writter</code> 源码取证/<code>Known Gaps</code>/单题澄清门禁，支持系统架构、后端 API 与专题交接三类档案。
  - 强制使用 <code>/archify</code> + <code>finalize</code> 生成与校验全部图表，支持 Notion（<code>notion-create-file-upload</code> + <code><embed source="file-upload://..." /></code>）与 Markdown（<code>export-svg.mjs</code> 导出 <code>./assets/*.svg</code> + PNG 兜底说明）双端归档。
  - 替换本机 <code>/Users/zhuchunlei/.agents/skills/tech-writter</code>，验证 <code>~/.claude/skills/tech-writter</code> 与 <code>~/.gemini/config/skills/tech-writter</code> 软链可用。
- <b>Out of Scope（严格继承上游红线，禁止实现）</b>：
  - ❌ 不在 <code>tech-writter</code> 中硬编码任何固定 Notion 页面 URL、数据库 ID 或内部 Jira 项目 Key。
  - ❌ 不保留或新增裸 <code>mermaid</code> 代码块教程、手写 CDN HTML 模板，也不将 <code>archify</code> 运行时源码复制到 <code>tech-writter/</code> 目录内。
  - ❌ 不包含从 Archify HTML 导出 PDF / DOCX 的转换功能（移除 <code>scripts/html_to_pdf.py</code> 与 <code>scripts/html_to_docx.py</code>）。
  - ❌ 不自动遍历仓库批量补写历史全量文档（仅按单次触发范围编写）。
  - ❌ 不生成开发计划或修改目标仓库业务代码。

### 交互式工作流图预览（由 <code>/archify</code> 生成并经 <code>finalize</code> 校验通过）

<embed source="notion-file-block://42a7c56b-0c0f-8183-8c7e-ebf9e3061127/aa7ff752-5ec6-494d-aa18-57cbd694ebf2?space_id=63e42a1c-6a79-4263-8180-becedec564cd&name=tech-writter-workflow.html" />

---

## 2. 技能包目录契约、资产取舍与脱敏规范（AC-01, AC-06, AC-07）

### 2.1 目标目录结构与文件契约（<code>zhucl1006/skills</code>）

| 路径 | 必须/可选 | 职责与内容契约 | 脱敏与边界约束 |
| --- | --- | --- | --- |
| <code>tech-writter/SKILL.md</code> | 必须 | 主指令入口：Frontmatter（<code>name: tech-writter</code>  • 触发词）、源码取证规范、5 维澄清状态机、Diátaxis + <code>unslop</code> 写作纪律、<code>/archify</code> 门禁、双端归档总控、Known Gaps 规范 | 不硬编码任何 Notion ID / Jira Key / 内网域；不贴长模板全文，通过相对链接指向 <code>references/</code> |
| <code>tech-writter/agents/openai.yaml</code> | 必须 | 对齐同仓 <code>spec-writer/agents/openai.yaml</code> 格式，声明 <code>interface.display_name</code>、<code>short_description</code>、<code>default_prompt</code> | 仅包含通用技能描述与 <code>$tech-writter</code> 触发示例 |
| <code>tech-writter/references/api_doc_spec.md</code> | 必须 | 从旧版迁移保留：端点头、请求/响应参数表、cURL/JSON 示例、统一错误码编码、认证说明、Changelog 格式 | 保留结构并检查通用化：仅使用 RFC 2606 占位域名（<code>api.example.com</code>）与通用示例（<code>john_doe</code>、<code>YOUR_TOKEN</code>） |
| <code>tech-writter/references/doc_archetypes.md</code> | 必须 | 三类档案骨架定义（系统架构说明 / 后端服务 API 文档 / 专题交接文档）、Diátaxis 主次象限约束与必含/按需章节说明 | 不包含私有业务实体、部门或项目代号 |
| <code>tech-writter/references/archive_contracts.md</code> | 必须 | Notion 归档协议（含 Notion-flavored Markdown 规则与 <code>notion-create-file-upload</code>  • <code>\<embed></code> 流程）与 Markdown 归档协议（<code>export-svg.mjs</code> 与 PNG 兜底流程） | 不含固定工作区/页面 ID 或 token 字面量 |
| <code>README.md</code>（仓库根） | 必须 | 新增 <code>tech-writter</code> 章节（适用场景、触发方式、核心能力）、更新 <code>npx skills add</code> 安装命令与目录结构树 | 须基于最新 <code>main</code>（含 <code>ORCA-1</code> 合入后的目录现状）增量编辑，严禁覆盖其他技能变更 |

### 2.2 淘汰资产清理清单（AC-03, AC-06, AC-07）

以下旧版 <code>~/.agents/skills/tech-writter/</code> 资产不得合入公开仓库，且在替换本机目录时必须彻底删除：

| 旧版路径 | 处置动作 | 原因 |
| --- | --- | --- |
| <code>assets/template.html</code>（及空 <code>assets/</code> 目录） | <b>删除</b> | 淘汰依赖 CDN 的手写 HTML 模板，改由 <code>/archify</code> 统一产出 |
| <code>references/diagram_guide.md</code> | <b>删除</b> | 淘汰裸 <code>mermaid</code> 代码块与手写 SVG 动画指南 |
| <code>scripts/html_to_pdf.py</code> | <b>删除</b> | PDF 转换已移出本期范围（Out of Scope） |
| <code>scripts/html_to_docx.py</code>（及空 <code>scripts/</code> 目录） | <b>删除</b> | DOCX 转换已移出本期范围（Out of Scope） |

### 2.3 本机替换与跨客户端软链契约（AC-07）

- <b>同步源与目标</b>：以仓库验收通过后的 <code>tech-writter/</code> 目录全量覆盖 <code>/Users/zhuchunlei/.agents/skills/tech-writter/</code>（使用清理旧文件后的同步策略，确保旧 <code>assets/</code>、<code>scripts/</code>、<code>references/diagram_guide.md</code> 不残留）。
- <b>软链保持有效</b>：
  - <code>/Users/zhuchunlei/.claude/skills/tech-writter</code> → <code>../../.agents/skills/tech-writter</code>
  - <code>/Users/zhuchunlei/.gemini/config/skills/tech-writter</code> → <code>../../../.agents/skills/tech-writter</code>
- <b>可验证条件</b>：两处软链 <code>test -L</code> 与 <code>test -f \<symlink>/SKILL.md</code> 均返回成功，且读取到的 Frontmatter 与仓库 <code>tech-writter/SKILL.md</code> 字节一致。

### 2.4 公开仓脱敏红线（AC-06）

新增与修改文件中严禁出现以下模式：

1. 内部 Jira 项目 Key（除标准 HTTP/通用缩写外，禁止特定业务项目 Key 真实单号）。
2. 内部域名、内网 IP（<code>10.x</code>、<code>172.16-31.x</code>、<code>192.168.x</code>、私有公司内网域）、真实 Notion 页面/数据库 ID。
3. 公司实名、内部团队/群组代号、地域敏感组织名、真实用户 PII 或真实密钥。

---

## 3. 领域模型与结构化单题澄清门禁契约（AC-02）

### 3.1 交付上下文配置模型（<code>DeliveryConfig</code>）

| 字段名 | 类型 / 枚举 | 必填 | 校验规则 / 锁定来源 | 说明 |
| --- | --- | --- | --- | --- |
| <code>scope</code> | <code>system_architecture</code> \| <code>backend_api</code> \| <code>topic_handoff</code> | 是 | 仅强信号锁定（用户显式指定 / 仓内明确模板）；不可由服务名推断 | 决定档案骨架与 Diátaxis 主象限 |
| <code>depth</code> | <code>full_handoff</code> \| <code>standard</code> \| <code>quick_overview</code> | 是 | 仅强信号锁定；「写完整一点」「写手册」等模糊表述仍判为 <code>UNKNOWN</code> | 控制参数覆盖率、样例数量与流程详略 |
| <code>archive_target</code> | <code>notion</code> \| <code>markdown</code> | 是 | 仅强信号锁定；输出路径仅当含 <code>.md</code> 且无 Notion 意图时才结合语境判定 | 决定走 Notion 内嵌还是本地 SVG 导出 |
| <code>notion_destination</code> | <code>page_or_db_url</code> \| <code>private_draft_confirmed</code> | 条件必填 | 当 <code>archive_target = notion</code> 时必填；禁止预设固定库 | 用户指定页面/数据库，或显式确认建私有草稿 |
| <code>language</code> | <code>repo_convention</code> \| <code>zh-TW</code> \| <code>zh-CN</code> \| <code>en</code> | 是 | 若仓库 <code>AGENTS.md</code> / 既有文档已唯一锁定语言，则自动 <code>LOCKED</code> 跳过提问 | 正文、图表标题与 <code>Known Gaps</code> 统一语言 |
| <code>diagram_density</code> | <code>key_flows</code> \| <code>comprehensive</code> \| <code>text_first</code> | 条件必填 | 当 <code>scope</code> 为 <code>system_architecture</code> / <code>topic_handoff</code> 或含内部逻辑且未锁定时询问 | 控制 <code>/archify</code> 图表数量与颗粒度 |

### 3.2 强信号 vs 弱信号判定规则

- <b>强信号（直接标为 </b><b><code>LOCKED</code></b><b>，禁止重复追问）</b>：
  1. 用户当前请求中已明确写出具体选项值（例如「为 auth-service 写完整交接版后端 API 文档，输出为 Markdown，简体中文」）。
  2. 目标仓库 <code>AGENTS.md</code> 或现有文档规范对某维度存在唯一硬性要求（如规定全仓文档统一英文）。
  3. 代码结构或既有交付流程唯一锁定（如纯单文件 CLI 工具无 HTTP API，但仍需确认 <code>scope</code> 属系统架构还是专题交接）。
- <b>弱信号（严禁推断，必须置为 </b><b><code>UNKNOWN</code></b><b> 并触发澄清）</b>：
  - 仅出现服务名或目录名（如「写 order-service 手冊」→ <code>scope</code>/<code>depth</code>/<code>archive_target</code> 均未锁定）。
  - 泛化词（如「技术档案」「交接文档」「写详细点」）。
  - Skill 自身标记为 <code>Recommended</code> 的默认倾向。

### 3.3 状态流转机

| 当前状态 | 触发事件 | 目标状态 | 前置条件 / 副作用 |
| --- | --- | --- | --- |
| <code>INIT</code> | 收到用户写档指令 | <code>EVIDENCE_GATHERING</code> | 解析目标仓库或上下文路径 |
| <code>EVIDENCE_GATHERING</code> | 只读取证完成，存在任一 <code>UNKNOWN</code> 维度 | <code>CLARIFYING</code> | 已建立「文件路径 + 符号/接口/配置」证据清单；禁止提前撰写正文 |
| <code>EVIDENCE_GATHERING</code> | 只读取证完成，全部必需维度 <code>LOCKED</code> | <code>DIAGRAMMING</code>（需出图）或 <code>AUTHORING</code>（<code>text_first</code>） | 无需提问，直接进入生产阶段 |
| <code>CLARIFYING</code> | 收到用户回答，锁定当前维度但仍有其他 <code>UNKNOWN</code> | <code>CLARIFYING</code> | 首行用 1 句确认刚锁定项，接着仅提出下 1 个缺失问题 |
| <code>CLARIFYING</code> | 收到用户回答，全部必需维度 <code>LOCKED</code> | <code>DIAGRAMMING</code>（需出图）或 <code>AUTHORING</code>（<code>text_first</code>） | 首行确认最终锁定项，开始出图/撰稿 |
| <code>DIAGRAMMING</code> | 所有 <code>/archify</code> 图表均通过 <code>finalize</code> | <code>AUTHORING</code> | 记录每个图表的 <code>.html</code> 路径与校验状态 |
| <code>AUTHORING</code> | 完成骨架撰写、<code>unslop</code> 扫描与 <code>Known Gaps</code> 标注 | <code>ARCHIVING</code> | 依据 <code>archive_target</code> 路由到 Notion 或 Markdown 协议 |
| <code>ARCHIVING</code> | 归档写入与附件/图片校验均成功 | <code>COMPLETED</code> | 返回交付链接/路径及未验证缺口摘要 |
| 任意阶段 | 缺少必要前置（无可读目标代码 / Notion MCP 失败 / 缺 Chrome 等） | <code>BLOCKED_WITH_ERROR</code> | 显式输出失败环节、原因与修复动作；严禁静默降级或编造内容 |

### 3.4 单题澄清输出契约（硬性结构门禁）

每次处于 <code>CLARIFYING</code> 态向用户提问时，单条回复<b>严格且仅允许</b>包含以下 3 部分：

1. <b>已锁定项确认（最多 1 行）</b>：仅在非首题时出现，简短确认用户上一轮刚锁定的选项（不可重贴历史全部已锁定清单）。
2. <b>唯一待回答问题（1 个）</b>：只问当前优先级最高的 1 个缺失维度（建议优先级：<code>scope</code> → <code>depth</code> → <code>archive_target</code> → <code>notion_destination</code> → <code>language</code> → <code>diagram_density</code>）。
3. <b>恰好 3 个互斥选项</b>：编号 <code>1.</code>–<code>3.</code>，其中<b>恰好 1 项</b>标注 <code>Recommended: <一句话理由></code>，文案须结合当前项目改写，不得在同一回复中追问第 2 题。

---

## 4. 多档案骨架、Diátaxis 与 <code>unslop</code> 写作契约（AC-01）

### 4.1 写作纪律（融合 <code>technical-writing</code> 与 <code>unslop</code>）

- <b>源码取证先于撰稿</b>：撰稿前必须先只读检索目标仓库真实代码、路由、Schema、配置与测试，建立证据列表。正文所有路径、函数/类符号、CLI 参数、环境变量、状态码必须与证据一致；未读取或无法确认的细节写入文末 <code>Known Gaps / Assumptions</code>，禁止猜测补全。
- <b>Diátaxis 象限分离</b>：同一章节只采用一种文档模式，不混写：
  - <b>Explanation</b>：讲清架构意图、边界、设计取舍与约束（用于系统架构与内部机制说明）。
  - <b>Reference</b>：只列可查证事实——端点、参数表、错误码、配置项、数据字段（保持客观精炼，不写教学叙事或主观评价）。
  - <b>How-to</b>：面向任务的直接祈使句步骤（前置条件 → 命令/操作 → 可观测结果，用于专题交接与接入指引）。
- <b><code>unslop</code></b><b> 克制表达</b>：
  - 删除空话与 AI 套话（禁止使用「值得注意的是」「赋能」「全面展示」「不仅…而且…」三段式凑数、空泛总结句、装饰性 emoji、无关感叹号）。
  - 使用短句与主动语态，优先使用真实符号名与具体数字，不用同义词替换同一概念。

### 4.2 三类档案骨架定义

| 档案类型（<code>scope</code>） | 主/辅 Diátaxis 象限 | 必含章节（顺序固定，不适用章节须显式说明原因） |
| --- | --- | --- |
| <code>system_architecture</code>（系统架构说明） | 主 <code>Explanation</code>  • 局部 <code>Reference</code> | 1. 系统定位与边界 2. 核心组件与职责矩阵 3. 关键链路与数据流（<code>/archify</code> <code>architecture</code> / <code>sequence</code> / <code>dataflow</code>）4. 存储与状态模型（<code>/archify</code> <code>erd</code> / <code>lifecycle</code>）5. 设计权衡与非功能约束 6. 部署与外部依赖 7. <code>Known Gaps / Assumptions</code> |
| <code>backend_api</code>（后端服务 API 文档） | 主 <code>Reference</code>  • 局部 <code>Explanation</code> | 遵循 <code>references/api_doc_spec.md</code>：1. Overview 2. Authentication & Authorization 3. API Reference（含参数表、成功/错误示例、cURL）4. Error Code Reference 5. Internal Logic（<code>/archify</code> 图表 + 文字说明）6. Database Schema（<code>/archify</code> <code>erd</code>）7. Performance & Rate Limiting 8. Version Changelog（标明基线）9. <code>Known Gaps / Assumptions</code> |
| <code>topic_handoff</code>（专题交接文档） | 主 <code>How-to</code>  • <code>Explanation</code> | 1. 交接范围与前置条件 2. 代码入口与核心模块索引（真实路径/符号）3. 核心流程与状态机（<code>/archify</code> <code>workflow</code> / <code>lifecycle</code>）4. 本地运行、配置项与验证命令 5. 已知风险、排障路径与待办 6. <code>Known Gaps / Assumptions</code> |

---

## 5. <code>/archify</code> 出图与双端归档接口契约（AC-03, AC-04, AC-05）

### 5.1 <code>/archify</code> 出图与校验门禁（AC-03）

- <b>禁用项</b>：禁止输出 <code>mermaid</code> 围栏代码块；禁止创建或引用任何手写 CDN HTML 模板。
- <b>调用方式</b>：直接调用本机已安装的 <code>/archify</code> 技能（例如 <code>~/.agents/skills/archify/bin/archify.mjs</code>），不得把 <code>archify</code> 源码拷贝进 <code>tech-writter/</code>。
- <b>类型路由</b>：
  - 组件/部署边界 → <code>architecture</code>；请求时序 → <code>sequence</code>；审批/分支流程 → <code>workflow</code>；数据血缘 → <code>dataflow</code>；状态迁移 → <code>lifecycle</code>；表结构 → <code>erd</code>；模块树/类图 → <code>tree</code> / <code>class</code>。
- <b>强制校验命令</b>：

```bash
node <archify-skill-dir>/bin/archify.mjs finalize <type> <candidate.json> <output.html> --quality showcase --json
```

- 若为真实代码仓库取证图表，附加 <code>--repo-root <repo-root></code> 并提供 <code>sources</code> 引用。
- <b>门禁通过标准</b>：退出码为 <code>0</code> 且输出 JSON 中 <code>status === "pass"</code>、<code>gates.validate === "pass"</code>、<code>gates.deliver === "pass"</code>、<code>gates.check === "pass"</code>、<code>gates.browser-check === "pass"</code>。未通过则按诊断原地修复（最多 2 轮 focused repair），仍失败则进入 <code>BLOCKED_WITH_ERROR</code> 报告具体诊断。

### 5.2 模式 A：Notion 归档接口契约（AC-04）

- <b>前置检查</b>：确认当前运行环境具备可用 Notion MCP（<code>notion-fetch</code>、<code>notion-create-pages</code> / <code>notion-update-page</code>、<code>notion-create-file-upload</code>）。
- <b>目标解析（无硬编码）</b>：
  1. 优先读取用户在对话中明确指定的页面 URL 或数据库 <code>collection://</code> URL，先执行 <code>notion-fetch</code> 获取目标结构/属性 Schema。
  2. 若用户未指定具体目标页面/数据库：询问用户希望归档到的位置，或提示「是否创建为私有草稿（<code>creation_mode: "draft"</code>）」；确认后方可写入。
- <b>正文格式规范</b>：严格遵守 <code>notion://docs/notion-flavored-markdown-spec</code>：
  - 不使用未支持的 raw HTML 标签（<code><div></code>、<code><details></code>、<code><small></code>、<code><sup></code>、<code><sub></code>、<code><mark></code>）。
  - 若代码块内部含三反引号，外层必须使用四反引号。
  - 表格使用标准管线表（转义单元格内 <code>|</code>），不混用 HTML <code><table></code>。
- <b>Archify HTML 内嵌上传协议（处理 > 200 KiB 限制）</b>：
  - 注：经实测，<code>archify</code> 独立交互 HTML 通常在 700 KiB–1.2 MiB（远超 <code>notion-create-attachment</code> <code>content</code> 参数 204,800 bytes / 200 KiB 上限），因此标准主路径统一走 <code>notion-create-file-upload</code>：

  1. 调用 <code>notion-create-file-upload</code>：<code>{ "filename": "<diagram-slug>.html" }</code>（省略 <code>content_type</code> 以按 <code>.html</code> 自动推断），获取 <code>file_upload_id</code>、<code>upload_url</code>、<code>upload_headers</code>。
  2. 执行单次 <code>multipart/form-data</code> <code>POST</code> 请求至 <code>upload_url</code>，附带全部 <code>upload_headers</code>，表单字段 <code>file</code> 指向本地已通过 <code>finalize</code> 的 <code>.html</code> 文件（单次上传限 ≤ 20 MiB 且受工作区文件大小配额限制）。
  3. 验证上传响应返回 <code>status: "uploaded"</code> 与 <code>suggested_markdown</code>（形如 <code><embed source="file-upload://<file_upload_id>" /></code>）。
  4. 调用 <code>notion-create-pages</code> 或 <code>notion-update-page</code>，将 <code><embed source="file-upload://<file_upload_id>" /></code> 单独成段写入页面正文对应图表小节；若写入目标是含 <code>file</code> 类型字段的数据库，可同步附带 <code>{"type":"file_upload","file_upload":{"id":"<file_upload_id>"}}</code>。

### 5.3 模式 B：Markdown 归档接口契约（AC-05）

- <b>默认 SVG 导出命令</b>：对每张已通过 <code>finalize</code> 校验的 <code>.html</code> 图表，调用 <code>archify</code> 官方脚本导出静态 SVG 至 <code>.md</code> 同级相对目录 <code>./assets/</code>：

```bash
node <archify-skill-dir>/bin/export-svg.mjs <diagram.html> <md-dir>/assets/<diagram-slug>.svg auto
```

- <b>前置防冲突处理</b>：<code>export-svg.mjs</code> 源码内置防覆盖检查（<code>fs.existsSync(output)</code> 存在即抛错 <code>Output already exists</code>）。归档流程在执行导出前必须检查目标 <code>.svg</code> 是否已存在；若存在，需提示用户确认覆盖或使用带版本号的新文件名后再执行。
- <b>Markdown 引用与配对文字</b>：在 <code>.md</code> 文档中按相对路径嵌入：<code>![<图表标题与一句话结论>](./assets/<diagram-slug>.svg)</code>，并在图片前后紧邻段落写出读图路径、条件分支与核心结论。
- <b>PNG 兜底机制</b>：当运行环境缺少 Chrome/Chromium（或目标阅读平台不支持 SVG 时），输出明确错误/提示并说明两条兜底路径：
  1. 本机配置 <code>ARCHIFY_CHROME=/path/to/chrome</code> 后重试 <code>export-svg.mjs</code>；
  2. 或改用 <code>node <archify-skill-dir>/bin/visual-check.mjs</code> / 浏览器导出视口 PNG，置于 <code>./assets/<diagram-slug>.png</code> 并在 <code>.md</code> 中引用。

### 5.4 双端归档异常矩阵

| 异常场景 | 触发条件 | 规定行为 | 严禁行为 |
| --- | --- | --- | --- |
| Notion MCP 未配置或鉴权失败 | 工具不存在或返回未登录/权限错误 | 立即停止写入，告知缺失的 MCP 能力或目标页权限，保留本地草稿 | ❌ 不得把 HTML 源码塞入 Notion 代码块替代 |
| Notion <code>file_upload</code> 失败/超限 | 文件 > 20 MiB、工作区超额、网络或 upload URL 过期 | 报错并打印文件字节数与失败阶段，建议重传或切换 Markdown 归档 | ❌ 不得省略 <code><embed></code> 或伪造已内嵌 |
| 缺 Chrome / Chromium | <code>export-svg.mjs</code> 报 <code>Chrome or Chromium not found</code> | 保留 <code>.html</code> 成品路径，提示安装 Chrome 或设置 <code>ARCHIFY_CHROME</code>，附 PNG 兜底指引 | ❌ 不得静默回退为裸 <code>mermaid</code> 代码块 |
| 目标平台不支持 SVG | 用户显式告知阅读器不支持 SVG | 按 PNG 兜底流程说明导出 <code>./assets/*.png</code> 并替换相对链接 | ❌ 不得留死链 |
| <code>.svg</code> 目标文件已存在 | <code>fs.existsSync(output)</code> 为真 | 停止覆盖并询问用户确认替换或改名，不直接强删旧资产 | ❌ 不得未经确认覆盖用户既有图片 |

---

## 6. 非功能与安全约束

- <b>上下文与输出安全</b>：<code>SKILL.md</code> 及 <code>references/</code> 中严禁出现凭据、Token、<code>upload_headers</code> 示例值、内部服务器域名或真实业务字段。
- <b>零运行时耦合</b>：<code>tech-writter/</code> 保持纯 Markdown + YAML 结构，不复制 <code>archify</code> 的 <code>node_modules</code> 或 JS 源码，仅在文档中引用 <code><archify-skill-dir>/bin/*.mjs</code> 标准接口。
- <b>仓库并发锁遵守</b>：<code>zhucl1006/skills</code> 当前由 <code>ORCA-1</code> 占用；<code>Developer</code> 须等 <code>项目经理</code> 释放/分配仓库锁后基于最新 <code>main</code> 拉取 worktree 实施。

---

## 7. AC → 自动化 / 实跑验证矩阵（QA 验收基准）

| AC-ID | 上游验收标准摘要 | 验证层级 | 测试场景与关键通过断言 |
| --- | --- | --- | --- |
| <b>AC-01</b> | 多档案骨架、代码取证、Diátaxis 分离、<code>unslop</code>、Known Gaps | Static Check + E2E Simulation | 1) 检查 <code>SKILL.md</code> 与 <code>references/doc_archetypes.md</code> 完整定义 3 类档案骨架、取证前置指令、Diátaxis 象限规则与 <code>Known Gaps</code> 节；<br />2) 选定一个样例仓库实跑：验证生成正文含真实文件路径/符号名、无编造接口、未验证项进入 <code>Known Gaps</code>，且无 AI 套话（对照 <code>unslop</code> 规则抽检通过）。 |
| <b>AC-02</b> | 结构化单题澄清门禁（1 题 + 3 互斥选项 + 1 Recommended；弱信号不推断） | E2E Simulation（多组 Prompt 回归） | 1) 输入「帮我写 auth 服务技术手冊」：断言技能未直接写正文，而是仅提出第 1 题（如文档范围），且格式严格为「1 个问题 + 3 个互斥选项 + 1 个 Recommended 含理由」；<br />2) 输入已锁定全维度的完整指令：断言技能跳过已锁定问题不重复追问。 |
| <b>AC-03</b> | 全量 <code>/archify</code> 出图与 <code>finalize</code> 校验，禁用裸 Mermaid 与 CDN 模板 | Static Check + Integration Test | 1) 全包 <code>rg -n "mermaid\|cdn\\.\|template\\.html\|diagram_guide" tech-writter/</code> 返回 0 命中；<br />2) 实跑样例出图：断言调用 <code>archify.mjs finalize</code> 且返回 <code>status: "pass"</code> 与 0 errors，产物目录不包含旧 <code>assets/template.html</code> 或 <code>diagram_guide.md</code>。 |
| <b>AC-04</b> | Notion 归档不硬编码 ID，遵守 NFM，超 200 KiB HTML 用 <code>notion-create-file-upload</code>  • <code>\<embed></code> | Static Check + Integration Test | 1) 检查 <code>tech-writter/</code> 无硬编码 Notion 32 位页面/数据库 ID；<br />2) 实测将 >200 KiB 的 <code>archify</code> HTML 通过 <code>notion-create-file-upload</code> 上传并在测试 Notion 页写入 <code><embed source="file-upload://..." /></code>（<code>notion-fetch</code> 回读确认 <code><embed></code> 存在）；<br />3) 模拟无权限/上传失败分支，验证报错明确且未将 HTML 源码塞入代码块。 |
| <b>AC-05</b> | Markdown 归档默认用 <code>export-svg.mjs</code> 导出 <code>./assets/*.svg</code>  • 配对文字 + PNG 兜底说明 | Integration Test | 1) 实跑 <code>node .../archify/bin/export-svg.mjs \<diagram.html> \<tmp>/assets/flow.svg auto</code>：断言生成有效 <code><svg></code> 文件且 <code>.md</code> 使用 <code>![...](./assets/flow.svg)</code> 与配对文字；<br />2) 验证文档与规则覆盖「缺 Chrome / 目标不支持 SVG」时的报错与 PNG 兜底指引。 |
| <b>AC-06</b> | 合入 <code>zhucl1006/skills</code>、更新 <code>README.md</code>、保留脱敏 <code>api_doc_spec.md</code>、全仓脱敏 | Static Check + Diff Review | 1) 检查 <code>README.md</code> 包含 <code>tech-writter</code> 介绍、安装命令、目录树且未破坏现有条目；<br />2) 核对旧 <code>scripts/html_to_pdf.py</code>、<code>scripts/html_to_docx.py</code>、<code>assets/template.html</code>、<code>references/diagram_guide.md</code> 未合入；<br />3) 脱敏正则扫描新增/修改文件（内部域名、Jira Key、公司/团队名、真实敏感字段）0 命中。 |
| <b>AC-07</b> | 替换本机 <code>~/.agents/skills/tech-writter</code> 且保持 <code>~/.claude/skills/tech-writter</code> 与 <code>~/.gemini/config/skills/tech-writter</code> 软链有效 | Integration / Shell Check | 1) 比对 <code>~/.agents/skills/tech-writter/</code> 与仓库 <code>tech-writter/</code> 文件列表一致且无旧版 4 个淘汰文件；<br />2) 执行 <code>readlink</code> 与 <code>head -n 5</code> 读取 <code>~/.claude/skills/tech-writter/SKILL.md</code> 及 <code>~/.gemini/config/skills/tech-writter/SKILL.md</code>，断言软链未断开且版本一致。 |

---

## 8. 假设与待确认项（Open Questions）

- <b>已采用假设</b>：
  1. 目标仓 <code>README.md</code> 沿用现有中文说明 + <code>npx skills add https://github.com/zhucl1006/skills --skill tech-writter</code> 安装格式；若 <code>ORCA-1</code> 合入时调整了 <code>README.md</code> 章节结构，以合入后的最新 <code>main</code> 为准。
  2. <code>tech-writter/references/api_doc_spec.md</code> 与 <code>SKILL.md</code> 的内部规范语言允许延续中文（与同仓 <code>epic-writer</code>、<code>user-story-writer</code>、<code>spec-writer</code> 保持一致），同时保留通用双语触发词与英文技术术语。
  3. <code>archify</code> 在运行环境中以标准技能目录安装（如 <code>~/.agents/skills/archify</code> 或当前客户端技能目录），不将 <code>archify</code> 打包进 <code>tech-writter</code>。
- <b>待主人确认阻塞项</b>：<b>无高阻塞问题</b>，请审阅本 Executable Spec 与内嵌流程图；确认批准后，我将更新 Notion 状态、写审计日志，并将 Backlog <code>ORCA-2</code> 流转至 <code>Ready 待排期</code> 通知 <code>项目经理</code> 按锁调度开发。

## 9. Spec 就绪门禁（DoR for Implementation）

- [x] 上游 <code>AC-01..AC-07</code> 全部 100% 映射到第 7 节验证矩阵
- [x] 严格继承上游 5 条 <code>Out of Scope</code> 红线，未私自保留 PDF/DOCX 或硬编码 Notion ID
- [x] 技能目录契约、5 维澄清状态机、Notion 上传内嵌协议与 Markdown SVG 导出协议已定稿且经实测验证
- [x] 已获主人通过 Orca Item #6 审批定稿（Design Gate）
