# Phased UI/UX Upgrade Playbook & Prompt Templates

Apply this 4-phase workflow to upgrade any existing or new software product without breaking functionality, tests, or repo governance.

## Guardrails Before Touching Code

1. **Isolate work**: Create a dedicated feature branch (never edit directly on `main`).
2. **Respect repo rules**: Check `AGENTS.md` / `CLAUDE.md` constraints (e.g., file line limits, lint/typecheck commands, E2E test selectors, DOM/CSV hygiene rules). Do not bloat `AGENTS.md` with skill content; project skills in `.agents/skills/` auto-discover.
3. **Preserve behavior & test selectors**: Keep existing interactive roles, labels, `data-testid`s, and data contracts intact during visual upgrades unless explicitly refactoring tests together.

---

## The 4-Phase Roadmap

### Phase 0: Project-Level Setup
- Create a working branch (e.g. `git checkout -b feat/uiux-upgrade`).
- Install only the selected 2–3 skills at **project scope** (`<project>/.agents/skills/`).
- Capture baseline screenshots of 3–5 core screens (if not already present) so before/after quality is verifiable.

### Phase 1: Design System Backbone (Highest Global Leverage)
- Generate a persistent project spec (`docs/design-system/MASTER.md` or root `DESIGN.md`).
- Define semantic CSS variables / theme tokens (`--surface-*`, `--text-*`, `--border-*`, `--accent-*`, semantic status colors) covering every mode the app supports (Light / Dark / TV / Embedded).
- If the product includes charts or data tables (ECharts / Recharts / TanStack Table), centralize a shared theme wrapper first—data-viz styling lifts perceived quality across the whole product immediately.
- **Gate**: Run project build + typecheck.

### Phase 2: High-Leverage Shared Components
- Upgrade 2–4 shared components that appear on nearly every screen:
  - Navigation shell / sidebar (icons, active states, grouping rhythm)
  - KPI / Metric / Summary cards (`tabular-nums`, concise secondary metadata, clean deltas)
  - Filter bar / Form primitives (consistent control heights, segmented controls, compact banners)
  - Modal / Drawer / Table density & empty/loading/error states
- **Gate**: Run project build + typecheck + unit tests.

### Phase 3: Screen-by-Screen Critique, Polish & Verification
- Feed real rendered screenshots of each core screen into the agent.
- Run structured critique & polish loop (e.g. with `impeccable`):
  1. `/critique` — list hierarchy, spacing, alignment, contrast, and density defects.
  2. `/polish` (plus `/simplify` or `/bolder` as needed) — fix defects in bounded diffs.
  3. `/audit` (or `web-design-guidelines` / `apple-design-skill`) — check a11y, keyboard flow, responsive breakpoints, dark/light contrast.
- **Gate**: Run full repo build + typecheck + E2E suite; update baseline screenshots if maintained in repo.

---

## Ready-to-Paste Kickoff Prompts

### Prompt 1 — Establish Design System (Phase 1)
> 使用已安装的 UI/UX 设计技能，结合当前项目代码与业务定位（【填写产品类型，如：多租户企业级 BI / 桌面效率工具】），先产出一份持久化设计规范写入 `docs/design-system/MASTER.md`：
> 1. 明确视觉基调、语义色彩 Token（覆盖【填写所有主题/模式，如：浅色/暗黑/嵌入态】）、字号与字重阶梯（数字启用 `tabular-nums`）、间距与圆角规则；
> 2. 若包含图表/表格组件，给出统一的商业级图表主题配置规范；
> 3. 先输出规范与待改文件清单供我确认，确认后再修改样式配置，且严格遵守项目 `AGENTS.md` 的全部工程与测试红线。

### Prompt 2 — Build or Upgrade a Module with Complete UI States (Phase 2)
> 严格遵循 `docs/design-system/MASTER.md`（或 `DESIGN.md`）改造/实现【填写组件或页面路径】。要求：
> 1. 全部使用语义 Token 与公共原语，禁止硬编码零散色值；
> 2. 完整覆盖 5 种真实软件状态：默认态、Hover/Focus 交互态、Loading 骨架屏、Empty 空状态、Error 异常态；
> 3. 保留现有交互逻辑、字段文案与 E2E 测试定位器，改动后运行项目 build/typecheck 验证通过。

### Prompt 3 — Screenshot-Driven Critique & Polish (Phase 3)
> 附上当前页面的实际运行截图【粘贴/引用截图路径】。请先执行 `/critique` 按优先级指出视觉层级、信息密度、控件一致性、对比度与图表/表格细节问题；随后用 `/polish` 做最小侵入式精修（不破坏现有业务逻辑与测试），完成后运行项目验证门禁。
