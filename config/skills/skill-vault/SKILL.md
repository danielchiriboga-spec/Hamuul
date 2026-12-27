---
name: skill-vault
description: >-
  On-demand search and manager for the extended skill catalog in the global
  vault (~/.gemini/skills_vault/). Finds any specialty via SQLite FTS5 (BM25),
  reads its SKILL.md directly without bloating context, or activates it
  temporarily in a project.
---

# Hamuul Skill Vault (On-Demand Global Vault)

Keeps ~350+ specialty skills out of active project context while keeping them indexed in `~/.gemini/skills_vault/` for millisecond local lookup with zero idle token cost.

---

## When to Activate
- When a task requires a **technical, design, infrastructure, or domain specialty** outside the currently active skills.
- **Never** on trivial Fast-Path `direct` queries.

---

## 1-Command Usage Flow

1. **Search the vault (local BM25, < 50 ms):**
   ```powershell
   python ~/.gemini/skills_vault/skill_vault.py search "<topic or keywords>" --top 5
   ```
2. **One-off use (recommended — zero duplicate files):**
   - Take the exact `path` returned by search and read `SKILL.md` directly with `read_file` to apply its instructions for that task.
3. **Recurring use in a project (activate):**
   ```powershell
   python ~/.gemini/skills_vault/skill_vault.py activate <skill-name> --target "<project_path>"
   ```
4. **Clean up when no longer needed (return to vault):**
   ```powershell
   python ~/.gemini/skills_vault/skill_vault.py deactivate <skill-name> --target "<project_path>"
   ```
   *(Core harness skills are protected and cannot be moved out of the active folder).*
5. **View index status / stats:**
   ```powershell
   python ~/.gemini/skills_vault/skill_vault.py stats
   ```
