# 文档骨架与写作规范

本文档定义 `tech-writter` 的三类档案骨架、Diátaxis 象限分离规则、深度分级标准与表达约束。

## 1. Diátaxis 象限分离原则

同一子章节只承担一种写作模式，不将背景权衡、参数字典和操作步骤混写在同一段落：

| 象限 | 适用位置 | 内容约束 | 禁止混入 |
| --- | --- | --- | --- |
| **Explanation** | 架构设计、权衡决策、内部逻辑说明 | 解释边界、依赖关系、设计取舍、备选方案与副作用 | 大段接口字段表或逐行运维命令 |
| **Reference** | 接口契约、错误码、数据模型、配置项表 | 客观、干练、完整；使用精确符号名、字段类型与默认值 | 主观评论、背景故事或「建议尝试」 |
| **How-to** | 部署运行、故障排查、交接操作步骤 | 面向有经验的工程师；条件前置、祈使句动作、可验证结果 | 长篇原理铺垫或完整 schema 定义 |

若同一主题同时需要原理说明与操作步骤（如认证刷新机制与 Token 获取步骤），拆分为相邻子章节（如 `认证机制说明` 与 `Token 获取步骤`），各自保持单一象限。

---

## 2. 三类档案骨架

每类档案必须按以下固定顺序组织一级章节。若某章节经代码核查确认不适用（如无持久化存储的纯无状态网关），保留标题并在正文显式写明「不适用：<基于源码的具体原因>」，不得静默删除或留空。各章节括号内的配图提示仅在 `diagram_density != "text_first"` 时生效，并严格按 `archive_target` 双模分流（`notion` 模式使用 `/archify` 产出独立 HTML 并内嵌；`markdown` 模式不使用 `/archify`，直接使用语法合规的原生 `mermaid` 代码块或结构化表格）。

### 2.1 `system_architecture`（系统与项目架构档案，固定 7 章）

- **主象限**：Explanation ｜ **辅象限**：Reference、How-to
- **适用场景**：整库架构梳理、跨服务链路交接、核心子系统全景说明
- **固定章节顺序**：
  1. **系统定位与边界**：系统目标、运行时拓扑、核心职责与明确非职责（Explanation）
  2. **核心组件与职责矩阵**：子系统划分、模块入口、同步与异步依赖关系表（Reference + Explanation）
  3. **关键链路与数据流（Notion: `/archify` `architecture` / `sequence` / `dataflow`；Markdown: 原生 `mermaid` `flowchart` / `sequenceDiagram` 或表格）**：主请求路径、分支条件、数据流向与读图结论（Explanation）
  4. **存储与状态模型（Notion: `/archify` `erd` / `lifecycle`；Markdown: 原生 `mermaid` `erDiagram` / `stateDiagram-v2` 或表格）**：核心实体关系、存储引擎分工、缓存与关键状态迁移（Reference + Explanation）
  5. **设计权衡与非功能约束**：架构取舍、备选方案、安全与鉴权隔离边界、限流/超时/降级规则（Explanation + Reference）
  6. **部署与外部依赖**：部署拓扑、运维入口、构建/启动/健康检查命令与外部服务依赖清单（How-to + Reference）
  7. **Known Gaps / Assumptions**：未核验模块、外部依赖黑盒与待确认假设

### 2.2 `backend_api`（后端服务与接口档案，固定 9 章）

- **主象限**：Reference ｜ **辅象限**：Explanation、How-to
- **适用场景**：后端微服务交接、API 契约交付、接口与数据模型联合评审
- **固定章节顺序**（字段与示例格式严格对齐 [api_doc_spec.md](./api_doc_spec.md)）：
  1. **服务概述（Overview）**：服务名称、版本、Base URL、技术栈与上下游依赖（Reference）
  2. **认证与授权（Authentication & Authorization）**：认证协议、Token 获取与刷新流程（Notion 配 `/archify` `sequence` 图；Markdown 配原生 `mermaid` `sequenceDiagram`）、角色权限矩阵（Reference + Explanation）
  3. **API 接口参考（API Reference）**：按资源分组；每端点含 Method/Path/Status、参数表、请求/成功/错误示例与 cURL（Reference）
  4. **错误码对照（Error Code Reference）**：统一错误信封结构、按 HTTP 状态分组的业务错误码表（Reference）
  5. **核心内部逻辑（Internal Logic）**：关键业务分支、幂等、并发控制或状态机（Notion 配 `/archify` `workflow` / `lifecycle` 图；Markdown 配原生 `mermaid` `flowchart` / `stateDiagram-v2` + 输入/判断/输出/副作用文字说明）（Explanation）
  6. **数据库结构（Database Schema）**：核心表结构、列类型与约束、索引策略（Notion 配 `/archify` `erd` 图；Markdown 配原生 `mermaid` `erDiagram`）（Reference）
  7. **性能、限流与异步任务（Performance, Rate Limiting & Async Jobs）**：限流阈值、超时配置、分页策略、缓存 TTL 与队列消费者行为（Reference）
  8. **版本变更记录（Version Changelog）**：注明比对基线，按新增/变更/弃用/移除/Breaking Changes 分类（Reference）
  9. **Known Gaps / Assumptions**：未核验端点、缺失示例或未阅读代码区

### 2.3 `topic_handoff`（专题交接与专项文档，固定 6 章）

- **主象限**：Explanation / How-to（按专题性质选定，不混写） ｜ **辅象限**：Reference
- **适用场景**：单模块重构交接、特定故障域排查手册、认证/支付/任务调度等专题交接
- **固定章节顺序**：
  1. **交接范围与前置条件**：专题目标、适用版本或提交基线、前置权限与环境依赖、Explicit Out of Scope（Explanation）
  2. **代码入口与核心模块索引（真实路径/符号）**：入口文件、关键类/函数符号、目录职责与调用起点索引（Reference）
  3. **核心流程与状态机（Notion: `/archify` `workflow` / `lifecycle`；Markdown: 原生 `mermaid` `flowchart` / `stateDiagram-v2`）**：关键流程分支、状态迁移、副作用与失败回退路径（Explanation）
  4. **本地运行、配置项与验证命令**：配置项默认值与生效边界（Reference）及可复制执行的启动/测试/验证命令（How-to，拆分子章节不混写）
  5. **已知风险、排障路径与待办**：高频故障定位步骤、日志/指标观察点、回滚手段与后续待办（How-to + Reference）
  6. **Known Gaps / Assumptions**：未覆盖边界、未实测环境条件与待确认假设

---

## 3. 文档深度分级（`depth`）

| 深度档位 | 覆盖要求 | 图表与示例密度 | 适用场景 |
| --- | --- | --- | --- |
| **`full_handoff`（完整交接版）** | 覆盖全部适用章节；`backend_api` 须覆盖全部公开端点、完整参数表、至少 1 个成功响应 + 1 个典型错误响应 + cURL；非平凡逻辑必须图文并茂 | 完整配图（`text_first` 除外）；复杂逻辑同时给出输入、分支条件、输出与副作用 | 团队交接、正式评审、核心服务归档 |
| **`standard`（标准说明版）** | 保留完整章节骨架；可合并次要补充条目；代表性端点给出完整请求/响应示例，其余端点保留完整参数契约 | 关键链路配图（`text_first` 除外） | 日常研发同步、迭代模块说明 |
| **`quick_overview`（快速概览版）** | 保留骨架定位并明示裁剪项；聚焦核心链路、入口清单与主要约束，不冒充完整交接文档 | 依 `diagram_density` 决定（`text_first` 时不出图；否则仅保留 1 张总览图） | 快速上手、高层对齐、评审前预读 |

---

## 4. `Known Gaps / Assumptions` 规范

1. 凡无法从已读源码、配置、测试或用户上下文直接证实的细节，一律写入本章，禁止用猜测补全正文。
2. 每条缺口必须包含三要素：**缺失项**（具体符号/端点/配置）、**已核查范围**（读过哪些文件仍未找到）、**影响或待确认动作**。
3. 若所有章节均已通过源码与工具实测确认，保留章节并写明「本次交付覆盖的源码与配置均已核验，暂无未确认缺口」。

---

## 5. 克制表达与去空话清单（`unslop` + 工程写作）

撰稿与自检阶段必须执行以下检查：

1. **事实先于修辞**：写具体文件名、符号名、flag、配置键和实测数字；删除「显著提升性能」「优雅解耦」「提供强大支撑」等无事实空话。
2. **句子简短直接**：单句只表达一个意思；使用主动语态，明确动作执行者（如「`AuthMiddleware` 校验 Bearer JWT」），不用被动模糊表述。
3. **禁用 AI 套话与连接词**：删去「值得注意的是」「综上所述」「不仅如此，还……」「作为……的基石」等模板句；避免无根据的「从 X 到 Y」修辞。
4. **标点与排版克制**：中文引用使用「」或直引号（`"`/`'`），不使用长破折号（U+2014）替代句号或冒号，不使用装饰性 emoji；标题使用简洁句子形式。
5. **诚实标注不确定性**：允许在证据不足时标注「待确认」或「仅基于静态代码推断（未实测运行时）」。
