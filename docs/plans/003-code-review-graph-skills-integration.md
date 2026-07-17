# Code Review Graph Skills 集成分析与实施计划

> **给 Codex：** 计划获批后，使用 `project-workflow` 按任务顺序执行；保留现有 dirty worktree，不覆盖用户未提交修改。

**Plan ID：** `003-code-review-graph-skills-integration`  
**创建时间：** 2026-07-17  
**最后更新：** 2026-07-17  
**当前状态：** 已完成  
**负责人：** Codex  
**目标：** 将 `code-review-graph` 以 CLI 基线、MCP 优先增强、不可用立即降级的方式接入现有四个项目 skill，并把影响分析、风险与验证证据沉淀到计划和执行流程。  
**架构摘要：** 不新增独立图谱 skill，也不在多个 skill 中复制完整七步规则。`project-planning` 负责修改前的仓库确认、图谱预检和影响分析产出；`project-workflow` 负责实施前复核、修改后 `detect-changes` 与工程门禁；`project-docs-setup` 仅在代码回补模式按需使用图谱；`project-refine` 只标记下游分析要求。  
**技术栈：** Markdown Agent Skills、Codex MCP、`uvx code-review-graph` CLI、Git、ripgrep

---

## 0. 状态管理

### 0.1 整体进度

- [x] 阶段 A：需求分析完成
- [x] 阶段 B：实施计划完成
- [x] 阶段 C：开发与自测完成
- [x] 阶段 D：集成验证完成
- [x] 阶段 E：文档与交付完成

**完成度：** 5/5（100%）

### 0.2 任务状态总览

| 任务ID | 任务名称 | 执行模式 | 并行组 | 依赖任务 | 状态 | 负责人 | 开始时间 | 完成时间 | 阻塞原因 | 验证证据 |
|---|---|---|---|---|---|---|---|---|---|---|
| T01 | 接入 project-planning 与计划模板 | 串行 | - | 无 | 已完成 | Codex | 2026-07-17 | 2026-07-17 | 无 | planning 预检与模板影响矩阵检查通过 |
| T02 | 接入 project-workflow 实施门禁 | 串行 | - | T01 | 已完成 | Codex | 2026-07-17 | 2026-07-17 | 无 | 前置复核、detect-changes 与降级规则检查通过 |
| T03 | 条件增强 project-docs-setup | 串行 | - | T02 | 已完成 | Codex | 2026-07-17 | 2026-07-17 | 无 | 模式 B 条件规则检查通过 |
| T04 | 为 project-refine 增加下游标记 | 串行 | - | T03 | 已完成 | Codex | 2026-07-17 | 2026-07-17 | 无 | 下游分析标记检查通过 |
| T05 | 更新 README 与派生数据忽略规则 | 串行 | - | T04 | 已完成 | Codex | 2026-07-17 | 2026-07-17 | 无 | README 规则检查与 git check-ignore 通过 |
| T06 | 执行一致性和工作流验证 | 合并门禁 | - | T05 | 已完成 | Codex | 2026-07-17 | 2026-07-17 | 无 | diff、结构、打包、忽略规则和修改后分析已验证 |

**状态定义：** 待开始 / 进行中 / 阻塞 / 已完成 / 已取消  
**更新规则：** 任务状态变化时同步更新本表和执行记录。

### 0.3 执行记录

| 时间 | 任务ID | 变更 | 操作人 | 备注 |
|---|---|---|---|---|
| 2026-07-17 | INIT | 初始化计划 | Codex | 完成 CLI/MCP 状态检查、skill 调用链分析和降级影响分析 |
| 2026-07-17 | T01 | 开始实施 | Codex | 用户批准 plan 003；确认当前仓库图谱仍为空，按降级路径实施 |
| 2026-07-17 | T01 | 完成 planning 集成 | Codex | 增加 Step 0.5 和模板 Code Review Graph 影响分析章节，规则搜索通过 |
| 2026-07-17 | T02 | 开始 workflow 集成 | Codex | 基于当前未提交版本增量增加前后门禁 |
| 2026-07-17 | T02 | 完成 workflow 集成 | Codex | 增加实施前复核、修改后 detect-changes、审查输入收敛和异常降级 |
| 2026-07-17 | T03 | 完成 docs-setup 集成 | Codex | 仅模式 B 条件使用图谱，失败不阻塞代码回补文档 |
| 2026-07-17 | T04 | 完成 refine 集成 | Codex | 仅标记 planning 的图谱需求，不在 refine 执行图谱 |
| 2026-07-17 | T05 | 开始文档同步 | Codex | 更新 README 和根级忽略规则 |
| 2026-07-17 | T05 | 完成文档同步 | Codex | README 增加分工、命令和降级规则；根级忽略规则命中图谱数据库 |
| 2026-07-17 | T06 | 开始合并验证 | Codex | 执行修改后分析、格式、职责和工作树保护检查 |
| 2026-07-17 | T06 | 完成合并验证 | Codex | `git diff --check`、Markdown 结构、frontmatter、MCP 工具名、`npm pack --dry-run` 和忽略检查通过；空图风险结论不采信 |

---

## 1. 需求分析

### 1.1 需求摘要

**业务背景：**
- 当前四个 skill 已覆盖规格收敛、项目文档、计划和实施，但缺少一致的代码图谱门禁。
- 用户关注减少全仓搜索和 token 使用，并希望修改前快速定位关联模块、公共契约、调用链、受影响流程与测试。
- 用户已确认采用 `code-review-graph`，并接受 CLI 不依赖 MCP；MCP 可用时用于更细粒度查询。

**核心目标：**
- 非微小工程任务在计划和实施前确认准确仓库根目录与图谱状态。
- CLI 始终可作为基础路径；MCP 实际暴露且调用成功时优先用于 impact/context/flow 查询。
- 图谱结论进入计划文件，修改后执行 `detect-changes`，再运行测试和仓库门禁。
- 图谱不可用时只记录一次限制，立即降级，不让工具故障阻塞开发。

**范围内（In Scope）：**
- [x] 修改 `project-planning/SKILL.md`，增加图谱预检、影响分析和降级契约。
- [x] 修改计划模板，增加图谱证据、影响模块、公共契约、持久化/配置、风险和验证矩阵。
- [x] 修改 `project-workflow/SKILL.md`，增加实施前复核和修改后检查。
- [x] 条件增强 `project-docs-setup` 的代码回补模式。
- [x] 为 `project-refine` 增加需要下游图谱分析的规格标记。
- [x] 更新 README，并确保 `.code-review-graph/` 不可提交。

**范围外（Out of Scope）：**
- [ ] 不修改 `~/.codex/config.toml`、`hooks.json` 或 MCP 服务配置。
- [ ] 不自动注册、注销或更新其他仓库。
- [ ] 不引入 CodeGraph 或 Graphify，避免维护重复图谱。
- [ ] 不同步覆盖 `~/.agents/skills/` 中已安装的副本。
- [ ] 不修改既有 plan 001/002 的业务内容。

### 1.2 当前 Code Review Graph 状态

| 检查项 | 当前结果 | 计划处理 |
|---|---|---|
| 仓库根目录 | `/Users/zhuchunlei/work/02_mycode/project-skills` | 所有 CLI/MCP 查询必须绑定此路径 |
| MCP 配置 | 用户配置中存在，但本会话未暴露对应工具 | 实施时先检查实际工具暴露，不能仅凭配置存在判定可用 |
| CLI | `/Users/zhuchunlei/.local/bin/uvx` 可用 | 文档示例仍使用 `uvx`；运行环境 PATH 异常时允许使用已验证绝对路径 |
| 仓库注册 | 未注册 | 不阻塞 skill 文档修改；必须向用户提供显式注册命令 |
| 图谱内容 | 0 nodes / 0 files，不能用于影响判断 | 本计划采用 `rg`、调用链和模板交叉检查降级 |
| 工作树 | README、plan 002、project-workflow 已有用户修改 | 实施时保留并基于当前内容增量修改 |

**显式注册命令：**

```bash
ROOT="$(git rev-parse --show-toplevel)"
uvx code-review-graph register "$ROOT" --alias "project-skills"
```

注册属于用户显式操作，本计划不得自动执行。

### 1.3 影响范围分析

| 模块/文件 | 影响级别 | 预期变化 | 公共契约影响 |
|---|---|---|---|
| `project-planning/SKILL.md` | 高 | 新增计划前图谱预检和影响分析要求 | 改变所有非微小计划的必填步骤 |
| `project-planning/plan-templates/combined-plan-template.md` | 高 | 新增 Code Review Graph 证据与验证矩阵 | 改变新计划文档 schema |
| `project-workflow/SKILL.md` | 高 | 新增实施前/后门禁与降级路径 | 改变已有计划的执行顺序和完成定义 |
| `project-docs-setup/SKILL.md` | 中 | 仅模式 B 使用图谱收敛代码阅读范围 | 改变代码回补文档的分析入口，不影响新项目模式 |
| `project-refine/SKILL.md` | 低 | 增加下游影响分析标记 | 不执行图谱，不改变 refine 的规格职责 |
| `README.md` | 中 | 说明图谱能力、边界和安装前置 | 影响用户对 skill 集合的使用预期 |
| `.gitignore` | 低 | 增加 `.code-review-graph/` | 防止本地派生数据库进入版本控制 |

**持久化影响：**
- 仅 `.code-review-graph/` 本地派生数据库；不得作为项目源文件或提交内容。
- 不修改业务数据库、schema 或远端数据。

**配置影响：**
- 不修改 Codex MCP 配置。
- skill 必须区分“已配置”“已暴露”“调用成功”，只有实际可调用时才能依赖 MCP 结果。

### 1.4 验收标准（AC）

| AC-ID | 可测试条目 | 验证方式 | 对应验证 | 状态 |
|---|---|---|---|---|
| AC-01 | planning 在非微小任务中先解析准确仓库根目录并检查 CLI/MCP 可用性 | 自动 + 人工 | `rg` 检查步骤和命令 | 已验证 |
| AC-02 | planning 模板包含受影响模块、公共契约、持久化/配置影响、风险和验证矩阵 | 自动 | 模板字段检查 | 已验证 |
| AC-03 | workflow 在实施前复核图谱状态，在修改后执行 `detect-changes` | 自动 | `rg` 检查 Phase 和命令 | 已验证 |
| AC-04 | MCP 可用时优先使用，未暴露或调用失败时立即回退 CLI/源码分析 | 人工 | 审查分支逻辑 | 已验证 |
| AC-05 | 未注册时不静默注册，并输出准确注册命令 | 自动 | 搜索 register 命令和禁止规则 | 已验证 |
| AC-06 | docs-setup 只在代码回补模式启用，refine 不越阶段执行图谱 | 人工 | 审查两个 skill 的职责边界 | 已验证 |
| AC-07 | `.code-review-graph/` 被根级 `.gitignore` 忽略 | 自动 | `git check-ignore -v` | 已验证 |
| AC-08 | 图谱不能替代测试、CI、类型检查、安全检查和项目 harness | 自动 | 全仓规则搜索 | 已验证 |
| AC-09 | README、skill 和模板术语一致，无 CodeGraph/Graphify 混用 | 自动 | `rg` 一致性检查 | 已验证 |
| AC-10 | 所有 Markdown 变更通过基础格式检查 | 自动 | `git diff --check` | 已验证 |

### 1.5 风险与应对

| 风险ID | 风险描述 | 影响 | 概率 | 是否阻塞开发 | 前置处理任务 | 应对策略 | 责任人 |
|---|---|---|---|---|---|---|---|
| R-01 | 把“配置存在”误判为 MCP 可用 | 高 | 中 | 是 | T01 | 必须以工具实际暴露和成功调用为准 | Codex |
| R-02 | 在多个 skill 复制完整规则导致漂移 | 高 | 中 | 是 | T01 | planning/workflow 各保留职责内规则，其他 skill 仅引用边界 | Codex |
| R-03 | 空图或陈旧图产生虚假低风险结论 | 高 | 中 | 是 | T01/T02 | 检查 status；0 files、落后 HEAD 或无法更新时不采用结论 | Codex |
| R-04 | 图谱查询阻塞正常工作流 | 中 | 中 | 否 | T01/T02 | 限制一次失败记录，立即走 `rg`、测试、schema、包边界和 harness | Codex |
| R-05 | 覆盖当前 README/project-workflow 未提交修改 | 高 | 中 | 是 | T02/T05 | 基于工作树当前版本做最小补丁，不回滚或重写已有段落 | Codex |
| R-06 | 所有微小任务都被迫构建图谱 | 中 | 中 | 否 | T01 | 明确仅非微小修改、缺陷、审查、重构、契约和重要 UI 流程触发 | Codex |
| R-07 | token savings 数字被当作质量或安全保证 | 中 | 中 | 否 | T06 | 只作为上下文观测指标，必须用源码和测试交叉验证 | Codex |

### 1.6 方案对比与选型结论

**方案 A（采用）：分层接入现有 skill**
- 优点：职责清晰、改动最小、与现有文档驱动流程一致。
- 缺点：planning 和 workflow 仍需分别维护少量互补规则。

**方案 B：新增独立 `code-review-graph-workflow` skill**
- 优点：规则集中。
- 缺点：现有 skill 不一定自动触发它，增加安装和路由复杂度。

**方案 C：把完整规则复制到所有 skill**
- 优点：单个 skill 自包含。
- 缺点：重复严重、容易版本漂移，违反 DRY。

**最终选型：** 方案 A。  
**选型理由：** 图谱是工程流程的横切能力，但实际责任分别落在 planning 和 implementation；其余 skill 只需要条件性标记，不值得新增独立路由层。

---

## 2. 实施计划

### 2.1 执行编排策略

#### Subagent 适用性判断

**是否建议使用 subagent：** 否。  
**判断依据：** 四个 skill 与 README 使用同一套术语和阶段边界，且 `project-workflow/SKILL.md`、README 已有用户修改；由单一执行者串行修改更容易保持一致并避免覆盖。

#### 串行执行图

| 执行组 | 任务 | 模式 | 前置条件 | 合并点 | 完成后进入 |
|---|---|---|---|---|---|
| G0 | T01 | 串行 | 计划获批 | - | T02 |
| G1 | T02 | 串行 | T01 完成 | - | T03 |
| G2 | T03、T04 | 串行 | 前一任务完成 | - | T05 |
| G3 | T05 | 串行 | skill 规则稳定 | - | T06 |
| G4 | T06 | 合并门禁 | 全部文件修改完成 | Gate-4 | 交付 |

#### 阶段门禁

| Gate | 阶段 | 进入条件 | 通过条件 | 未通过处理 |
|---|---|---|---|---|
| Gate-1 | 开发启动 | 用户批准本计划 | 写入边界和 dirty worktree 已确认 | 停止实施 |
| Gate-2 | planning/workflow 集成 | T01/T02 完成 | CLI/MCP/降级职责无冲突 | 修正规则后继续 |
| Gate-3 | 文档同步 | 四个 skill 完成 | README 术语与行为一致 | 返回对应 skill 修复 |
| Gate-4 | 交付 | 所有 AC 已检查 | `git diff --check`、规则搜索、忽略检查通过 | 保持计划进行中并记录问题 |

#### 文件与模块写入边界

| 范围类型 | 路径/模块 | 适用任务 | 说明 |
|---|---|---|---|
| 允许修改 | `project-planning/SKILL.md` | T01 | planning 图谱预检与产出契约 |
| 允许修改 | `project-planning/plan-templates/combined-plan-template.md` | T01 | 图谱证据和验证矩阵字段 |
| 允许修改 | `project-workflow/SKILL.md` | T02 | 保留现有用户修改，增量接入门禁 |
| 允许修改 | `project-docs-setup/SKILL.md` | T03 | 仅模式 B 相关章节 |
| 允许修改 | `project-refine/SKILL.md` | T04 | 仅增加下游分析标记 |
| 允许修改 | `README.md`、`.gitignore` | T05 | 使用说明和派生数据忽略 |
| 允许修改 | `docs/plans/003-code-review-graph-skills-integration.md` | 全部 | 状态和执行记录 |
| 只读参考 | `~/.agents/skills/engineer-professional-workflow/SKILL.md` | 全部 | 全局策略参考，不在本计划修改 |
| 禁止修改 | `~/.codex/config.toml`、`~/.codex/hooks.json` | 全部 | MCP 配置不在本计划范围 |
| 禁止修改 | `docs/plans/001-*`、`docs/plans/002-*` | 全部 | 保留既有计划和用户修改 |

### 2.2 任务明细

### T01 接入 project-planning 与计划模板

**状态：** 已完成  
**负责人：** Codex  
**优先级：** P0  
**执行模式：** 串行  
**依赖任务：** 无

**任务目标：**
- 在 planning Step 0 后加入非微小任务的 Code Review Graph 预检。
- 明确 CLI 基线、MCP 优先增强、实际可调用判定和一次性降级规则。
- 将影响分析结果固化为计划模板字段。

**实施要点：**
- 仓库根目录必须来自 `git rev-parse --show-toplevel`。
- 先运行 `repos`、`status`；图谱陈旧时运行 `update --base HEAD --brief`。
- MCP 可用时使用 impact-radius、affected-flow、minimal-context/review-context。
- 计划必须记录图谱状态、受影响模块、公共契约、持久化/配置影响、风险等级、验证矩阵和源码交叉验证。

**验证命令：**
```bash
rg -n "code-review-graph|impact|affected|minimal|review-context|验证矩阵|公共契约" \
  "project-planning/SKILL.md" \
  "project-planning/plan-templates/combined-plan-template.md"
```

### T02 接入 project-workflow 实施门禁

**状态：** 已完成  
**负责人：** Codex  
**优先级：** P0  
**执行模式：** 串行  
**依赖任务：** T01

**任务目标：**
- 在实施前复核准确仓库、注册、新鲜度和计划影响范围。
- 修改后运行 `detect-changes --repo "$ROOT" --base HEAD --brief`。
- 将图谱结论接入代码审查提示，但不替代测试和工程门禁。

**实施要点：**
- 对空图、陈旧图和不支持查询明确停止依赖其结论。
- 图谱分析与计划不一致时，先更新计划并确认范围。
- 通用代码审查前只读取 review-context 收敛出的源码和真实 diff；重要结论仍用源码验证。
- 保留当前输出预算和手动 `/compact` 规则。

**验证命令：**
```bash
rg -n "git rev-parse|code-review-graph|detect-changes|源码|测试|harness|降级" \
  "project-workflow/SKILL.md"
```

### T03 条件增强 project-docs-setup

**状态：** 已完成  
**负责人：** Codex  
**优先级：** P1  
**执行模式：** 串行  
**依赖任务：** T02

**任务目标：**
- 仅在“模式 B：从代码回补文档”中使用图谱辅助架构、模块、API 和 schema 一致性分析。
- 图谱不可用时继续使用现有代码扫描，不阻塞文档创建。

**验证命令：**
```bash
rg -n -C 4 "Code Review Graph|code-review-graph|模式 B|代码回补" \
  "project-docs-setup/SKILL.md"
```

### T04 为 project-refine 增加下游标记

**状态：** 已完成  
**负责人：** Codex  
**优先级：** P2  
**执行模式：** 串行  
**依赖任务：** T03

**任务目标：**
- refine 不执行仓库注册、更新或图谱查询。
- 若规格涉及现有公共契约、跨模块流程、数据模型或重要 UI 流程，在产出中标记 planning 必须执行图谱影响分析。

**验证命令：**
```bash
rg -n "公共契约|跨模块|数据模型|code-review-graph|project-planning" \
  "project-refine/SKILL.md"
```

### T05 更新 README 与派生数据忽略规则

**状态：** 已完成  
**负责人：** Codex  
**优先级：** P1  
**执行模式：** 串行  
**依赖任务：** T04

**任务目标：**
- README 说明适用范围、CLI/MCP 分工、显式注册、降级规则和不可替代测试原则。
- 根级 `.gitignore` 增加 `.code-review-graph/`。
- 保留 README 当前未提交的输出预算文案。

**验证命令：**
```bash
git check-ignore -v ".code-review-graph/graph.db"
rg -n "code-review-graph|MCP|CLI|detect-changes" "README.md" ".gitignore"
```

### T06 执行一致性和工作流验证

**状态：** 已完成  
**负责人：** Codex  
**优先级：** P0  
**执行模式：** 合并门禁  
**依赖任务：** T05

**任务目标：**
- 验证四个 skill 职责无重叠冲突、命令使用准确根目录、注册行为显式、降级路径完整。
- 验证 Markdown 与当前 dirty worktree 合并安全。

**验证矩阵：**

| 场景 | 预期路径 | 验证方式 |
|---|---|---|
| MCP 已暴露且调用成功 | CLI 状态检查 + MCP 细粒度查询 | 规则审查 |
| MCP 已配置但未暴露 | CLI 基线，不宣称 MCP 可用 | 规则审查 |
| CLI 可用、仓库未注册 | 输出准确 register 命令，不自动注册 | 文本检查 |
| 图谱为空或陈旧 | 不采用风险结论，更新或降级 | 文本检查 |
| 微小文案修改 | 不强制图谱流程 | 触发范围检查 |
| 非微小代码修改 | planning 影响分析 + workflow 修改后检查 | 端到端文档审查 |
| 图谱查询失败 | 只记录一次并使用 `rg`/测试/schema/harness | 降级规则检查 |

**验证命令：**
```bash
git diff --check
rg -n "code-review-graph|detect-changes|impact|affected|minimal|review-context" \
  README.md project-*/SKILL.md project-planning/plan-templates/combined-plan-template.md
rg -n "不得.*替代|测试|CI|类型检查|安全检查|harness" \
  project-planning/SKILL.md project-workflow/SKILL.md README.md
git status --short
```

#### 完成定义（DoD）

- [x] AC-01 至 AC-10 全部验证。
- [x] 未修改 MCP 配置、用户级 skill 和其他仓库。
- [x] 未覆盖当前用户未提交修改。
- [x] 计划状态、任务总览和执行记录已同步。

---

## 3. 验证与交付

### 3.1 交付内容

- 四个 skill 的分层 Code Review Graph 契约。
- planning 模板的影响分析与验证矩阵字段。
- README 使用说明和 `.code-review-graph/` 忽略规则。
- CLI/MCP/降级路径的一致性验证结果。

### 3.2 剩余决策

- 当前仓库未注册。实施本计划不强制注册；如用户希望用真实图谱验证本仓库，可先执行计划中给出的显式注册命令。
- 本计划不自动同步到 `~/.agents/skills/`；仓库版本验收后再由用户决定是否安装或同步。

---

## 4. 关键决策

| 日期 | 决策 | 原因 | 影响 |
|---|---|---|---|
| 2026-07-17 | 采用 CLI 基线、MCP 优先增强 | CLI 可独立管理图谱，MCP 更适合细粒度影响查询 | MCP 故障不阻塞工作流 |
| 2026-07-17 | 不新增独立图谱 skill | 避免路由复杂度和规则重复 | planning/workflow 分别承担前后门禁 |
| 2026-07-17 | docs-setup 条件接入，refine 不执行图谱 | 保持现有 skill 单一职责 | 防止文档和规格阶段过度工程化 |
| 2026-07-17 | 不依赖当前空图的 token savings | 0 nodes/0 files 无法提供真实影响证据 | 本次计划使用源码文本降级分析 |
