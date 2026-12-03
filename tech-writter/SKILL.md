---
name: tech-writter
description: "Code-evidenced technical documentation and architecture dossier writer. Combines source-first verification, Diátaxis quadrant separation, restrained unslop prose, sequential one-question clarification, target-routed dual-mode diagramming (/archify finalize HTML for Notion; native Mermaid or structured tables without /archify for Markdown), and Notion or Markdown archiving. Use when: (1) writing system architecture dossiers, (2) writing backend API and service documentation, (3) creating module/topic handoff docs, (4) user mentions 'tech doc', 'API doc', 'backend doc', 'service doc', 'technical documentation', 'architecture doc', 'handoff doc', '技术文档', '技术档案', '架构文档', '交接文档', or '技術文檔'."
---

# Tech Writter - 工程技术档案编写

基于源码取证、Diátaxis 象限分离与克制表达规范撰写可交付的技术档案；按归档目标执行双模画图（Notion 模式通过 `/archify` `finalize` 门禁产出可交互 HTML 并内嵌，本地 Markdown 模式免 `/archify` 直接使用语法合规的原生 `mermaid` 代码块或结构化表格），完成 Notion 或本地 Markdown 归档。

## 核心原则

1. **源码取证先于撰稿**：动手前必须先读源码、路由、Schema、数据模型、配置、测试与既有文档，建立事实证据清单。
2. **零虚构与显式缺口**：绝不编造端点、字段、状态流转、权限规则、错误码或表结构；未证实的细节统一写入 `Known Gaps / Assumptions`，标注核查范围与待确认项。
3. **Diátaxis 象限分离**：同一子章节只写一种模式（Explanation 讲原因与权衡、Reference 给干练契约表、How-to 给可执行步骤），不在同一段落混写，详细骨架见 [references/doc_archetypes.md](./references/doc_archetypes.md)。
4. **克制表达（`unslop`）**：使用真实符号名、路径与实测数值，短句主动语态；删除 AI 套话、空泛修辞、装饰性 emoji 与长破折号。
5. **交付选项不可静默猜测**：文档范围、深度、归档目标、语言及条件维度（Notion 目标位置、图表密度）未通过强信号锁定时，必须先执行单题澄清流程。

---

## 执行状态机

按以下状态严格推进，不可跳步或越界：

```text
INIT → EVIDENCE_GATHERING ──(全维度 LOCKED 且非 text_first)──────────────────────────┐
                │                                                                   ▼
                ├──(存在 UNKNOWN 维度)──→ CLARIFYING ──(全维度 LOCKED 且非 text_first)→ DIAGRAMMING (notion: /archify HTML | markdown: 免 /archify 原生 Mermaid/表格) → AUTHORING → ARCHIVING → COMPLETED
                │                              │                                                                                                                         ▲
                │                              └──(text_first: 免出图)────────────────────────────────────────────────────────────────────────────────────────────────────┤
                └──(全维度 LOCKED 且 text_first: 免出图)──────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

任意阶段（EVIDENCE_GATHERING / CLARIFYING / DIAGRAMMING / AUTHORING / ARCHIVING）发生不可恢复异常 ──→ BLOCKED_WITH_ERROR
```

1. **`INIT`**：识别用户请求，初始化 5+1 维 `DeliveryConfig`（未知项置为 `UNKNOWN`）。
2. **`EVIDENCE_GATHERING`**：只读检索目标仓库源码、路由、Schema、配置、测试与项目文档规则（如 `AGENTS.md` / `README.md`），形成证据索引与可锁定信号清单；若仓库不可读或源码缺失则直接转 `BLOCKED_WITH_ERROR`。
3. **`CLARIFYING`**：若 `DeliveryConfig` 仍有必需项为 `UNKNOWN`，按固定优先级逐题澄清；若全部必需维度均已 `LOCKED`，直接跳过本阶段（按 `diagram_density` 进入 `DIAGRAMMING` 或直达 `AUTHORING`）。
4. **`DIAGRAMMING`**：当 `diagram_density == "text_first"` 时跳过本阶段直接进入 `AUTHORING`；当 `diagram_density != "text_first"` 时按已锁定的 `archive_target` 双模分流：`archive_target == "notion"` 调用 `/archify` 通过 `finalize` 校验门禁生成独立可交互 HTML（不使用裸 Mermaid），`archive_target == "markdown"` **不使用 `/archify`**，规划并编写语法合规、节点标签加引号防错的原生 `mermaid` 代码块（或结构化 Markdown 表格）随正文内嵌。
5. **`AUTHORING`**：按 [references/doc_archetypes.md](./references/doc_archetypes.md) 与 [references/api_doc_spec.md](./references/api_doc_spec.md) 撰稿（Markdown 模式且非 `text_first` 时直接合入原生 `mermaid` 代码块或结构化表格），核对源码引用与 `unslop` 表达规范。
6. **`ARCHIVING`**：根据 `archive_target` 执行模式 A（Notion）或模式 B（Markdown）归档（详见 [references/archive_contracts.md](./references/archive_contracts.md)）。
7. **`COMPLETED` / `BLOCKED_WITH_ERROR`**：归档验证通过后交付结果摘要与路径/链接；任意阶段（含 `EVIDENCE_GATHERING`）发生不可恢复异常、权限阻塞或门禁超限失败时立即转入 `BLOCKED_WITH_ERROR` 并报告阻塞详情。

---

## `DeliveryConfig` 与澄清协议（`CLARIFYING`）

### 1. 交付配置维度（5 维 + 条件维度）

| 维度 | 取值枚举 | 锁定条件 |
| --- | --- | --- |
| `scope` | `system_architecture \| backend_api \| topic_handoff` | **必填**：未明确时必问 |
| `depth` | `full_handoff \| standard \| quick_overview` | **必填**：未明确时必问 |
| `archive_target` | `notion \| markdown` | **必填**：未明确时必问 |
| `notion_destination` | `page_or_db_url \| private_draft_confirmed` | **条件必填**：当 `archive_target == "notion"` 且未同步锁定草稿模式时必问 |
| `language` | `repo_convention \| zh-TW \| zh-CN \| en` | **必填**：仓库规则唯一锁定时自动置 `LOCKED`，否则必问 |
| `diagram_density` | `key_flows \| comprehensive \| text_first` | **条件必填**：当 `scope` 涉及架构、内部逻辑、数据流或交接说明且未明确表态时必问 |

### 2. 强信号锁定 vs 弱信号不推断

仅以下情况视为**已锁定（`LOCKED`）**：
- 用户在请求中明确写出具体取值；
- 仓库/团队规范文件硬性规定且无其他可选空间（如 `AGENTS.md` 硬性规定文档语言，则 `language` 自动 `LOCKED`）；
- 代码形态或既有交付链路唯一固定答案（例如仓库明确配置了唯一输出契约）。

以下**弱信号一律不算锁定**，对应维度必须保持 `UNKNOWN`：
- 仅提供服务名或模块名（如「写 `orders-service` 手册」不等于锁定 `scope` 或 `depth`）；
- 泛化词（如「技术文档」「技术档案」「完整一点」不等于锁定 `full_handoff`）；
- 仅给出输出目录或文件名（未明确格式或归档目标时）；
- 本技能对某一选项的 `Recommended` 倾向，或 Agent 对「通常做法」的猜测。

### 3. `CLARIFYING` 提问优先级与输出硬性门禁

存在 `UNKNOWN` 必需项时，严格按以下优先级顺序逐题询问（已 `LOCKED` 项自动跳过）：

`scope → depth → archive_target → notion_destination → language → diagram_density`

每次提问**严格遵守**：
- 每次只问 **1 个** 尚未锁定的问题，问完立即等待用户回答。
- 每条回复**最多且仅允许**包含以下三部分：
  1. **最多 1 行**刚锁定项的简短确认（首题无确认行）；
  2. **1 个**待回答问题；
  3. **恰好 3 个**互斥选项（编号 `1.`-`3.`），其中**恰好 1 项**标注 `Recommended: <一句话理由>`，文案须结合当前项目上下文改写。
- 若用户用自由文字清晰回答（即使未选编号），直接采纳并锁定，不得重复追问。
- 禁止在同一条消息中重贴已锁定摘要、追问下一题或提前输出正文。

### 4. 问题参考模板（按需改写）

- **`scope`**：
  1. `系统与项目架构档案 (Recommended: 当前需求聚焦跨模块边界与链路交接，全景架构最不易遗漏核心上下文)`
  2. `后端服务与 API 档案`
  3. `专题交接或专项手册`
- **`depth`**：
  1. `完整交接版 (Recommended: 补齐完整契约、边界异常与验证入口，适合评审与交接)`
  2. `标准说明版`
  3. `快速概览版`
- **`archive_target`**：
  1. `本地 Markdown 归档至仓库文档目录（免 /archify，内嵌原生 Mermaid 或表格） (Recommended: 与代码同仓版本化管理，支持离线评审)`
  2. `Notion 指定页面或数据库归档（/archify HTML + File Upload <embed>）`
  3. `Notion 工作区私人草稿归档（creation_mode: draft，确认后再移入正式页）`
  （若用户选择第 3 项，同步锁定 `archive_target = "notion"` 与 `notion_destination = "private_draft_confirmed"`，跳过后续 `notion_destination` 追问。）
- **`notion_destination`**（仅当 `archive_target == "notion"` 且 `notion_destination == "UNKNOWN"` 时询问）：
  1. `指定已有父页面或数据库 URL/ID (Recommended: 直接归档到团队既有知识目录，结构可追溯)`
  2. `先创建私人草稿页（creation_mode: draft），确认后再移入正式目录`
  3. `由我先按关键字检索工作区页面供您挑定`
- **`language`**：
  1. `遵循当前仓库文档语言惯例 (Recommended: 与项目既有文档和团队评审语言保持一致)`
  2. `简体中文`
  3. `English（需繁體中文时可直接回复说明）`
- **`diagram_density`**：
  1. `关键流程与主架构图即可 (Recommended: 兼顾主路径可读性与维护成本，避免过度堆图)`
  2. `全景详图版（覆盖架构、状态机与 ERD）`
  3. `纯文字契约与说明（text_first：不出图，跳过 DIAGRAMMING 直接进入 AUTHORING）`

---

## 按归档目标双模画图（`DIAGRAMMING`）

**跳过条件**：当 `diagram_density == "text_first"` 时，不生成任何图表，跳过本阶段直接进入 `AUTHORING`。

**通用禁令**：严禁手写依赖外部 CDN 脚本的静态网页模板或使用 PDF/DOCX 转换脚本。

当 `diagram_density != "text_first"` 时，严格按 `archive_target` 执行双模分流：

### 分支 A：`archive_target == "notion"`（`/archify` `finalize` 强制门禁）

- **模式禁令**：Notion 模式**不使用裸 Mermaid**（严禁在 Notion 正文中写入 `mermaid` 代码块），所有图表必须走 `/archify` 生成独立可交互 HTML 并上传内嵌。
- **执行流程**：
  1. 按主题选择 `/archify` 图表类型（`architecture`、`workflow`、`sequence`、`dataflow`、`lifecycle`、`erd`、`class`、`tree`、`timeline`、`waterfall`），先阅读 `<archify-skill-dir>/schemas/<type>.schema.json` 与对应 showcase 示例，再基于源码事实编写 `candidate.json`（临时工作目录建议放在项目外或受控工作目录，不污染最终交付树）。
  2. 执行 `finalize` 门禁命令：
     ```bash
     node <archify-skill-dir>/bin/archify.mjs finalize <type> <candidate.json> <output.html> --quality showcase --json
     ```
     - 涉及仓库源码取证的图表，追加 `--repo-root <repo-root>` 校验源码行号引用。
     - 超大型全库 ERD（如表数量多、字段密集）首轮可使用 `--quality standard`，随后按需升级。
  3. **通过标准（必须同时满足）**：
     - 命令退出码为 `0`；
     - JSON 回执中 `status === "pass"`；
     - `gates.validate`、`gates.deliver`、`gates.check`、`gates["browser-check"]` 全部为 `"pass"`。
  4. **失败修复上限**：
     - 任一门禁未通过时，根据 stdout 诊断或 `evidence.summaryReceipt` 定向修改 `candidate.json` 相关节点/路由，重跑完整 `finalize`（若同路径已有浏览器证据，追加 `--out-dir <folder>/review-<n>`）。
     - 每个持久问题最多执行 **2 轮修复**；2 轮后仍未通过则立即转入 `BLOCKED_WITH_ERROR` 汇报具体诊断码与受阻阶段，**严禁在 Notion 模式下静默降级为裸 Mermaid 或文本块绘图**。

### 分支 B：`archive_target == "markdown"`（免 `/archify`，原生 Mermaid / 结构化表格直出）

- **免 `/archify` 约束**：本地 Markdown 归档**不使用 `/archify`**（不创建 `candidate.json`，不运行 `finalize` 或任何图片导出脚本，不产出独立 `.html` 图表文件）。
- **执行流程**：
  1. 按已锁定的 `scope` 与 `diagram_density` 规划图表清单，直接使用原生 ```` ```mermaid ```` 代码块（支持 `flowchart TD` / `flowchart LR`、`sequenceDiagram`、`stateDiagram-v2`、`erDiagram`、`classDiagram`）或结构化 Markdown 管线表表达架构、时序、状态机与数据模型。
  2. **Mermaid 语法防错检查**：
     - 凡包含圆括号 `()`、方括号 `[]`、花括号 `{}`、斜杠 `/`、冒号 `:` 或空格等特殊字符的节点标签，必须使用双引号包裹（例如 `gw["API Gateway (v2)"]`），禁止裸写未加引号的特殊字符标签；
     - 禁止在节点标签或连线文案中混入 HTML 标签；
     - 时间线、路线图或矩阵对比优先使用 `flowchart LR` / `flowchart TD` 或结构化 Markdown 表格。
  3. 在 `AUTHORING` 阶段将校验无误的 `mermaid` 代码块（或结构化表格）直接写入 `.md` 文档对应章节，并在紧邻下方附上简明读图路径与文字结论。

---

## 双端归档调度（`ARCHIVING`）

归档执行细节、字段契约与异常处置矩阵全部以 [references/archive_contracts.md](./references/archive_contracts.md) 为准：

- **模式 A（`archive_target == "notion"`）**：
  - 前置检查 Notion MCP 可用性并读取 `notion://docs/notion-flavored-markdown-spec`；
  - 用 `notion-fetch` 获取用户指定目标页或数据库 `collection://` Schema（严禁硬编码页面/数据库 ID），当 `notion_destination == "private_draft_confirmed"` 时使用 `creation_mode: "draft"`；
  - 当 `diagram_density != "text_first"` 时，将 `/archify finalize` 产出的独立可交互 HTML 通过 `notion-create-file-upload`（省略 `content_type`）上传至 `upload_url`（单次 <= 20 MiB，校验 `status: "uploaded"`），并以独立段落 `<embed source="file-upload://<file_upload_id>" />` 嵌入正文（Notion 模式不使用裸 Mermaid）；
  - 严格遵守 Notion-flavored Markdown 约束（四反引号外层围栏、管线表转义 `\|`、禁用非受支持 HTML 标签）。
- **模式 B（`archive_target == "markdown"`）**：
  - 不使用 `/archify`，直接将正文 `.md` 落盘至用户指定路径或仓库约定目录（若目标 `.md` 已存在且用户未明确指示覆盖，先向用户确认）；
  - 当 `diagram_density != "text_first"` 时，确认正文中的原生 `mermaid` 代码块（或结构化 Markdown 表格）围栏闭合、节点标签已按规范加双引号防错，且每处图表紧邻下方均配有读图路径与一句话核心结论。

---

## 参考文档导航

- **档案骨架、Diátaxis 约束与写作自检**：[references/doc_archetypes.md](./references/doc_archetypes.md)
- **API 端点、参数表、错误码与变更记录规范**：[references/api_doc_spec.md](./references/api_doc_spec.md)
- **Notion / Markdown 双端归档契约与异常处置矩阵**：[references/archive_contracts.md](./references/archive_contracts.md)
