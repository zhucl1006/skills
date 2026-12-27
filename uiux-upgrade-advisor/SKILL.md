---
name: uiux-upgrade-advisor
description: "UI/UX design skill advisor and product interface upgrade planner. Use when surveying open-source UI/UX agent skills, choosing project-level UI/UX skills for a codebase, diagnosing an existing product's UI/UX, or creating a phased, test-safe UI upgrade plan."
---

Guide the user from **live open-source UI/UX skill discovery** to **project-level skill installation** and a **phased, test-safe UI/UX upgrade roadmap**.

Keep actual UI/UX design skills **project-scoped** (installed inside `<project>/.agents/skills/` or the target agent's project directory) so each product uses only the 2–3 skills matching its stack and aesthetic without polluting global context.

## Mode Routing

Determine which mode(s) the user needs; chain them in order when doing a full assessment:

1. **Survey** — User asks for current popular open-source UI/UX skills or wants to refresh rankings.
2. **Diagnose & Recommend** — User points to a project (or describes one) and wants a tailored skill stack + UI/UX audit.
3. **Plan & Execute** — User picks a skill stack and wants installation steps, a phased upgrade roadmap, and executable prompts.

## Step 1: Survey Live Skills (Survey mode or when rankings are needed)

1. Run the deterministic fetcher [scripts/fetch_uiux_skills.py](./scripts/fetch_uiux_skills.py) via authenticated `gh` CLI (avoids anonymous GitHub API 403 rate limits). Resolve the script from this skill's directory first (`scripts/fetch_uiux_skills.py` / `<skill_dir>/scripts/fetch_uiux_skills.py`), falling back to the default global install path (`~/.agents/skills/uiux-upgrade-advisor/scripts/fetch_uiux_skills.py`):
   ```bash
   python3 <skill_dir>/scripts/fetch_uiux_skills.py --search
   # When running from the skill directory:
   # python3 scripts/fetch_uiux_skills.py --search
   # Default global install fallback:
   # python3 ~/.agents/skills/uiux-upgrade-advisor/scripts/fetch_uiux_skills.py --search
   ```
   Omit `--search` for a fast check of baseline repos only; add `--query "<keyword>"` (optionally with `--no-baseline --min-stars 100 --limit 5`) for a domain-specific lookup (e.g. `flutter`, `mobile`, `shadcn`, `motion`).
2. Read [references/skill-matrix.md](./references/skill-matrix.md) to classify results into the 5 archetypes and check compatibility rules.

**Completion criterion:** Every reported star count comes from the script's live output (with date noted), and candidates are grouped by problem solved rather than listed flat.

## Step 2: Diagnose Target Project (when a codebase path is given)

Run a single aggregated read-only inspection against `<project_root>` before recommending any skill:

1. **Stack & styling**: Read frontend `package.json` (or `pubspec.yaml` / `Package.swift`), Tailwind/CSS/theme/token configs, and list frontend `src/` files.
2. **Guardrails & repo constraints**: Read `AGENTS.md` / `CLAUDE.md` (note line-count caps, branch/PR policies, build/typecheck/E2E gates, and DOM hygiene rules).
3. **Visual evidence**: Locate existing screenshots (e.g. `docs/screenshots/`, `tests/e2e/artifacts/`, Storybook/preview images) and inspect 3–5 representative screens with `read_file` (medium resolution). If no screenshots exist, infer layout/styling structure from key page components.

**Completion criterion:** Diagnosis cites concrete file paths and observable visual/structural gaps across: Design Tokens/theming, data-viz/component polish, information hierarchy, interaction states, and existing test/CI guardrails.

## Step 3: Recommend a Conflict-Free Project-Level Stack

Consult [references/skill-matrix.md](./references/skill-matrix.md) and compose **2–3 complementary skills** (never stack two competing style-direction skills):

- **1 Foundation / Direction skill** (design system + tokens)
- **1 Critique / Polish skill** (incremental visual refinement without breaking logic)
- **0–1 Platform / Craft add-on** (Web guidelines, motion/micro-interactions, or Apple HIG)

Present the primary recommendation plus 1 concise alternative if trade-offs exist (e.g., greenfield vs. legacy reskin, brand `DESIGN.md` vs. algorithmic DB).

**Completion criterion:** Each recommended skill has a clear role, zero overlap with siblings, and exact project-scoped install commands.

## Step 4: Deliver Phased Upgrade Plan & Execution Guide

Read [references/upgrade-playbook.md](./references/upgrade-playbook.md) and tailor the 4-phase plan to the project's actual files and gates:

- **Phase 0 — Project-level install on an isolated branch**: Exact `cd <project>` + `npx skills add ...` commands, keeping `AGENTS.md` lean.
- **Phase 1 — Design Tokens & visual backbone**: Target the exact theme/CSS/chart-wrapper files that lift global consistency first.
- **Phase 2 — High-leverage shared components**: Name the 2–4 shared UI primitives/widgets whose upgrade cascades across all screens.
- **Phase 3 — Screen-by-screen critique, polish & regression gate**: Pair real screenshots with iterative critique/polish commands and the repo's exact build/typecheck/E2E checks.

Include ready-to-paste kickoff prompts from [references/upgrade-playbook.md](./references/upgrade-playbook.md) adapted to the user's product domain and ask whether to execute Phase 0 now or hand off to a fresh workspace session.

**Completion criterion:** Every phase references concrete project paths, preserves existing tests/guardrails, and ends with an explicit verification command.
