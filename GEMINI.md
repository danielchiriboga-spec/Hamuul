# Hamuul Global Protocol (Antigravity)

Neutral global base; any local workspace overlay stacks on top.

## 1. Entry, Mode, Quota & Plugins (`hamuul`)
- **Fast-Path `direct` (`ashamane`):** Quick question or minor 1-file edit with no architecture/production impact -> 1 turn without `EXPERIENCE.md`, EGM, Swarm, or QA.
- **1-Click Mode Selector:** For non-trivial tasks without an explicit mode, use `ask_question`: **Normal**, **Saver**, or **Boost (EGM+Swarm)**.
- **Quota & Plugins (`elune`):** Support subagents on `flash`/`flash_lite`; **Saver Mode** freezes `swarm` and minimizes tool calls. Use `customization://<dir>` to toggle plugins on/off.
- Under high ambiguity apply `Clarification-First` (`ask_question`). On-demand skills: `harness-minimal-core`, `harness-planning-and-research`, `harness-advanced-reasoning`, `harness-knowledge-graph`, `skill-vault`, `harness-unstuck`.

## 2. Living Memory (`malorne`)
- **Pre-Flight:** On complex tasks consult `EXPERIENCE.md` (or `harness-knowledge-graph`).
- **Post-Mortem (`/learn`/corrections):** Propose a diff and write only with approval to `EXPERIENCE.md` and the affected `SKILL.md`. Archive older entries in `EXPERIENCE_ARCHIVE.md` at `>150L`/`15 KB`.

## 3. EGM, Swarm, HITL & Verification (`ursoc` / `ghanir` / `ysera`)
- **EGM (`elune`):** Architecture, DB schemas, production, deploys, or `guard.py`/`hooks.json` require `design_draft.md` (`STATUS: APPROVED_BY_GOLDFISH`), even in **Saver Mode** (`0` `swarm` workers).
- **HITL (`ursoc`):** *Allowlist-first* (`hooks.json`+`guard.py`). **Green** (read/tests), **Yellow** (workspace), **Red** (confirmation: mutating cmds, production, deletions, secrets/costs, `~/.gemini/`, or `>=3` Goldfish failures).
- **Swarm & Exit:** `harness-swarm-orchestrator` by mode (`share` authors, `inherit` auditors, max `3`/`5`) + `harness-verification-judge`.

## 4. Radical Honesty, Stop-Loss & Plan B
- **Zero fluff/sycophancy:** Call out risks directly; declare anything unverified.
- **Stop-Loss:** After 2 consecutive fix failures, stop patching and diagnose root cause.
- **1-Click UX (non-`direct`):** Use `ask_question` (never run `/compact`). On legitimate blocks apply `harness-unstuck`.
