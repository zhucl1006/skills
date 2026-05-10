# Project Refine Skill 分析与实施计划

> **给 Claude：** 本计划确认后，使用 `project-workflow` 按任务顺序执行。当前阶段只产出计划，不进入正式实现。

**Plan ID：** `001-project-refine-skill`  
**创建时间：** 2026-05-10  
**最后更新：** 2026-05-10 11:07  
**当前状态：** 已完成  
**负责人：** Codex  
**目标：** 新增 `project-refine` skill，把模糊想法收敛成可验证规格，为后续 planning 和 workflow 提供可靠输入。  
**架构摘要：** `project-refine` 作为 `project-planning` 前置阶段存在，核心产物是可验证的规格摘要，而不是实现计划。该 skill 可在发散不足时调用 `brainstorming` 辅助探索，但必须以收敛、决策和缺口标注作为结束条件。  
**技术栈：** Markdown skill、Codex Skill frontmatter、现有 skills 仓库结构  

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
| T01 | 定义 refine 产出契约 | 串行 | - | 无 | 已完成 | Codex | 2026-05-10 11:01 | 2026-05-10 11:03 | 无 | `project-refine/SKILL.md` 覆盖六字段契约 |
| T02 | 创建 project-refine skill | 串行 | - | T01 | 已完成 | Codex | 2026-05-10 11:03 | 2026-05-10 11:05 | 无 | `quick_validate.py project-refine` 通过 |
| T03 | 更新 README 的 skill 目录与工作流 | 串行 | - | T02 | 已完成 | Codex | 2026-05-10 11:05 | 2026-05-10 11:06 | 无 | README 命中 `project-refine` 与可验证规格 |
| T04 | 验证 skill 结构与关键规则 | 串行 | - | T03 | 已完成 | Codex | 2026-05-10 11:06 | 2026-05-10 11:07 | 无 | `git diff --check` 通过 |

**状态定义：** 待开始 / 进行中 / 阻塞 / 已完成 / 已取消  
**更新规则：** 任务状态每次变化都必须同步更新本表和“执行记录”。

### 0.3 执行记录

| 时间 | 任务ID | 变更 | 操作人 | 备注 |
|---|---|---|---|---|
| 2026-05-10 11:01 | INIT | 初始化计划 | Codex | 创建 `project-refine` skill 开发计划 |
| 2026-05-10 11:03 | T01 | 确认 refine 输出契约 | Codex | 采用 `project-refine` 名称，默认内联输出 spec |
| 2026-05-10 11:05 | T02 | 创建 `project-refine/SKILL.md` | Codex | 同步保留 skill-creator 生成的 `agents/openai.yaml` |
| 2026-05-10 11:06 | T03 | 更新 README | Codex | 推荐工作流改为 `project-docs-setup → project-refine → project-planning → project-workflow` |
| 2026-05-10 11:07 | T04 | 完成验证 | Codex | `quick_validate.py` 与 `git diff --check` 通过 |

---

## 1. 需求分析

### 1.1 需求摘要

**业务背景：**
- 当前仓库已有 `project-docs-setup`、`project-planning`、`project-workflow`，但缺少一个更早的“想法收敛”阶段。
- 用户明确指出 refine 不是继续闲聊需求，而是把模糊想法压缩成可验证 spec。
- 如果 refine 未收敛，后续 planning 和实现可能在错误目标上快速推进。

**核心目标：**
- 新增 `project-refine` skill，用于将模糊想法收敛为可验证规格。
- 明确该阶段必须回答：问题是什么、用户是谁、成功标准是什么、约束有哪些、缺哪些外部事实、最终产物类型是什么。
- 允许结合 `brainstorming` 使用，但 `brainstorming` 只作为发散辅助，不能替代 refine 的收敛产物。

**范围内（In Scope）：**
- [x] 新增 `project-refine/SKILL.md`
- [x] 新增 `project-refine/agents/openai.yaml` UI 元数据
- [x] 定义 refine 的输入、过程、输出契约
- [x] 定义何时调用 `brainstorming`
- [x] 定义可验证 spec 的结构
- [x] 更新 `README.md` 中的 skill 列表、推荐工作流和目录结构

**范围外（Out of Scope）：**
- [x] 不实现业务功能代码
- [x] 不创建完整 `docs/specs/PRD.md` 或 `SAD.md`
- [x] 不修改 `project-planning` 的执行逻辑
- [x] 不引入脚本、依赖或自动化测试框架
- [x] 不执行 `git commit`、`git push` 或分支操作

### 1.2 用户路径与核心交互

| 步骤 | 角色 | 操作 | 系统响应 | 验证点 |
|---|---|---|---|---|
| 1 | 用户 | 提出模糊想法 | `project-refine` 判断信息缺口 | 不直接进入规划或编码 |
| 2 | Codex | 围绕问题、用户、成功标准、约束、外部事实、产物类型提问 | 每轮只推进关键缺口 | 问题数量受控，避免开放式闲聊 |
| 3 | Codex | 必要时结合 `brainstorming` 发散候选方向 | 产出候选而非最终计划 | 发散后必须回到收敛 |
| 4 | Codex | 输出可验证 spec | 标注已确认、假设、待补事实和非目标 | 可作为 `project-planning` 输入 |

### 1.3 验收标准（AC）草案

| AC-ID | 可测试条目 | 验证方式（自动/手动） | 对应测试 | 状态 |
|---|---|---|---|---|
| AC-01 | `project-refine/SKILL.md` 存在，frontmatter 只包含 `name` 和 `description` | 自动 | `test -f project-refine/SKILL.md` + 内容检查 | 已验证 |
| AC-02 | skill 明确说明 refine 的目标不是继续闲聊，而是收敛成可验证 spec | 手动 | 审查 `SKILL.md` 文本 | 已验证 |
| AC-03 | skill 输出契约包含问题、用户、成功标准、约束、外部事实缺口、最终产物类型 | 手动 | 审查输出模板 | 已验证 |
| AC-04 | skill 明确与 `brainstorming` 的关系：可辅助发散，但必须回到收敛 | 手动 | 审查使用规则 | 已验证 |
| AC-05 | README 已加入 `project-refine` 的用途、触发方式、推荐工作流和目录结构 | 手动 | 审查 README diff | 已验证 |
| AC-06 | 变更通过 `git diff --check` | 自动 | `git diff --check` | 已验证 |

### 1.4 风险与应对

| 风险ID | 风险描述 | 影响 | 概率 | 是否阻塞开发 | 前置处理任务 | 应对策略 | 责任人 |
|---|---|---|---|---|---|---|---|
| R-01 | `project-refine` 与 `project-planning` 边界重叠 | 高 | 中 | 是 | T01 | 明确 refine 只产出 spec，不产出任务级实施计划 | Codex |
| R-02 | skill 变成开放式需求访谈，无法收敛 | 高 | 中 | 是 | T01 | 设计固定退出条件和 spec 模板 | Codex |
| R-03 | 过度设计，新增复杂模板或脚本 | 中 | 低 | 否 | 无 | 保持单文件 skill，README 最小更新 | Codex |
| R-04 | `brainstorming` 被误用为必经步骤 | 中 | 中 | 否 | T01 | 写明仅在方向不足或方案空间未知时使用 | Codex |

### 1.5 隐含需求检查清单

- [x] 权限与角色控制：不涉及
- [x] 空状态：适用于“用户只有一句模糊想法”的场景
- [x] 错误状态与重试策略：缺少外部事实时必须标注，不得假装已确认
- [x] 性能目标：不涉及
- [x] 兼容性：遵循现有 skill 目录结构和 Markdown 约定
- [x] 可观测性：通过计划、README 和验证命令体现
- [x] 安全性：不处理敏感数据，不调用生产 API

### 1.6 方案对比与选型结论

**方案 A（推荐）：新增独立 `project-refine` skill**
- 优点：职责单一，作为 `project-planning` 前置阶段，边界清晰。
- 缺点：需要更新 README 工作流说明。

**方案 B：把 refine 逻辑并入 `project-planning`**
- 优点：文件更少。
- 缺点：planning 已经承担分析和实施计划，继续扩展会让职责变胖，不符合单一职责。

**方案 C：只写 README 说明，不新增 skill**
- 优点：改动最小。
- 缺点：无法在未来会话中被 skill 触发机制稳定发现。

**最终选型：** A  
**选型理由：** `project-refine` 是 planning 前的独立认知阶段，新增 skill 最符合 SOLID 的单一职责，也能让未来 Codex 在“模糊想法收敛”场景下直接触发。

### 1.7 待确认问题

- Q1：skill 名称是否采用 `project-refine`，而不是 `refine-project`？
- Q2：最终 spec 产物默认以内联 Markdown 输出，还是允许写入 `docs/specs/*.md`？本计划建议默认内联输出，只有用户要求沉淀时再写文件。

---

## 2. 实施计划

### 2.1 执行编排策略

#### Subagent 适用性判断

**是否建议使用 subagent：** 否  
**判断依据：**
- [x] 本次主要修改 Markdown 文档，任务数量少。
- [x] `SKILL.md` 与 README 存在强语义耦合，串行处理更利于保持一致。
- [x] 并行收益低，反而容易造成同一文档区域冲突。

**不建议使用 subagent 的原因（如适用）：**
- 不使用 subagent 更符合 KISS；后续可在 T04 使用独立审查 agent 做质量检查，但不并行写入文件。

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
| G3 | T04 | 串行验证 | T03 完成 | - | 交付 |

#### 阶段门禁

| Gate | 阶段 | 进入条件 | 通过条件 | 未通过处理 |
|---|---|---|---|---|
| Gate-1 | 计划确认 | 本计划已创建 | 用户确认 Q1/Q2 或接受默认假设 | 回到待确认问题 |
| Gate-2 | skill 创建 | T01 输出契约明确 | `SKILL.md` 可独立表达 refine 职责 | 修正 T01 |
| Gate-3 | README 更新 | T02 完成 | README 与 skill 触发方式一致 | 修正 README |
| Gate-4 | 交付 | T03 完成 | `git diff --check` 通过，AC 已核对 | 回到对应任务修复 |

#### 文件与模块写入边界

| 范围类型 | 路径/模块 | 适用任务 | 说明 |
|---|---|---|---|
| 允许新增 | `project-refine/SKILL.md` | T02 | 新 skill 主文件 |
| 允许新增 | `project-refine/agents/openai.yaml` | T02 | skill-creator 生成的 UI 元数据 |
| 允许修改 | `README.md` | T03 | 增加 skill 说明、流程和目录结构 |
| 允许修改 | `docs/plans/001-project-refine-skill.md` | 全部 | 计划状态与执行记录 |
| 只读参考 | `project-planning/SKILL.md` | 全部 | 用于边界对齐，不修改 |
| 只读参考 | `project-workflow/SKILL.md` | 全部 | 用于流程对齐，不修改 |
| 禁止修改 | `project-docs-setup/**` | 全部 | 超出本计划范围 |
| 禁止修改 | `package.json` | 全部 | 不新增依赖或脚本 |

### 2.2 实施顺序与里程碑

| 里程碑 | 目标 | 入口条件 | 完成条件 |
|---|---|---|---|
| M1 | 明确 refine 规格契约 | 计划确认 | T01 完成 |
| M2 | 新增 skill 文件 | T01 完成 | T02 完成 |
| M3 | README 同步 | T02 完成 | T03 完成 |
| M4 | 验证交付 | T03 完成 | T04 完成 |

### 2.3 任务模板

### T01 定义 refine 产出契约

**状态：** 待开始  
**负责人：** Codex  
**优先级：** P0  
**预估耗时：** 5-10 分钟  
**执行模式：** 串行  
**并行组：** -  
**依赖任务：** 无  
**合并点：** 无  
**是否可委派给 subagent：** 否  
**建议 subagent 类型：** 不适用  
**开始时间：** -  
**完成时间：** -  
**阻塞原因：** 无  
**完成证据：** `project-refine/SKILL.md` 中包含输出契约  

**任务目标：**
- 定义 refine 的输入、退出条件、输出模板和与 `brainstorming` 的协作边界。

**涉及文件：**
- 创建：无
- 修改：`docs/plans/001-project-refine-skill.md`
- 测试：无
- 只读参考：`project-planning/SKILL.md`
- 禁止修改：`project-docs-setup/**`

**写入边界：**
- 允许写入：`docs/plans/001-project-refine-skill.md`
- 禁止写入：除计划文件以外的文件
- 超出边界处理：先更新计划并确认

#### RED（先失败）

- [ ] 检查当前不存在 `project-refine/SKILL.md`

**命令：**
```bash
test ! -f "project-refine/SKILL.md"
```

**预期失败/状态：**
```text
当前 skill 尚不存在，需在 T02 创建
```

#### GREEN（最小通过）

- [ ] 在计划中确认输出契约字段

**命令：**
```bash
rg -n "问题是什么|用户是谁|成功标准|约束|外部事实|最终产物类型" "docs/plans/001-project-refine-skill.md"
```

**预期通过：**
```text
命中 refine 六个核心字段
```

#### REFACTOR（重构与回归）

- [ ] 删除重复或过度设计的规则

**命令：**
```bash
git diff --check
```

#### 完成定义（DoD）

- [ ] refine 边界清楚，不等同于 planning
- [ ] `brainstorming` 仅作为可选辅助
- [ ] 任务状态已更新

---

### T02 创建 project-refine skill

**状态：** 待开始  
**负责人：** Codex  
**优先级：** P0  
**预估耗时：** 10-15 分钟  
**执行模式：** 串行  
**并行组：** -  
**依赖任务：** T01  
**合并点：** 无  
**是否可委派给 subagent：** 否  
**建议 subagent 类型：** 不适用  
**开始时间：** -  
**完成时间：** -  
**阻塞原因：** 无  
**完成证据：** `project-refine/SKILL.md` 创建完成  

**任务目标：**
- 创建符合 skill 规范的 `project-refine/SKILL.md`。

**涉及文件：**
- 创建：`project-refine/SKILL.md`
- 创建：`project-refine/agents/openai.yaml`
- 修改：`docs/plans/001-project-refine-skill.md`
- 测试：无
- 只读参考：`project-planning/SKILL.md`
- 禁止修改：`package.json`

**写入边界：**
- 允许写入：`project-refine/SKILL.md`、`project-refine/agents/openai.yaml`、`docs/plans/001-project-refine-skill.md`
- 禁止写入：`package.json`、`project-docs-setup/**`
- 超出边界处理：先更新计划并确认

#### RED（先失败）

- [ ] 验证 skill 文件尚未存在

**命令：**
```bash
test ! -f "project-refine/SKILL.md"
```

**预期失败：**
```text
无输出，退出码 0 表示文件尚不存在
```

#### GREEN（最小通过）

- [ ] 创建 `project-refine/SKILL.md`
- [ ] 写入 frontmatter、使用场景、工作流程、输出模板、常见错误

**命令：**
```bash
test -f "project-refine/SKILL.md" && rg -n "name: project-refine|description: Use when|可验证规格|brainstorming" "project-refine/SKILL.md"
```

**预期通过：**
```text
命中 skill 名称、触发描述、核心目标和 brainstorming 规则
```

#### REFACTOR（重构与回归）

- [ ] 压缩冗余说明，保持 skill 主体简洁

**命令：**
```bash
git diff --check
```

#### 完成定义（DoD）

- [ ] frontmatter 只包含 `name` 和 `description`
- [ ] 输出模板覆盖 AC-03
- [ ] 未越过写入边界
- [ ] 任务状态已更新

---

### T03 更新 README 的 skill 目录与工作流

**状态：** 待开始  
**负责人：** Codex  
**优先级：** P1  
**预估耗时：** 5-10 分钟  
**执行模式：** 串行  
**并行组：** -  
**依赖任务：** T02  
**合并点：** 无  
**是否可委派给 subagent：** 否  
**建议 subagent 类型：** 不适用  
**开始时间：** -  
**完成时间：** -  
**阻塞原因：** 无  
**完成证据：** README 包含 `project-refine` 说明  

**任务目标：**
- 在 README 中加入 `project-refine` 的用途、触发方式和推荐工作流位置。

**涉及文件：**
- 创建：无
- 修改：`README.md`、`docs/plans/001-project-refine-skill.md`
- 测试：无
- 只读参考：`project-refine/SKILL.md`
- 禁止修改：`package.json`

**写入边界：**
- 允许写入：`README.md`、`docs/plans/001-project-refine-skill.md`
- 禁止写入：`package.json`
- 超出边界处理：先更新计划并确认

#### RED（先失败）

- [ ] 验证 README 当前未包含 `project-refine`

**命令：**
```bash
! rg -n "project-refine" "README.md"
```

**预期失败：**
```text
无匹配
```

#### GREEN（最小通过）

- [ ] 更新 README

**命令：**
```bash
rg -n "project-refine|想法收敛|可验证规格" "README.md"
```

**预期通过：**
```text
README 命中 project-refine 相关说明
```

#### REFACTOR（重构与回归）

- [ ] 避免 README 重复说明，保持目录结构同步

**命令：**
```bash
git diff --check
```

#### 完成定义（DoD）

- [ ] README 工作流变为 `project-refine → project-planning → project-workflow`
- [ ] 目录结构包含 `project-refine/SKILL.md`
- [ ] 未越过写入边界

---

### T04 验证 skill 结构与关键规则

**状态：** 待开始  
**负责人：** Codex  
**优先级：** P0  
**预估耗时：** 5-10 分钟  
**执行模式：** 串行  
**并行组：** -  
**依赖任务：** T03  
**合并点：** Gate-4  
**是否可委派给 subagent：** 否  
**建议 subagent 类型：** 不适用  
**开始时间：** -  
**完成时间：** -  
**阻塞原因：** 无  
**完成证据：** 验证命令输出摘要  

**任务目标：**
- 验证新增 skill 和 README 更新符合计划。

**涉及文件：**
- 创建：无
- 修改：`docs/plans/001-project-refine-skill.md`
- 测试：无
- 只读参考：`project-refine/SKILL.md`、`README.md`
- 禁止修改：`package.json`

**写入边界：**
- 允许写入：`docs/plans/001-project-refine-skill.md`
- 禁止写入：除计划状态以外的文件
- 超出边界处理：先更新计划并确认

#### RED（先失败）

- [ ] 在 T02/T03 完成前运行关键检查应失败

**命令：**
```bash
test -f "project-refine/SKILL.md" && rg -n "project-refine" "README.md"
```

**预期失败：**
```text
T02/T03 前不满足
```

#### GREEN（最小通过）

- [ ] 运行结构与关键字检查

**命令：**
```bash
test -f "project-refine/SKILL.md"
rg -n "name: project-refine|description: Use when" "project-refine/SKILL.md"
rg -n "问题是什么|用户是谁|成功标准|约束|外部事实|最终产物类型" "project-refine/SKILL.md"
rg -n "project-refine|可验证规格" "README.md"
```

**预期通过：**
```text
全部命中
```

#### REFACTOR（重构与回归）

- [x] 检查 Markdown 无尾随空白

**命令：**
```bash
git diff --check
```

#### 完成定义（DoD）

- [x] 所有 AC 已验证
- [x] 计划状态和执行记录已更新
- [x] 未运行 `git commit` / `git push`

---

## 3. 验证与交付

### 3.1 验证清单

- [x] 所有任务状态已闭环（无遗漏）
- [x] 所有 AC 状态为“已验证”
- [x] `project-refine/SKILL.md` 存在且 frontmatter 合规
- [x] README 已同步
- [x] `git diff --check` 通过

### 3.2 验证命令

```bash
test -f "project-refine/SKILL.md"
rg -n "name: project-refine|description: Use when" "project-refine/SKILL.md"
rg -n "问题是什么|用户是谁|成功标准|约束|外部事实|最终产物类型" "project-refine/SKILL.md"
rg -n "project-refine|可验证规格" "README.md"
git diff --check
```

### 3.3 交付说明

- 交付范围：新增 `project-refine` skill，并更新 README。
- 未完成项：无。
- 后续建议：用一个真实模糊需求样例试运行 `project-refine`，观察是否能稳定收敛到可验证规格。

---

## 4. 决策与复盘

### 4.1 关键决策

| 日期 | 决策 | 原因 | 影响 |
|---|---|---|---|
| 2026-05-10 | 新增独立 `project-refine` skill | refine 与 planning 职责不同 | 工作流新增前置收敛阶段 |
| 2026-05-10 | 默认不使用并行 subagent 开发 | 文档改动少且语义耦合强 | 降低冲突和过度编排 |
| 2026-05-10 | 保留 `project-refine/agents/openai.yaml` | skill-creator 初始化脚本推荐生成 UI 元数据 | 便于 skill 列表展示，不影响核心逻辑 |

### 4.2 复盘记录

- 做得好的地方：将模糊想法收敛为明确 skill 契约，避免直接进入实现。
- 可改进点：执行后可用真实模糊需求样例检验 skill 是否真的能收敛。
- 下次行动项：后续可补一个真实 refine 示例作为文档样例，但本次不扩展范围。
