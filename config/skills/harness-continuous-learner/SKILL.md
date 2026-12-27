---
name: harness-continuous-learner
description: >-
  Living memory and maintenance protocol for Hamuul. Records verified corrections
  and lessons into EXPERIENCE.md and SKILL.md on milestone close or /learn,
  enforces deterministic pruning (150 lines / 15 KB), and applies quota awareness.
---

# Harness Continuous Learner (Living Memory & Maintenance)

Defines how operational memory (`EXPERIENCE.md` and `SKILL.md`) is updated without relying on background daemons or bloating context.

## 1. When It Triggers (Real Behavior)
No background daemon rewrites rules autonomously; the agent **proposes a diff and writes only with human approval** (mechanically enforced by `config/hooks.json` -> `guard.py`) in 3 moments:
1. **Pre-Flight (complex tasks or local rules):** Read `EXPERIENCE.md` (or query via `harness-knowledge-graph` when large).
2. **After user correction or resolved technical failure:** Identify root cause and propose a concise, verifiable rule for `EXPERIENCE.md` and the affected `SKILL.md`.
3. **On `/learn` or reusable milestone close:** Consolidate the lesson on disk and verify with `python ~/.gemini/harness2/check_all.py` and `python ~/.gemini/harness2/knowledge_index.py --build --root ~/.gemini/config`.

## 2. Pruning, Compaction & Quota Awareness
- **`EXPERIENCE.md` threshold:** When exceeding **150 lines** or **15 KB**, archive older entries in `EXPERIENCE_ARCHIVE.md` keeping the header and the **latest 20 entries** (`0` external tokens).
- **Chat compaction (`/compact`):** Agents cannot run `/compact`; after a major milestone or `~40` steps, suggest in 1 line that the user run `/compact`.
- **Lightweight lookup:** When memory grows, use `harness-knowledge-graph` (`knowledge_index.py --query`) to inject only relevant nodes.
- **Shared quota traffic light (agents cannot read the UI quota panel):**
  - `Instructions and tools > 20K` -> disable idle plugins/MCP via `customization://<dir>`.
  - `Conversation > 60K-80K` -> run `/compact` or open a new chat.
  - `Usage 5h / Weekly < 25%` -> switch to **Saver Mode** (zero `swarm`, minimal tool calls, `flash` subagents) or alternate models.
- **Preventive reminder:** Before launching a `swarm` or after a heavy milestone, remind the user in 1 line to check `Usage`; after finishing a task that used a plugin, remind in 1 line to disable it via `customization://<dir>`.

## 3. Evidence Format & Component Cost Hierarchy
- **Mandatory triad in `EXPERIENCE.md`:** Every new lesson must state **`cue`** (when it applies), **`lesson`** (actionable rule), and **`evidence`** (real observed evidence). Without evidence, apply **`KEEP_BASE`** (do not modify the harness).
- **Cost hierarchy when evolving Hamuul:** `1. On-demand Skill` -> `2. Deterministic Script` -> `3. Subagent` (only when large input -> small answer) -> `4. PreToolUse Hook` -> `5. Always-on Prose` (last resort; if you add prose, cut other prose to pay for it).
