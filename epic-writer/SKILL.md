---
name: epic-writer
description: 通过敏捷需求 4 阶段前两段（产品愿景、用户画像、影响地图、按需精益画布/用户旅程图/用户故事地图）将模糊业务目标或大模块构想拆解为“人机双读”的标准 Epic 与发布切片（MVP/R1/R2），输出候选 Story 清单并可按需同步创建/更新 Jira Epic。Use when planning a new Epic, scoping a 0-to-1 initiative or major feature module, cutting pseudo-requirements via Impact Mapping, slicing an MVP release roadmap, or preparing structured Epic briefs before calling user-story-writer.
---

# Epic Writer

## Overview

面向 AI 时代的敏捷 Epic 规划与立项技能。将模糊的业务目标、季度方向或大模块构想，压缩为**人能对齐目标、AI 能理解边界**的结构化 Epic Brief 与发布切片，并产出可直接交给 `user-story-writer` 细化的候选 Story 清单。

本技能覆盖敏捷需求闭环的**阶段一（对齐目标与方向）**与**阶段二（探索与全局规划）**，不越界进入单张 Story 的细化或具体技术实现设计。

## 何时使用

- 准备启动一个新产品模块、跨迭代大需求或 0→1 能力，需要定义 Epic 边界与业务指标
- 需求只有一句老板/业务愿望，容易堆功能、跑偏，需要先用**影响地图（Impact Mapping）**砍掉伪需求
- 需要把大目标切成 **MVP / Release 1 / Release 2** 发布切片，并列出旗下候选 Story 列表
- 需要将确认后的 Epic 落到 Jira（使用用户指定的项目 Key，如 `<PROJECT_KEY>`）

不适用：
- 已经是单个迭代内可完成的小功能 → 直接使用 `user-story-writer`
- 已有清晰 Story 需要落到接口/状态机/测试映射 → 使用 `spec-writer`
- 需要修改外部项目管理看板或流程状态流转 → 本技能仅负责 Epic 规划与立项，不干涉流程状态变更

## 轻重自适应模式（避免过度文档化）

先判断规模，再选深度，**绝不为了填表而填表**：

| 模式 | 适用场景 | 必选维度 | 按需启用维度 |
| :--- | :--- | :--- | :--- |
| **轻量 Epic（默认）** | 既有产品新增中型模块、1–3 个迭代可交付 | 1. 一句话愿景<br>2. 核心用户画像<br>3. 影响地图（Why-Who-How-What）<br>4. MVP 切片与 Out of Scope | 用户故事地图（涉及多角色流程时） |
| **完整立项 Epic** | 0→1 新产品、商业模式变化、跨端复杂主流程 | 1. 电梯演讲愿景<br>2. 干系人/用户画像<br>3. 影响地图<br>4. 用户故事地图与发布切片 | 精益画布（涉商业/营收假设）、用户旅程图（涉多端体验断点） |

## Core Workflow

按以下顺序推进，每轮澄清聚焦 1 个最关键决策，避免信息过载：

### 1. 判断规模与清晰度

检查四项核心输入是否具备：
- **Why（业务目标与量化指标）**：为什么要做？做成什么指标算成功？
- **Who（核心角色/干系人）**：谁受影响？谁是主操作者？
- **Boundary（范围与非目标）**：MVP 必须包含什么？明确不做什么？
- **Slice（发布切片）**：是否需要分阶段交付？

若四项基本明确，直接进入「生成 Epic Brief」；若存在关键缺口，进入「结构化澄清」。

### 2. 结构化澄清（每轮 1 个关键决策）

- 每次只问 1 个最核心的问题，优先给出 2–3 个候选方向与推荐项
- 严格聚焦**目标、用户、行为改变、业务价值与砍需求边界**
- 不陷入前端框架、表结构、接口设计等实现细节

### 3. 影响地图砍伪需求（Why → Who → How → What）

在列功能前，必须先跑通四层因果链：
1. **Why（Goal）**：可量化的业务或效率目标（例如“新用户首日核心任务完成率从 35% 提升至 60%”）
2. **Who（Actor）**：能影响该目标的具体角色
3. **How（Impact）**：希望该角色发生的行为改变
4. **What（Deliverable）**：支撑行为改变的最小可交付能力

> **防伪需求铁律**：任何无法连回 `Why → Who → How` 的功能点，一律移入 **Out of Scope（非目标）** 或 **Future / Icebox**。

### 4. 按需补充探索视图 & 切片

- 涉及多步骤端到端流程时，用**用户故事地图（骨干活动 → 用户任务 → 发布切片）**横向排布，纵向切出 **MVP（Must） / R2（Should） / Future（Could）**。
- 涉及商业验证或复杂情绪触点时，按 [discovery-tools.md](./references/discovery-tools.md) 补充精益画布或用户旅程图摘要。

### 5. 输出「人机双读」Epic Brief

严格按 [epic-template.md](./references/epic-template.md) 输出标准 Epic Brief，必须包含：
1. **Epic 摘要与一句话愿景**
2. **成功指标（Metrics）与验证窗口**
3. **影响地图摘要（Why / Who / How / What）**
4. **范围边界（In Scope / Out of Scope 强红线）**
5. **发布切片与候选 Story 清单（含 MoSCoW 优先级）**
6. **全局约束、依赖与开放风险（External Facts / Risks）**
7. **Epic 就绪自检（DoR）**

### 6. 下游交接与 Jira 同步（需确认）

仅在用户确认 Epic Brief 后：
- **同步 Jira Epic**：若用户同意，使用 Jira MCP（`jira_create_issue` / `jira_update_issue`，`issue_type: Epic`，使用用户指定的 `project_key`，如 `<PROJECT_KEY>`）创建/更新 Epic，返回 Jira Key 与摘要。
- **下游推荐**：列出已排好优先级的候选 Story，提示用户可直接点选某几条调用 `user-story-writer` 逐个细化并关联至本 Epic。

## 核心规则

- **指标先行，功能在后**：没有可观察/可量化的成功指标，就先帮用户补指标或标注为假设。
- **Out of Scope 是刚性护栏**：AI 时代没有显式“不做什么”，下游 Agent 极易擅自扩写功能；每份 Epic 至少写出 3 条明确的 Out of Scope。
- **候选 Story 保持垂直切片**：按端到端用户价值切分，禁止按“前端 Story / 后端 Story / 数据库 Story”水平切分。
- **不预设技术实现**：允许写合规、性能、集成对象、权限红线，不写具体类设计、表结构或框架选型。

## Resource Map

- 标准 Epic Brief 模板（人机双读版）：见 [epic-template.md](./references/epic-template.md)
- 影响地图、精益画布、用户旅程与故事地图速查：见 [discovery-tools.md](./references/discovery-tools.md)
