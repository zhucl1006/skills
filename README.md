# Agent Skills

文档驱动的项目开发工作流、技术档案编写与标准化压测技能集合。

## 简介

这个仓库包含了一系列可以在 AI Coding Agent（如 Claude Code / Codex 等）中使用的标准 Skills，涵盖**敏捷需求与规格定义、项目文档与研发执行、源码取证技术档案编写、API / BFF / 后端服务全生命周期压测、跨项目 UI/UX 升级顾问，以及通用效率与复杂概念通俗化表达**。

核心理念：**文档先行，契约驱动，证据闭环** —— 通过人机双读的需求规格、结构化的开发计划、基于源码取证的技术档案与标准化的压测验证体系，确保从立项到交接与容量验收全程可追溯、可复现。

## 可用 Skills（共 13 个 Skills）

### 一、敏捷需求与规格三件套（AI 时代人机双读）

#### 1. epic-writer

**Epic 规划与立项专家** - 用敏捷需求前两阶段（产品愿景、用户画像、影响地图、按需精益画布/用户旅程图/用户故事地图）把模糊业务目标拆解为带指标锚定与 MVP 切片的标准 Epic，并输出候选 Story 清单与 Jira Epic 同步支持。

**使用场景：**
- 启动新产品模块、跨迭代大需求或 0→1 能力
- 用影响地图（Why-Who-How-What）砍掉伪需求，定义清晰的 Out of Scope 红线
- 切分 MVP / Release 1 / Release 2 切片，产出可交由 `user-story-writer` 细化的候选 Story 清单

**触发方式：**
- "帮我规划这个 Epic" / "用影响地图拆一下这个方向" / `$epic-writer`

---

#### 2. user-story-writer

**用户故事生成专家（AI 时代加强版）** - 通过单轮聚焦澄清、3C / INVEST 校验、Out of Scope 红线、编号化 GWT 验收标准（`AC-01..N`）与 DoR 就绪门禁，编写人机双读的高质量用户故事，并在确认后创建/更新 Jira Story（使用用户指定的项目 Key，如 `<PROJECT_KEY>`，支持关联上级 Epic）。

**使用场景：**
- 把模糊需求或 Epic 切片细化为可估算、可测试的用户故事
- 补齐异常/边界验收标准、拆分过大 Story、执行开工前 DoR 检查
- 同步创建或更新 Jira Story（支持 ADF 结构）

**触发方式：**
- "帮我写个用户故事" / "拆一下这个 Story 并补 AC" / `$user-story-writer`

---

#### 3. spec-writer

**工程可执行规格专家** - 承接确认后的 User Story，在不扩大业务范围的前提下转化为人机双读的 **Executable Spec**：补齐数据模型/校验契约、接口定义、状态机与 UI 五态矩阵、异常错误码，以及 `AC-01..N` 到自动化测试的验证矩阵。

**使用场景：**
- Story 已确认，准备交给 AI Coding Agent 或研发落地，但需要先把接口/状态/测试契约锁死
- 进入 `project-planning` 之前补齐工程边界与验收映射

**触发方式：**
- "把这个 Story 转成工程 Spec" / "补一下接口契约和 AC 测试矩阵" / `$spec-writer`

---

### 二、项目文档、技术档案与研发执行四件套

#### 4. project-docs-setup

**项目文档结构创建助手** - 通过多轮对话深入了解项目需求，分析合理性并提供最佳实践建议，或基于既有代码回补文档，生成完整的技术文档体系。

**使用时机：**
- 新项目启动，需要建立文档体系（推荐第一步）
- 现有项目缺少规范文档，需要补充完善
- 已有代码但缺少文档，需要根据代码回补文档

**触发方式：**
- "创建项目文档" / "初始化项目文档" / "根据代码生成文档"

**生成内容：**
- 📄 `docs/README.md` - 文档索引
- 📋 `docs/specs/PRD.md` - 产品需求文档
- 🏗️ `docs/specs/SAD.md` - 软件架构设计
- 📖 `docs/guides/AI-DEVELOPMENT-GUIDE.md` - AI 开发指南
- 📦 `docs/modules/*.md` - 模块文档
- 🗂️ 目录结构（`plans/`、`database/`、`api/` 等）

---

#### 5. project-planning

**项目计划产出工具** - 产出可执行的“分析 + 计划”一体化文档；支持需求不清晰时的澄清讨论，以及在需求明确或已有 `spec-writer` 产物时直接拆解 TDD 实施计划。

**使用场景：**
- **分析驱动模式**：需求不明确，需要多轮澄清与方案权衡
- **直写计划模式**：需求明确，或上游已有 `spec-writer` 产出的 Executable Spec（直接承接范围护栏、契约与 `AC → 测试验证矩阵`，**跳过重复需求澄清**）
- 为 `project-workflow` 准备可追踪状态的计划文档

**触发方式：**
- "帮我规划 XXX 功能" / "基于这份 Spec 编写实现计划" / "为 XXX 功能编写实现计划"

**输出：**
- 📝 `docs/plans/001-feature-name.md` - 开发计划（包含设计、编排、任务与状态追踪）
- 🔎 非微小工程任务的 Code Review Graph 影响分析、公共契约和验证矩阵

---

#### 6. project-workflow

**文档驱动的项目开发工作流** - 智能判断任务类型，按计划分步执行开发与验证。

**前置条件：**
- 项目已有 `docs/` 文档结构（PRD、SAD 等）或对应计划文件
- 新项目建议先使用 `project-docs-setup`，需要制定计划时使用 `project-planning`

**功能特性：**
- ✅ 执行指定的开发计划（如 "执行 plan 001"）
- ✅ TDD 驱动开发流程（RED → GREEN → REFACTOR）
- ✅ 自动代码质量检查（使用通用型 agent）
- ✅ Code Review Graph 实施前复核、修改后影响检查与失败降级
- ✅ 控制命令输出长度，并以简短摘要完成交付
- ✅ 自动更新项目文档与计划状态

**触发方式：**
- "执行 plan 001" / "继续 001-user-authentication" / "执行计划"

---

#### 7. tech-writter

**工程技术档案编写专家** - 先读源码、路由、Schema、配置与测试建立事实证据清单，融合 Diátaxis 象限分离与克制表达规范，通过单题三选一澄清锁定交付维度，按归档目标执行双模画图（Notion 模式经 `/archify finalize` 门禁产出交互式 HTML 并以 File Upload + `<embed>` 内嵌；本地 Markdown 模式免 `/archify`，直接使用原生 `mermaid` 代码块或结构化表格），支持 Notion 与本地 Markdown 双端归档。

**使用场景：**
- 输出系统与项目架构全景档案（`system_architecture`）
- 编写后端微服务与 API 接口、错误码、数据库结构与限流交接档案（`backend_api`）
- 沉淀专题设计、故障域排查或模块交接手册（`topic_handoff`），未证实细节显式记入 `Known Gaps / Assumptions`

**触发方式：**
- "帮我写一份服务技术档案" / "整理这个项目的架构与交接文档" / "输出后端 API 技术文档" / `$tech-writter`

---

### 三、性能与压测标准四件套

面向所有 API / BFF / 后端服务专案，提供从**规划接入 → 工程审查 → 报告与基线 → 失败与回退诊断**的标准化压测闭环。

#### 8. perf-test-planning

**压测规划与专案接入** - 按「要回答的问题 → 测试情境 → 负载模型 → 压测工具」固定顺序选型，核对六维数据矩阵、有效采样计算与安全前置，产出压测计划、接入信息卡与每档 `meta.yaml` 初稿。

**使用场景：**
- 新专案首次接入压测体系
- 制定 `smoke / load / stress / soak / spike / baseline` 压测计划、估算并发用户数或 RPS
- 选择 Locust / k6 / JMeter / hey / wrk 并生成兼容 `loadreport.py` 的执行命令模板

---

#### 9. perf-test-review

**压测工程与脚本审查** - 在正式施压或合并 MR/PR 前审查压测方案、脚本代码与配置文件，校验负载模型是否混用、接口契约是否完整（严禁删字段绕过）、会话/账号隔离、耗时口径与日志安全脱敏。

**使用场景：**
- 新增或修改压测场景脚本，评审压测相关 MR/PR
- 正式施压前检查是否会测偏、污染测试数据或掩盖真实缺陷

---

#### 10. perf-test-report

**标准压测报告产制与基线登记** - 使用内置 [loadreport.py](./perf-test-report/scripts/loadreport.py) 将任意工具（Locust / k6 / JMeter / 通用 CSV）原始产物转为统一的单档离线 `report.html` 与 `summary.json`，执行五级判定（`INVALID / OBSERVE / FAIL / CONDITIONAL / PASS`）、撰写合规结论并维护性能基线状态机（`unestablished / preliminary / verified / needs_retest`）。

**使用场景：**
- 压测完成后统一汇总关键指标与出报告
- 接入 CI 性能门禁（退出码 `0` / `2`）或登记版本性能基线

---

#### 11. perf-test-triage

**压测失败分析与性能回退诊断** - 按固定 7 步判读报告，区分实验无效 / 契约缺陷 / 压测端瓶颈 / 认证抖动 / 服务端容量信号，按三窗口对比法关联同时间窗服务端观测（GCP / K8s / Grafana / PubSub / 日志）并输出脱敏缺陷提单证据。

**使用场景：**
- 压测出现 HTTP 503/504/超时、GraphQL `errors` 或业务码失败
- 排查版本性能回退的真实原因，整理标准化缺陷单证据

---

### 四、通用效率 / 表达

#### 12. simple

**12 岁大白话解释器** - 用 12 岁能听懂的大白话、日常类比（附类比与现实的诚实差异点）和最多 3–4 步清晰短句，解释任何复杂概念、代码、报错或技术文档。采用显式 `/simple` 斜杠触发设计（`disable-model-invocation: true`，**0 常驻 Token 底噪**，平时不占用模型自动发现上下文）。

**使用场景：**
- `/simple <概念或问题>`：快速建立陌生技术概念或机制的准确直觉
- `/simple <代码/报错/文档段落>`：把晦涩实现、报错堆栈或官方文档逐块拆成人话
- `/simple`（不带参数）：把上一轮对话中刚讲过的复杂内容自动用 12 岁大白话重讲一遍

**触发方式：**
- 仅限显式调用：`/simple` / `/simple <内容>`（`disable-model-invocation: true`）

---

### 五、跨项目 UI/UX 升级顾问（元技能）

#### 13. uiux-upgrade-advisor

**跨项目 UI/UX 升级顾问（Meta-Skill）** - 引导完成从**实时开源 UI/UX Skills 调研 → 目标项目三维诊断 → 项目级防冲突选型 → 可执行 4 阶段升级路线**的完整闭环。将实际干活的 UI/UX 设计类 Skills 引导安装为**项目级**（`<project>/.agents/skills/`），避免不同项目的视觉规则互相污染全局上下文。

**使用场景：**
- 实时调研 GitHub 高星开源 UI/UX Agent Skills，按问题域归类与对比不同流派
- 对目标代码库执行技术栈/样式 Token、仓库规则与界面截图三维诊断，定位视觉与交互短板
- 按「1 个定调底座 + 1 个精修打磨 + 0–1 个平台/动效兜底」推荐防冲突项目级 2–3 件套组合
- 制定带具体文件路径、可复制 Kickoff Prompt 与构建/类型检查/E2E 回归门禁的 Phase 0–3 升级方案

**触发方式：**
- "调研最新的开源 UI/UX skills" / "帮我诊断这个项目的 UI/UX 并制定升级方案" / "给这个项目选一套不冲突的 UI/UX skills" / `$uiux-upgrade-advisor`

**产出与工具：**
- 🔎 [scripts/fetch_uiux_skills.py](./uiux-upgrade-advisor/scripts/fetch_uiux_skills.py) - 基于已认证 `gh api` + 并发请求的实时 GitHub 高星 Skills 调研脚本
- 🧭 项目级防冲突 Skills 组合与精确安装命令（`npx skills add ...`）
- 🗺️ Phase 0–3 分阶段升级路线与可复制执行 Prompt（不破坏既有业务逻辑与测试）

---

## 四段闭环工作流

11 个工程核心 Skills 构成从**文档与立项 → 需求与规格 → 计划与实现（含源码取证交接） → 压测与诊断**的四段闭环工作流（另配跨项目 UI/UX 升级顾问 `uiux-upgrade-advisor` 与显式 `/simple` 通用效率技能按需调用）：

```text
阶段一：文档与立项（Docs & Epic）
  project-docs-setup（建文档/回补） / epic-writer（愿景・影响地图・MVP 切片）
        ↓
阶段二：需求与可执行规格（Story & Spec）
  user-story-writer（3C/INVEST/编号 AC/DoR） → spec-writer（数据/接口契约・状态矩阵・AC 测试映射）
        ↓
阶段三：规划、研发执行与技术档案（Plan, Implement & Handoff）
  project-planning（有 Spec 时直写 TDD 计划） → project-workflow（TDD 实施・图谱门禁・文档同步） → tech-writter（源码取证档案・双模画图・双端归档）
        ↓
阶段四：压测验证与诊断闭环（Perf & Triage）
  perf-test-planning → perf-test-review → 施压执行 → perf-test-report →（异常/回退时）perf-test-triage
        └───────────────────────────────────────── 缺陷与容量结论反馈至下一轮需求/修复 ──┘
```

**常用子链路：**
- **文档与研发链路**：`project-docs-setup → project-planning → project-workflow`
- **敏捷需求到交付链路**：`epic-writer → user-story-writer → spec-writer → project-planning → project-workflow`
- **技术档案与交接链路**：`tech-writter（源码取证 → 单题澄清 → 按目标双模画图［Notion: /archify HTML | Markdown: 原生 Mermaid/表格］ → 双端归档）`
- **全生命周期压测链路**：`perf-test-planning → perf-test-review → 执行工具 → perf-test-report → perf-test-triage`

---

## Code Review Graph 集成

非微小代码修改、缺陷修复、代码审查、重构、公共契约变更或重要界面流程变更会启用 `code-review-graph`。纯文档、微小文案或不影响行为的小修正可说明理由后跳过。

**能力分工：**
- CLI 是基础路径，负责仓库注册检查、图谱状态、更新和修改后 `detect-changes`。
- MCP 是优先增强路径，实际暴露且调用成功时用于 impact-radius、affected-flow、minimal-context 和 review-context；常见工具名为 `get_impact_radius_tool`、`get_affected_flows_tool`、`get_minimal_context_tool` 和 `get_review_context_tool`，以当前环境实际暴露名称为准。
- MCP 仅有配置但未暴露、调用失败，或图谱为空/陈旧且无法刷新时，只记录一次限制并立即降级到 `rg`、真实 diff、测试、包边界、schema、配置和仓库 harness。
- 图谱用于减少全仓读取和辅助影响分析，不替代测试、CI、类型检查、安全检查或项目专属 harness。

**基础检查：**

```bash
ROOT="$(git rev-parse --show-toplevel)"
uvx code-review-graph repos
uvx code-review-graph status --repo "$ROOT"
```

仓库未注册时，skill 不会自动注册。使用准确根目录和唯一 alias 显式执行：

```bash
uvx code-review-graph register "$ROOT" --alias "<unique-project-alias>"
```

图谱陈旧时刷新；修改完成后检查实际影响：

```bash
uvx code-review-graph update --repo "$ROOT" --base HEAD --brief
uvx code-review-graph detect-changes --repo "$ROOT" --base HEAD --brief
```

`.code-review-graph/` 是本地派生数据，不应提交到版本库。

---

## 安装方法

### 从 GitHub 安装

```bash
# 安装全部 13 个 skills（推荐）
npx skills add https://github.com/zhucl1006/skills \
  --skill epic-writer --skill user-story-writer --skill spec-writer \
  --skill project-docs-setup --skill project-planning --skill project-workflow --skill tech-writter \
  --skill perf-test-planning --skill perf-test-review --skill perf-test-report --skill perf-test-triage \
  --skill simple --skill uiux-upgrade-advisor

# 按套组安装：敏捷需求与规格三件套
npx skills add https://github.com/zhucl1006/skills --skill epic-writer --skill user-story-writer --skill spec-writer

# 按套组安装：项目文档、技术档案与研发执行四件套
npx skills add https://github.com/zhucl1006/skills --skill project-docs-setup --skill project-planning --skill project-workflow --skill tech-writter

# 按套组安装：性能与压测标准四件套
npx skills add https://github.com/zhucl1006/skills --skill perf-test-planning --skill perf-test-review --skill perf-test-report --skill perf-test-triage

# 安装跨项目 UI/UX 升级顾问（推荐全局安装，用于跨项目调研与选型）
npx skills add https://github.com/zhucl1006/skills --skill uiux-upgrade-advisor

# 安装通用效率 / 表达 skill（显式 /simple 触发，0 常驻 Token 底噪）
npx skills add https://github.com/zhucl1006/skills --skill simple

# 或单独安装任意 skill（例如 tech-writter）
npx skills add https://github.com/zhucl1006/skills --skill tech-writter
```

### 本地安装

```bash
cd /path/to/this/repo

# 安装全部 13 个 skills
npx skills add . \
  --skill epic-writer --skill user-story-writer --skill spec-writer \
  --skill project-docs-setup --skill project-planning --skill project-workflow --skill tech-writter \
  --skill perf-test-planning --skill perf-test-review --skill perf-test-report --skill perf-test-triage \
  --skill simple --skill uiux-upgrade-advisor
```

### 压测报告工具依赖（`perf-test-report`）

- Python 3.10+（仅使用标准库）
- 当 `meta` 使用 YAML 格式时需安装 `PyYAML`（`pip install pyyaml`）；使用 JSON 格式（`meta.json`）无需额外依赖

```bash
# 探测原始产物中的请求名称
python3 perf-test-report/scripts/loadreport.py --format locust-html --input run.html --list-requests

# 生成标准报告与 summary.json（退出码：0=PASS/CONDITIONAL/OBSERVE，2=FAIL/INVALID）
python3 perf-test-report/scripts/loadreport.py \
  --format locust-html \
  --input run.html \
  --meta meta.yaml \
  --out reports/<场景>/<类型>/<YYYYMMDD-HHmm>
```

### UI/UX 实时调研脚本依赖（`uiux-upgrade-advisor`）

- Python 3（仅使用标准库）
- 已认证的 GitHub CLI（`gh auth login`，用于并发查询 GitHub API，避免匿名 403 限流）

```bash
# 查询基线仓库 + 发现高星新秀
python3 uiux-upgrade-advisor/scripts/fetch_uiux_skills.py --search

# 按关键词定向检索（跳过基线查询）
python3 uiux-upgrade-advisor/scripts/fetch_uiux_skills.py --no-baseline --query "ui ux skill" --min-stars 100 --limit 5
```

---

## 使用方法

### 新项目 / 敏捷需求到执行

```bash
# 1. 创建或回补项目文档
/project-docs-setup

# 2. 规划 Epic、编写 User Story 与工程可执行 Spec
/epic-writer
/user-story-writer
/spec-writer

# 3. 制定开发计划（有 Spec 时直接走直写计划模式）
/project-planning

# 4. 执行开发任务
/project-workflow
# 或说："执行 plan 001"
```

### 技术档案编写与双端归档

```bash
# 基于源码梳理系统架构、后端 API 或专题交接档案（按目标双模画图：Notion 用 /archify，Markdown 用原生 Mermaid/表格）
/tech-writter
# 或说："帮我写一份服务技术档案"
```

### 性能压测闭环

```bash
# 1. 规划与专案接入（产出计划 + meta.yaml 初稿）
/perf-test-planning

# 2. 压测脚本与 MR 工程审查
/perf-test-review

# 3. 生成标准报告与五级判定
/perf-test-report

# 4. 异常与性能回退 7 步诊断
/perf-test-triage
```

### 通用效率 / 表达（显式触发，0 常驻底噪）

```bash
# 解释复杂概念、代码/报错/文档段落，或不带参数把上一轮复杂内容重讲一遍
/simple 什么是零拷贝（Zero-Copy）？
/simple <粘贴报错信息、代码片段或技术文档段落>
/simple
```

### 跨项目 UI/UX 升级顾问

```bash
# 调研最新开源 UI/UX Skills、诊断目标项目并产出防冲突项目级选型与 4 阶段升级路线
/uiux-upgrade-advisor
# 或说："帮我诊断这个项目的 UI/UX，推荐一套项目级 skills 并制定升级计划"
```

---

## 目录结构

```text
skills/
├── README.md                                  # 本文件
├── package.json                               # npm 包配置
├── .gitignore                                 # Git 忽略文件
├── docs/
│   └── plans/                                 # 历史演进计划记录
├── epic-writer/                               # 1. Epic 规划与立项 skill
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── references/
│       ├── discovery-tools.md
│       └── epic-template.md
├── user-story-writer/                         # 2. 用户故事与 Jira 下达 skill
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── references/
│       ├── acceptance-criteria.md
│       ├── jira-adf.md
│       ├── jira-execution.md
│       └── story-patterns.md
├── spec-writer/                               # 3. 工程可执行规格 skill
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── references/
│       └── spec-template.md
├── project-docs-setup/                        # 4. 项目文档创建与回补 skill
│   ├── SKILL.md
│   └── docs-templates/
│       ├── AI-DEVELOPMENT-GUIDE-template.md
│       ├── PRD-template.md
│       ├── README-template.md
│       ├── SAD-template.md
│       └── module-template.md
├── project-planning/                          # 5. 项目分析与开发计划 skill
│   ├── SKILL.md
│   └── plan-templates/
│       └── combined-plan-template.md
├── project-workflow/                          # 6. 文档驱动研发执行 skill
│   └── SKILL.md
├── tech-writter/                              # 7. 源码取证技术档案编写 skill
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── references/
│       ├── api_doc_spec.md
│       ├── archive_contracts.md
│       └── doc_archetypes.md
├── perf-test-planning/                        # 8. 压测规划与专案接入 skill
│   ├── SKILL.md
│   ├── references/
│   │   ├── data-matrix-and-onboarding.md
│   │   └── load-models-and-tools.md
│   └── resources/
│       └── onboarding-card.template.md
├── perf-test-review/                          # 9. 压测工程与脚本审查 skill
│   ├── SKILL.md
│   └── references/
│       ├── contract-and-session-rules.md
│       └── observability-and-security.md
├── perf-test-report/                          # 10. 标准压测报告与基线登记 skill
│   ├── SKILL.md
│   ├── references/
│   │   ├── baseline-lifecycle.md
│   │   └── metrics-and-verdict-spec.md
│   ├── resources/
│   │   ├── baseline-registry.template.json
│   │   └── meta.template.yaml
│   └── scripts/
│       └── loadreport.py
├── perf-test-triage/                          # 11. 压测失败与回退诊断 skill
│   ├── SKILL.md
│   └── references/
│       ├── bug-report-evidence.template.md
│       ├── failure-classification-and-tracing.md
│       └── server-observability-guide.md
├── simple/                                    # 12. 12 岁大白话解释器（显式 /simple 触发）
│   └── SKILL.md
└── uiux-upgrade-advisor/                      # 13. 跨项目 UI/UX 升级顾问元技能
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/
    │   ├── skill-matrix.md
    │   └── upgrade-playbook.md
    └── scripts/
        └── fetch_uiux_skills.py
```

---

## 核心特性

### 📋 完整的文档、技术档案与规格体系
- 产品需求文档（PRD）、软件架构设计（SAD）、AI 开发指南与模块文档
- 人机双读 Epic Brief、用户故事（`AC-01..N` / DoR）与 Executable Spec（数据/接口契约 + AC 验证矩阵）
- 基于源码取证的技术档案（`tech-writter`）：Diátaxis 象限分离 + 按归档目标双模画图（Notion 用 `/archify` HTML / Markdown 免 `/archify` 原生 Mermaid） + 双端归档

### 🤖 智能开发工作流
- 四段闭环工作流：文档立项 → 故事与规格 → 计划与实施 → 压测与诊断
- 已有 Executable Spec 时，`project-planning` 自动走直写计划路径，避免重复需求澄清
- TDD 驱动开发与自动化代码质量审查（BLOCKER/MAJOR/MINOR 分级）

### 📊 标准化压测与证据体系
- **工具无关，口径统一**：覆盖 Locust / k6 / JMeter / hey / wrk，统一由 `loadreport.py` 计算指标
- **先验有效性，再看数字**：以目标业务请求为主体（禁用 `Aggregated` 替代），严格按五级顺序判定
- **证据驱动，严守边界**：契约完整保护、同时间窗服务端观测关联、全链路凭据脱敏

---

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT
