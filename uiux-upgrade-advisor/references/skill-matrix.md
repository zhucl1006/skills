# UI/UX Open-Source Skills Matrix & Selection Rules

> Baseline catalog (verified via GitHub API; run `scripts/fetch_uiux_skills.py` for live star counts and emerging repos).

## 1. The Five Archetypes

| Archetype | Role | Representative Repos | Best For |
| :--- | :--- | :--- | :--- |
| **A. Design Intelligence & Multi-Format Engines** | Generate structured design system (`MASTER.md`), palettes, typography, stack rules | `nextlevelbuilder/ui-ux-pro-max-skill`, `alchaincyf/huashu-design`, `google-labs-code/stitch-skills` | Greenfield apps, uncertain visual direction, cross-stack UI, or multi-format deliverables (prototypes/decks/graphics) |
| **B. Anti-AI-Slop Direction** | Replace generic AI layouts with intentional art direction & visual checks | `anthropics/skills` (`frontend-design`), `Leonxlnx/taste-skill`, `Nutlope/hallmark` | Marketing sites, landing pages, consumer products needing strong visual identity |
| **C. Brand `DESIGN.md` Libraries** | Drop proven top-tier brand design systems (Linear/Stripe/Vercel/Raycast) directly into repo | `VoltAgent/awesome-design-md`, `VoltAgent/awesome-claude-design`, `bergside/awesome-design-skills` | Teams that want immediate top-tier SaaS/tool aesthetics without inventing a brand system |
| **D. Critique, Polish & Legacy Reskin** | Incrementally audit, critique, and refine existing UI without breaking business logic or E2E | `pbakaus/impeccable`, `heydamir/unslop`, `oil-oil/oil-ui` | Existing codebases, vibe-coded prototypes, strict E2E repos needing safe surgical polish |
| **E. Design Engineering, Motion & Platform Craft** | Micro-interactions, accessibility, WCAG/DTCG gates, native platform guidelines | `emilkowalski/skills`, `vercel-labs/agent-skills` (`web-design-guidelines`), `Dammyjay93/interface-design`, `jakubkrehel/skills`, `ibelick/ui-skills`, `dickwu/apple-design-skill`, `Jakubantalik/transitions.dev`, `plugin87/ux-ui-agent-skills` | Production polish, data-dense SaaS/BI, mobile/desktop HIG compliance, strict accessibility gates |

## 2. Conflict-Free Composition Rule

Always pick **at most 1 Foundation/Direction skill** per project. Stacking multiple direction skills (`ui-ux-pro-max` + `taste-skill` + `hallmark` + `huashu-design`) creates contradictory styling rules and wastes context.

Recommended formula: **1 Foundation/Direction + 1 Critique/Polish + 0–1 Craft/Platform Add-on**.

## 3. Scenario-to-Stack Matrix

| Product Type / Stage | Recommended Stack | Why It Fits |
| :--- | :--- | :--- |
| **SaaS / BI / Admin Dashboard (existing codebase)** | `nextlevelbuilder/ui-ux-pro-max-skill` + `pbakaus/impeccable` *(or `VoltAgent/awesome-design-md` + `Dammyjay93/interface-design` + `pbakaus/impeccable`)* | Establishes semantic tokens + chart/table system, then polishes existing screens incrementally without breaking E2E |
| **SaaS / Tool App (from scratch, want Linear/Stripe look)** | `VoltAgent/awesome-design-md` (1 chosen `DESIGN.md`) + `Dammyjay93/interface-design` + `vercel-labs/agent-skills` (`web-design-guidelines`) | Locks visual DNA on day 1, prevents cross-session drift, enforces Web/a11y baseline |
| **Landing Page / Official Website / Consumer Web** | `Leonxlnx/taste-skill` (or `Nutlope/hallmark`) + `emilkowalski/skills` | Strong art direction + motion/micro-interaction polish |
| **Legacy / Vibe-Coded App Reskin (keep logic intact)** | `heydamir/unslop` + `pbakaus/impeccable` | 9-pass structured redline cleanup followed by targeted `/polish` and `/audit` |
| **Mobile / Cross-Platform Desktop (Flutter / RN / Tauri / Electron / Swift)** | `nextlevelbuilder/ui-ux-pro-max-skill` + `dickwu/apple-design-skill` | Cross-stack layout/tokens paired with Apple HIG review |
| **Strict Enterprise Design System / WCAG 2.2** | `plugin87/ux-ui-agent-skills` + `vercel-labs/agent-skills` | Machine-enforced DTCG tokens and build-failing accessibility gates |
| **Multi-Format Product & Visual Assets (Web + Prototypes + PPTX + Social)** | `alchaincyf/huashu-design` | HTML-native multi-deliverable workflow with 3-direction selection gate |

## 4. Project-Level Installation Patterns

Install inside the target project root so skills stay scoped to that repo:

```bash
cd <project_root>

# Standard skills.sh CLI (select "Project" scope when prompted)
npx skills add <owner>/<repo>
npx skills add <owner>/<repo> --skill <specific-skill-name>

# Or GitHub CLI extension (if installed)
gh skill install <owner>/<repo>
```

For `DESIGN.md`-based repos (e.g. `VoltAgent/awesome-design-md`), download only the single chosen brand file into `<project_root>/DESIGN.md` rather than cloning the whole repository.
