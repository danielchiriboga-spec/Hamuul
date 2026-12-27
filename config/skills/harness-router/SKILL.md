---
name: harness-router
description: >-
  Semantic Router, Socratic Interviewer (Clarification-First), and Domain-to-Spec
  translator for Hamuul. Automatically selects the optimal execution path
  (direct, subagent, swarm, egm+swarm) and removes ambiguity before design or
  coding.
---

# Hamuul Semantic Router, Clarification-First & Domain-to-Spec

Entry gate for Hamuul: prevents over-engineering on simple tasks and rework on ambiguous or complex ones. For installed plugin links (`customization://`), slash commands, and style shortcuts, load [references/catalog.md](./references/catalog.md) on demand.

---

## 1. Semantic Router

| Route | Criterion | Action |
| :--- | :--- | :--- |
| **`direct`** | Quick question, fast read, or minor 1-file edit with no architecture/production impact. | **Fast-Path:** reply or edit in 1 turn skipping `EXPERIENCE.md`, EGM, Swarm, and heavy QA. |
| **`subagent`** | Scoped but read-intensive task, research, or single specialty. | Delegate to 1 `invoke_subagent` (`flash`/`flash_lite` by default). |
| **`swarm`** | 2+ independent parallel fronts without critical architecture/production changes. | Activate `swarm` under `harness-swarm-orchestrator` (only if selected mode permits). |
| **`egm+swarm`** | Architecture, production code, DB schemas, critical automations, or deploys. | `governance-egm` -> `APPROVED_BY_GOLDFISH` -> parallel execution & `harness-verification-judge`. |

### 1-Click Mode Selector & Quota Awareness
- **Startup rule:** On any new non-trivial task (if the user did not specify a mode and it is not `direct`), present a 1-click `ask_question` selector first:
  1. `(Recommended) Normal (Balanced)` — standard flow, support subagents on `flash`/`flash_lite`, notify before scaling to `swarm`.
  2. `Saver Mode (Low Quota)` — zero `swarm`, minimal reads/tool calls, `flash`/`flash_lite` subagents only, no EGM except critical risk, and notify when alternating models helps.
  3. `Boost / Deep Mode (EGM + Swarm)` — `harness-advanced-reasoning` + `governance-egm` + DAG `swarm` + `harness-verification-judge`.
- **Immediate triggers (no prompt):** if the user already specified the mode (`"saver mode"`, `"low quota"`, `"normal"`, `"/boost"`, `"/teamwork"`, `"/plan"`) or shared `Usage < 25%`, apply directly.
- **Quota transparency:** agents cannot see `Context Window` or `Usage` percentages; before launching `swarm` or after closing a heavy milestone, remind the user in 1 line to check `Usage`.

### Plugin Lifecycle (1 Click)
- **Enable:** when a non-trivial task needs a disabled plugin, provide its `[Name](customization://<dir>)` link (see [references/catalog.md](./references/catalog.md)); never emit `<plugin-card>` for already-installed plugins.
- **Disable:** when finishing a task that used a plugin—or once if heavy idle plugins are active (`vercel-plugin`, `canva`, `supabase`, `firebase`, `google-cloud-developer`, `chrome-devtools-plugin`)—remind in 1 line to disable it via `customization://<dir>`.

### On-Demand Skills
- Extensive roadmap/research -> `harness-planning-and-research`
- Complex architectural/risk decision -> `harness-advanced-reasoning`
- Filtered lookup over large memory -> `harness-knowledge-graph`
- Specialty outside active skills -> `skill-vault` (`python ~/.gemini/skills_vault/skill_vault.py search "<topic>"`)
- Design vs. code drift / READMEs -> `egm-drift-report` / `egm-bootstrap`
- Technical block or mobile relay -> `harness-unstuck`

---

## 2. Clarification-First & 1-Click Options
- Under high ambiguity (open-ended goal, missing constraints, or irreversible impact), pause design and ask 2-4 surgical questions via `ask_question`.
- Present all actionable mode/command/next-step offers (**never** in `direct`) via `ask_question` (exception: `/compact`, triggered by the user in the UI).
- **Radical honesty:** if a proposal has logical flaws, unnecessary risk, or a simpler path, state it upfront before designing or coding.

---

## 3. Domain-to-Spec Translator
For complex **non-architectural** tasks (without EGM), summarize in 5 verifiable points before executing:
1. **Problem & expected outcome** (how success is measured).
2. **Domain constraints** (`EXPERIENCE.md` rules and local overlay).
3. **Inputs, outputs & affected files** (exact paths).
4. **Initial HITL level** (Green / Yellow / Red).
5. **Verifiable acceptance criteria** (objective commands or tests).

*(For architecture or production tasks covered by `governance-egm`, go straight to **Phase 1 — Elephant** in `design_draft.md` to avoid duplicating summaries).*
