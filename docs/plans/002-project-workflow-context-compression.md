# Project Workflow Context Compression 分析与实施计划

> **给 Claude：** 本计划已按 `project-workflow` 执行完成。后续如需继续优化，应先新增计划或更新本计划范围。

**Plan ID：** `002-project-workflow-context-compression`
**创建时间：** 2026-07-06
**最后更新：** 2026-07-07 15:49
**当前状态：** 已完成
**负责人：** Codex
**目标：** 优化 `project-workflow` 对长上下文的处理边界，避免 skill 伪装成可以自动触发 Codex `/compact`。
**架构摘要：** 最终决策改为取消独立“上下文预算与压缩”阶段，不再维护 `context capsule`。`project-workflow` 只在执行原则和异常处理中提示：当上下文明显过大时，由用户手动执行 Codex `/compact`；skill 和 hook 不主动触发压缩。
**技术栈：** Markdown skill、Codex Skill frontmatter、现有 project-skills 文档工作流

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
| T01 | 定义上下文胶囊契约 | 串行 | - | 无 | 已完成 | Codex | 2026-07-06 21:57 | 2026-07-06 21:59 | 无 | `rg -n "context capsule|上下文胶囊|source of truth" project-workflow/SKILL.md` 通过 |
| T02 | 将压缩阶段接入核心流程 | 串行 | - | T01 | 已完成 | Codex | 2026-07-06 21:59 | 2026-07-06 22:00 | 无 | `rg -n "/compact|Phase 2|上下文预算" project-workflow/SKILL.md` 通过 |
| T03 | 定义压缩触发点与恢复规则 | 串行 | - | T02 | 已完成 | Codex | 2026-07-06 22:00 | 2026-07-06 22:01 | 无 | `rg -n "压缩触发|恢复顺序|继续|敏感" project-workflow/SKILL.md` 通过 |
| T04 | 同步 README 的功能说明 | 串行 | - | T03 | 已完成 | Codex | 2026-07-06 22:01 | 2026-07-06 22:02 | 无 | `rg -n "上下文压缩|上下文胶囊|context capsule" README.md project-workflow/SKILL.md` 通过 |
| T05 | 完成文档一致性验证 | 串行 | - | T04 | 已完成 | Codex | 2026-07-06 22:02 | 2026-07-06 22:04 | 无 | `git diff --check` 通过 |

**状态定义：** 待开始 / 进行中 / 阻塞 / 已完成 / 已取消
**更新规则：** 任务状态每次变化都必须同步更新本表和“执行记录”。

### 0.3 执行记录

| 时间 | 任务ID | 变更 | 操作人 | 备注 |
|---|---|---|---|---|
| 2026-07-06 21:52 | INIT | 初始化计划 | Codex | 创建 `project-workflow` 上下文压缩优化计划 |
| 2026-07-06 21:57 | T01 | 开始执行计划 | Codex | 用户确认实施 002，默认先改仓库源文件 |
| 2026-07-06 21:59 | T01 | 完成上下文胶囊契约 | Codex | 新增 context capsule 路径、模板、source-of-truth 边界和保留/丢弃规则 |
| 2026-07-06 22:00 | T02 | 完成压缩阶段接入 | Codex | 核心流程新增上下文预算与压缩阶段 |
| 2026-07-06 22:01 | T03 | 完成触发点与恢复规则 | Codex | 覆盖任务完成、长日志、审查前、失败重试、中断恢复和需求变更 |
| 2026-07-06 22:02 | T04 | README 同步 | Codex | `project-workflow` 功能特性新增上下文压缩与上下文胶囊 |
| 2026-07-06 22:04 | T05 | 完成验证与计划收口 | Codex | `git diff --check` 通过，计划状态更新为已完成 |
| 2026-07-06 22:18 | T05 | 优化阶段编号 | Codex | 将 `project-workflow` 阶段整理为连续 `Phase 0-5`，并移除胶囊模板中的 Markdown 标题 |
| 2026-07-07 09:03 | T05 | 补充 `/compact` 语义 | Codex | 明确上下文胶囊不是压缩动作本身，真实压缩必须使用 Codex `/compact` |
| 2026-07-07 09:18 | T05 | 取消压缩章节 | Codex | 按用户选择 B 删除独立压缩阶段和 `context capsule`，仅保留手动 `/compact` 提示原则 |
| 2026-07-07 15:49 | T05 | 加入输出预算规则 | Codex | 在 `project-workflow` 中加入命令输出限长与最终回复简短摘要规则，进一步减少 token 消耗 |

---

## 1. 需求分析

### 1.1 需求摘要

**业务背景：**
- `project-workflow` 负责长链路开发执行，当前会读取项目文档、计划、代码、测试输出和审查结果。
- 长任务中上下文会快速膨胀，导致 token 消耗高、执行过程漂移、恢复时反复读取和复述背景。
- 用户最终确认不需要上下文胶囊；该需求本意是 Codex 运行上下文过大时触发或提示 `/compact`，减少后续 token 消耗。

**核心目标：**
- 明确 `project-workflow` 不自行模拟上下文压缩，也不维护上下文胶囊。
- 明确 skill 层只能提示用户手动执行 Codex `/compact`。
- 保持计划文件作为恢复执行的唯一 source of truth。
- 保持方案简单，不引入脚本、依赖或复杂状态机。

**范围内（In Scope）：**
- [x] 更新 `project-workflow/SKILL.md` 的核心流程，取消独立上下文压缩阶段。
- [x] 删除 `context capsule` 规则，避免把恢复摘要误当作压缩机制。
- [x] 在执行原则与异常处理中保留手动 `/compact` 提示。
- [x] 明确 plan 文件仍是恢复执行的 source of truth。
- [x] 更新 `README.md` 中 `project-workflow` 的功能说明。

**范围外（Out of Scope）：**
- [x] 不实现自动 token 计数脚本。
- [x] 不修改 `project-planning` 模板，除非执行中发现必须同步。
- [x] 不改动 `project-docs-setup`、`project-refine` 或 `project-planning` 的核心逻辑。
- [x] 不新增 npm 依赖、测试框架或安装流程。
- [x] 不执行 `git commit`、`git push`、创建分支或发布操作。

### 1.2 用户路径与核心交互

| 步骤 | 角色 | 操作 | 系统响应 | 验证点 |
|---|---|---|---|---|
| 1 | 用户 | 执行已有 plan | `project-workflow` 读取 plan | 计划仍为 source of truth |
| 2 | Codex | 完成单个任务 | 更新任务状态与执行记录 | 不创建额外上下文档案 |
| 3 | Codex | 遇到大日志、审查循环或失败重试 | 如上下文过大，提示用户手动执行 Codex `/compact` | 不把完整日志塞入长期上下文 |
| 4 | 用户 | `/compact` 后或中断后说“继续” | Codex 重新读取计划文件恢复状态 | 不依赖上下文胶囊 |
| 5 | Codex | 完成交付 | 计划、README、验证证据保持一致 | 文档检查通过 |

### 1.3 验收标准（AC）草案

| AC-ID | 可测试条目 | 验证方式（自动/手动） | 对应测试 | 状态 |
|---|---|---|---|---|
| AC-01 | `project-workflow/SKILL.md` 不再包含独立上下文压缩阶段 | 手动 | 审查 Phase 目录 | 已验证 |
| AC-02 | 文档不再包含 `context capsule` 规则 | 手动 | 搜索 `context capsule` / `上下文胶囊` | 已验证 |
| AC-03 | 文档明确上下文过大时提示用户手动执行 `/compact` | 手动 | 搜索 `/compact` | 已验证 |
| AC-04 | 文档没有声明 skill 或 hook 可主动触发 `/compact` | 手动 | 审查执行原则与异常处理 | 已验证 |
| AC-05 | 恢复中断仍以计划文件为 source of truth | 手动 | 审查异常处理 | 已验证 |
| AC-06 | README 不再声明 `project-workflow` 提供上下文压缩功能 | 手动 | 审查 README diff | 已验证 |
| AC-07 | 变更通过 Markdown 基础检查 | 自动 | `git diff --check` | 已验证 |

### 1.4 风险与应对

| 风险ID | 风险描述 | 影响 | 概率 | 是否阻塞开发 | 前置处理任务 | 应对策略 | 责任人 |
|---|---|---|---|---|---|---|---|
| R-01 | 上下文胶囊与计划文件出现冲突 | 高 | 中 | 是 | T01 | 明确计划是 source of truth，胶囊只记录 `/compact` 前后的当前执行态和引用 | Codex |
| R-02 | 规则过重，导致每次小任务都增加维护负担 | 中 | 中 | 否 | T02 | 只要求在阶段门、任务完成和上下文膨胀时更新，避免每步都写 | Codex |
| R-03 | 压缩丢失关键决策或验证证据 | 高 | 中 | 是 | T01 | 使用固定字段：目标、范围、决策、文件、验证、阻塞、下一步 | Codex |
| R-04 | 引入脚本或 token 计数导致过度设计 | 中 | 低 | 否 | 无 | 本计划只改 Markdown 规则，后续如有明确需求再扩展自动化 | Codex |
| R-05 | README 与 skill 文档描述不一致 | 中 | 中 | 否 | T04 | 最后执行 grep 和 diff 检查关键术语一致性 | Codex |

### 1.5 隐含需求检查清单

- [x] 权限与角色控制：不涉及权限系统。
- [x] 空状态：首次执行无胶囊时必须创建初始胶囊。
- [x] 错误状态与重试策略：失败重试超过阈值时先压缩事实和下一步。
- [x] 性能目标：减少长任务 token 消耗，避免重复读取无关上下文。
- [x] 兼容性：保持纯 Markdown skill，不引入平台专有脚本。
- [x] 可观测性：通过计划执行记录、上下文胶囊和验证命令体现。
- [x] 安全性：不得把敏感原文、密钥、完整生产日志写入胶囊。

### 1.6 方案对比与选型结论

**方案 A（推荐）：在 `project-workflow` 中新增上下文胶囊规则**
- 优点：职责贴合执行阶段；改动小；不会影响计划生成和其他 skill。
- 缺点：依赖执行者遵守规则，暂不自动计算 token。

**方案 B：修改 `project-planning` 模板，所有计划默认带上下文胶囊章节**
- 优点：新计划天然支持压缩。
- 缺点：会扩大影响面；旧计划仍需兼容；本次需求主要发生在 workflow 执行阶段。

**方案 C：新增脚本自动汇总上下文**
- 优点：自动化程度高。
- 缺点：过度设计，需要定义解析规则和依赖，短期收益不如文档规则明确。

**最终选型：** A
**选型理由：** 本次目标是优化 `project-workflow` 的执行可靠性。先把规则和产物契约写清楚，满足 KISS 和 YAGNI；后续如果实际使用中频繁手工维护成本高，再考虑脚本化。

### 1.7 待确认问题

- Q1：上下文胶囊默认是否采用独立文件 `docs/plans/<plan-id>.context.md`？已采用独立文件作为推荐路径。
- Q2：是否需要同步更新已安装副本 `/Users/zhuchunlei/.agents/skills/project-workflow/SKILL.md`？本次只改仓库源文件，未同步已安装副本。

---

## 2. 实施计划

### 2.1 执行编排策略

#### Subagent 适用性判断

**是否建议使用 subagent：** 否
**判断依据：**
- [x] 本次主要修改 Markdown 文档，范围小。
- [x] `project-workflow/SKILL.md` 与 `README.md` 有顺序依赖，串行更容易保持一致。
- [x] 并行收益低，且容易造成同一术语多套表达。

**不建议使用 subagent 的原因（如适用）：**
- 不使用 subagent 更符合 KISS；最后用人工审查和 `git diff --check` 验证即可。

#### 预计 Subagent 编排

| Agent ID | 预计类型/角色 | 负责任务 | 职责 | 允许写入 | 禁止修改 | 输入依赖 | 输出物 | 验收方式 |
|---|---|---|---|---|---|---|---|---|
| 无 | 不适用 | - | 本计划不建议并行 subagent 开发 | - | 全部 | - | - | - |

#### 串行 / 并行执行图

| 执行组 | 任务 | 模式 | 前置条件 | 合并点 | 完成后进入 |
|---|---|---|---|---|---|
| G0 | T01 | 串行 | 计划已确认 | - | G1 |
| G1 | T02 | 串行 | T01 完成 | - | G2 |
| G2 | T03 | 串行 | T02 完成 | - | G3 |
| G3 | T04 | 串行 | T03 完成 | - | G4 |
| G4 | T05 | 串行验证 | T04 完成 | - | 交付 |

#### 阶段门禁

| Gate | 阶段 | 进入条件 | 通过条件 | 未通过处理 |
|---|---|---|---|
| Gate-1 | 计划确认 | 本计划已创建 | 用户确认执行或接受默认假设 | 回到待确认问题 |
| Gate-2 | 胶囊契约 | T01 完成 | 字段、保留/丢弃规则、source-of-truth 边界清晰 | 修正 T01 |
| Gate-3 | workflow 接入 | T02、T03 完成 | 核心流程、逐任务执行、恢复、审查前均有压缩规则 | 修正对应章节 |
| Gate-4 | 文档同步 | T04 完成 | README 与 skill 说明一致 | 修正 README |
| Gate-5 | 交付 | T05 完成 | `git diff --check` 通过，AC 已核对 | 回到对应任务修复 |

#### 文件与模块写入边界

| 范围类型 | 路径/模块 | 适用任务 | 说明 |
|---|---|---|---|
| 允许修改 | `project-workflow/SKILL.md` | T01, T02, T03 | 核心优化目标 |
| 允许修改 | `README.md` | T04 | 同步功能说明和推荐工作流 |
| 允许修改 | `docs/plans/002-project-workflow-context-compression.md` | 全部 | 计划状态与执行记录 |
| 只读参考 | `project-planning/SKILL.md` | 全部 | 对齐计划执行契约 |
| 只读参考 | `project-planning/plan-templates/combined-plan-template.md` | 全部 | 对齐计划结构 |
| 只读参考 | `project-refine/SKILL.md` | 全部 | 保持 skill 边界一致 |
| 禁止修改 | `project-docs-setup/**` | 全部 | 超出本计划范围 |
| 禁止修改 | `package.json` | 全部 | 不新增依赖或脚本 |
| 禁止修改 | `.git/**` | 全部 | 不做 Git 元数据操作 |

### 2.2 实施顺序与里程碑

| 里程碑 | 目标 | 入口条件 | 完成条件 |
|---|---|---|---|
| M1 | 明确上下文胶囊契约 | 计划确认 | T01 完成 |
| M2 | 接入 workflow 主流程 | T01 完成 | T02、T03 完成 |
| M3 | README 同步 | T03 完成 | T04 完成 |
| M4 | 验证交付 | T04 完成 | T05 完成 |

### 2.3 任务模板

### T01 定义上下文胶囊契约

**状态：** 已完成
**负责人：** Codex
**优先级：** P0
**预估耗时：** 5-10 分钟
**执行模式：** 串行
**并行组：** -
**依赖任务：** 无
**合并点：** 无
**是否可委派给 subagent：** 否
**建议 subagent 类型：** 不适用
**开始时间：** 2026-07-06 21:57
**完成时间：** 2026-07-06 21:59
**阻塞原因：** 无
**完成证据：** `rg -n "context capsule|上下文胶囊|source of truth" project-workflow/SKILL.md` 通过

**任务目标：**
- 在 `project-workflow/SKILL.md` 中定义 `context capsule` 的职责、推荐路径、字段模板和 source-of-truth 边界。

**涉及文件：**
- 创建：无
- 修改：`project-workflow/SKILL.md`
- 测试：无自动测试
- 只读参考：`project-planning/SKILL.md`
- 禁止修改：`project-docs-setup/**`, `package.json`

**写入边界：**
- 允许写入：`project-workflow/SKILL.md`
- 禁止写入：其他 skill
- 超出边界处理：先更新计划并确认，不得直接修改

#### RED（先失败）

- [x] 检查当前 `project-workflow/SKILL.md` 不包含 `context capsule` 或“上下文胶囊”契约。

**命令：**
```bash
rg -n "context capsule|上下文胶囊|上下文压缩" "project-workflow/SKILL.md"
```

**预期失败：**
```text
无匹配结果
```

#### GREEN（最小通过）

- [x] 添加上下文胶囊契约章节。
- [x] 重新搜索关键字确认命中。

**命令：**
```bash
rg -n "context capsule|上下文胶囊|source of truth" "project-workflow/SKILL.md"
```

**预期通过：**
```text
命中新增章节
```

#### REFACTOR（重构与回归）

- [x] 精简重复表述，确保计划文件是 source of truth。

**命令：**
```bash
git diff -- "project-workflow/SKILL.md"
```

#### 完成定义（DoD）

- [x] 对应 AC-01、AC-02、AC-03 已覆盖。
- [x] 未越过写入边界。
- [x] 任务状态已更新为“已完成”。
- [x] 任务总览与执行记录已同步。

### T02 将压缩阶段接入核心流程

**状态：** 已完成
**负责人：** Codex
**优先级：** P0
**预估耗时：** 5-10 分钟
**执行模式：** 串行
**并行组：** -
**依赖任务：** T01
**合并点：** 无
**是否可委派给 subagent：** 否
**建议 subagent 类型：** 不适用
**开始时间：** 2026-07-06 21:59
**完成时间：** 2026-07-06 22:00
**阻塞原因：** 无
**完成证据：** `rg -n "Phase 2|上下文预算" project-workflow/SKILL.md` 通过

**任务目标：**
- 在核心流程中新增连续编号的 `Phase 2: 上下文预算与压缩`，并说明 Phase 1 之后、Phase 3 之前如何创建或刷新胶囊。

**涉及文件：**
- 创建：无
- 修改：`project-workflow/SKILL.md`
- 测试：无自动测试
- 只读参考：`project-workflow/SKILL.md`
- 禁止修改：`project-docs-setup/**`, `package.json`

**写入边界：**
- 允许写入：`project-workflow/SKILL.md`
- 禁止写入：其他 skill
- 超出边界处理：先更新计划并确认，不得直接修改

#### RED（先失败）

- [x] 检查核心流程当前没有上下文预算与压缩阶段。

**命令：**
```bash
rg -n "Phase 2|上下文预算" "project-workflow/SKILL.md"
```

**预期失败：**
```text
无匹配结果
```

#### GREEN（最小通过）

- [x] 更新流程图和 Phase 2 章节。

**命令：**
```bash
rg -n "Phase 2|上下文预算" "project-workflow/SKILL.md"
```

**预期通过：**
```text
命中核心流程和新增章节
```

#### REFACTOR（重构与回归）

- [x] 检查 Phase 编号和跳转关系一致。

**命令：**
```bash
rg -n "^## Phase|核心流程|上下文" "project-workflow/SKILL.md"
```

#### 完成定义（DoD）

- [x] 对应 AC-01 已覆盖。
- [x] 核心流程无编号冲突。
- [x] 任务状态已更新为“已完成”。
- [x] 任务总览与执行记录已同步。

### T03 定义压缩触发点与恢复规则

**状态：** 已完成
**负责人：** Codex
**优先级：** P0
**预估耗时：** 5-10 分钟
**执行模式：** 串行
**并行组：** -
**依赖任务：** T02
**合并点：** 无
**是否可委派给 subagent：** 否
**建议 subagent 类型：** 不适用
**开始时间：** 2026-07-06 22:00
**完成时间：** 2026-07-06 22:01
**阻塞原因：** 无
**完成证据：** `rg -n "压缩触发|恢复顺序|继续|敏感" project-workflow/SKILL.md` 通过

**任务目标：**
- 在逐任务执行、代码审查、异常恢复和连续“继续”场景中加入压缩触发与恢复顺序。

**涉及文件：**
- 创建：无
- 修改：`project-workflow/SKILL.md`
- 测试：无自动测试
- 只读参考：`README.md`
- 禁止修改：`project-docs-setup/**`, `package.json`

**写入边界：**
- 允许写入：`project-workflow/SKILL.md`
- 禁止写入：其他 skill
- 超出边界处理：先更新计划并确认，不得直接修改

#### RED（先失败）

- [x] 检查当前缺少恢复和连续“继续”的上下文压缩规则。

**命令：**
```bash
rg -n "恢复|继续|压缩触发|审查前" "project-workflow/SKILL.md"
```

**预期失败：**
```text
无完整规则或仅有旧异常处理
```

#### GREEN（最小通过）

- [x] 添加触发点、恢复顺序和敏感信息处理规则。

**命令：**
```bash
rg -n "压缩触发|恢复顺序|连续.*继续|敏感" "project-workflow/SKILL.md"
```

**预期通过：**
```text
命中新增规则
```

#### REFACTOR（重构与回归）

- [x] 删除重复或过细的触发描述，保持可执行。

**命令：**
```bash
git diff -- "project-workflow/SKILL.md"
```

#### 完成定义（DoD）

- [x] 对应 AC-04、AC-05 已覆盖。
- [x] 恢复规则不会要求重复读取所有大文档。
- [x] 任务状态已更新为“已完成”。
- [x] 任务总览与执行记录已同步。

### T04 同步 README 的功能说明

**状态：** 已完成
**负责人：** Codex
**优先级：** P1
**预估耗时：** 3-5 分钟
**执行模式：** 串行
**并行组：** -
**依赖任务：** T03
**合并点：** 无
**是否可委派给 subagent：** 否
**建议 subagent 类型：** 不适用
**开始时间：** 2026-07-06 22:01
**完成时间：** 2026-07-06 22:02
**阻塞原因：** 无
**完成证据：** `rg -n "上下文压缩|上下文胶囊|context capsule" README.md project-workflow/SKILL.md` 通过

**任务目标：**
- 在 `README.md` 的 `project-workflow` 功能特性中补充上下文压缩能力，并保持与 skill 文档术语一致。

**涉及文件：**
- 创建：无
- 修改：`README.md`
- 测试：无自动测试
- 只读参考：`project-workflow/SKILL.md`
- 禁止修改：其他 skill

**写入边界：**
- 允许写入：`README.md`
- 禁止写入：其他文档
- 超出边界处理：先更新计划并确认，不得直接修改

#### RED（先失败）

- [x] 检查 README 当前没有上下文压缩说明。

**命令：**
```bash
rg -n "上下文压缩|context capsule|上下文胶囊" "README.md"
```

**预期失败：**
```text
无匹配结果
```

#### GREEN（最小通过）

- [x] 添加一条功能特性说明。

**命令：**
```bash
rg -n "上下文压缩|上下文胶囊" "README.md"
```

**预期通过：**
```text
命中新增功能说明
```

#### REFACTOR（重构与回归）

- [x] 检查 README 与 skill 文档术语一致。

**命令：**
```bash
rg -n "上下文压缩|上下文胶囊|context capsule" "README.md" "project-workflow/SKILL.md"
```

#### 完成定义（DoD）

- [x] 对应 AC-06 已覆盖。
- [x] README 没有引入未实现能力的夸大描述。
- [x] 任务状态已更新为“已完成”。
- [x] 任务总览与执行记录已同步。

### T05 完成文档一致性验证

**状态：** 已完成
**负责人：** Codex
**优先级：** P1
**预估耗时：** 3-5 分钟
**执行模式：** 串行
**并行组：** -
**依赖任务：** T04
**合并点：** Gate-5
**是否可委派给 subagent：** 否
**建议 subagent 类型：** 不适用
**开始时间：** 2026-07-06 22:02
**完成时间：** 2026-07-06 22:04
**阻塞原因：** 无
**完成证据：** `git diff --check` 通过

**任务目标：**
- 验证 Markdown 变更无空白错误、关键 AC 已覆盖，并更新本计划状态。

**涉及文件：**
- 创建：无
- 修改：`docs/plans/002-project-workflow-context-compression.md`
- 测试：无自动测试
- 只读参考：`README.md`, `project-workflow/SKILL.md`
- 禁止修改：其他 skill

**写入边界：**
- 允许写入：`docs/plans/002-project-workflow-context-compression.md`
- 禁止写入：其他计划文件
- 超出边界处理：先更新计划并确认，不得直接修改

#### RED（先失败）

- [x] 在实施完成前，AC 状态仍未验证。

**命令：**
```bash
rg -n "\\| AC-[0-9]+ .*\\| [^已]" "docs/plans/002-project-workflow-context-compression.md"
```

**预期失败：**
```text
存在未验证项
```

#### GREEN（最小通过）

- [x] 运行验证并更新 AC 状态。

**命令：**
```bash
git diff --check
```

**预期通过：**
```text
无输出，退出码为 0
```

#### REFACTOR（重构与回归）

- [x] 检查最终 diff 只包含计划范围内的 Markdown 变更。

**命令：**
```bash
git diff --stat
```

#### 完成定义（DoD）

- [x] 对应 AC-07 已覆盖。
- [x] 所有任务状态和执行记录已同步。
- [x] 计划状态更新为“已完成”。
- [x] 未执行 Git commit、push 或分支操作。
