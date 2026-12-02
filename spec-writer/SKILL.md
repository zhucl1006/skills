---
name: spec-writer
description: 将确认后的 User Story（或清晰业务需求）转化为“人机双读”的工程可执行规格（Executable Spec），补齐范围护栏、状态机/UI 状态矩阵、数据与接口契约、异常与错误码、非功能约束，以及 AC-ID 到自动化测试用例的映射矩阵，可直接喂给 project-planning 或 AI Coding Agent 实施。Use when turning an approved Story into an executable engineering specification before coding or planning, defining API/data contracts and state transitions, or creating an AC-to-test verification matrix.
---

# Spec Writer

## Overview

填补“**业务 User Story**”到“**AI 编码 / 开发计划**”之间最后一公里的工程规格编写技能。

`user-story-writer` 负责定义纯业务视角的 *What & Why & AC*；本技能在不擅自扩大业务范围的前提下，将 Story 转化为**研发能对齐接口、QA 能对标断言、Coding Agent 能直接按契约实现且不跑偏**的 **Executable Spec（可执行规格书）**。

## 何时使用

- 已有确认后的 User Story（来自 `user-story-writer` 或 Jira Story），准备交给 AI 编程助手或研发落地实现
- 需要明确数据模型/字段契约、API 输入输出、错误码、权限校验、状态流转或 UI 空态/加载/错误态
- 需要把 `AC-01..N` 拆解为可追溯的自动化测试验证矩阵（Unit / Integration / E2E）
- 进入 `project-planning` 之前，希望先把“工程契约”锁死，避免边写代码边猜接口和边界

不适用：
- 方向和目标本身还模糊、缺少问题定义 → 先用 `epic-writer` 明确目标与切片，或用 `user-story-writer` 收敛单条需求
- 还在写业务层面的用户故事与 Jira 卡片 → 先用 `user-story-writer`
- 需要拆解具体开发任务步骤与文件修改清单 → 下一步交给 `project-planning`
- 需要修改外部项目管理看板或流程状态流转 → 本技能仅负责生成工程规格，不干涉流程状态变更

## Core Workflow

### 1. 读取上游输入与代码现状（只读、最小上下文）

- 收集输入：Story 标题、背景、编号化 `AC-01..N`、`Out of Scope`、以及相关 Epic/业务约束。
- 若当前位于具体代码仓库中，**先轻量查阅相关已有契约**（如已有 API 风格、数据模型、错误响应格式、鉴权中间件、UI 组件约定），确保新 Spec 遵循仓库既有惯例，不凭空造新范式。

### 2. 检查工程决策缺口（每轮最多 1–2 个高影响问题）

仅在存在**会显著影响实现方案**的工程歧义时提问（优先给 2–3 个选项与推荐项）：
- 数据一致性 / 幂等 / 并发策略（例如重复提交如何处理）
- 鉴权粒度或租户隔离边界
- 外部依赖失败时的降级与重试策略
- 兼容旧版本或数据迁移要求

常规细节按仓库惯例直接做出合理假设，并在 Spec 的「假设与待确认项」中显式标出。

### 3. 编写「人机双读」Executable Spec

严格按 [spec-template.md](./references/spec-template.md) 组织输出，按功能形态裁剪不适用章节（例如纯后端接口可省略 UI 状态矩阵，纯前端交互可省略数据库变更）：

1. **规格元数据与上游追溯**：关联 Epic / Story Key、目标一句话、严格继承的 **Out of Scope**
2. **领域模型与数据契约**：核心实体、字段类型/校验规则、唯一约束、持久化或迁移影响
3. **接口 / 交互契约（Contract）**：Endpoint / Event / Function 签名、请求与响应 Schema、鉴权要求
4. **状态流转与 UI 状态矩阵（按需）**：合法状态迁移表；涉及界面时覆盖 `Loading / Empty / Normal / Error / No-Permission` 五态
5. **异常、边界与非功能约束**：错误码与提示策略、超时/重试/幂等、性能与安全红线
6. **AC → 测试验证矩阵（核心）**：逐条将上游 `AC-01..N` 映射到具体的验证层级（Unit / Integration / E2E / Manual）与通过断言
7. **Spec 就绪门禁（Ready for Planning / Coding）**

### 4. 输出落盘与下游交接

- 默认以内联 Markdown 呈现供用户审阅；若用户要求沉淀到仓库，写入 `docs/specs/<slug>-spec.md`（或用户指定路径）。
- 审阅确认后，提示下一步：
  - 复杂/跨模块任务 → 调用 `project-planning` 制定 TDD 实施计划；
  - 中小型明确任务 → 直接交由 Coding Agent 严格按本 Spec 与 AC 验证矩阵编码并跑测。

## 核心原则

- **严守业务红线，零范围蔓延**：绝不偷偷增加上游 Story 没要求的功能；任何衍生想法只记入 `Out of Scope / Future`。
- **强追溯性**：上游每一条 `AC-01..N` 必须在验证矩阵中有对应测试项；反过来，Spec 里不应出现无法追溯到任何 AC 或强约束的多余设计。
- **契约优先，不写大段实现代码**：写清楚 Schema、签名、状态迁移与断言，不把整段业务代码塞进 Spec。
- **显式标注未知**：外部接口未确认字段或待定口径必须列在「Open Questions」，禁止编造。

## Resource Map

- Executable Spec 标准模板：见 [spec-template.md](./references/spec-template.md)
