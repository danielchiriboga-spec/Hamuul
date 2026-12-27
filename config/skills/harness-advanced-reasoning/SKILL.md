---
name: harness-advanced-reasoning
description: >-
  On-demand advanced strategic reasoning for Hamuul: Tree of Thoughts (ToT) to
  compare architectural alternatives and Risk Evaluation / Scenario Simulation
  (dry-run and impact matrix) coupled with EGM Filter 2.
---

# Hamuul Advanced Reasoning (Tree of Thoughts + Risk Simulation)

Modular skill activated on demand by `harness-router` or the Elephant agent before committing to a design on **complex architecture, high-risk, or irreversible decisions**.

---

## 1. Tree of Thoughts (`ToT`)
When multiple valid technical or strategic approaches exist:
1. **Generate 2-3 candidate branches** (e.g., Option A: minimal/incremental, Option B: modular/scalable, Option C: disruptive alternative).
2. **Compare each branch in a table across 4 objective criteria** (no inflated self-scoring):
   - Simplicity & maintainability
   - Scalability & performance
   - Security / compliance
   - Cost / implementation time & reversibility
3. **Prune weaker branches** and document in `design_draft.md` why the winning branch was chosen and which trade-offs were accepted.

---

## 2. Risk Evaluation & Scenario Simulation (`Risk Matrix & Dry-Run`)
Before approving critical changes in EGM Filter 2 (or any Red HITL action):

### A. Pre-Execution Risk Matrix
| Risk | Likelihood (L/M/H) | Impact (L/M/H) | Concrete Mitigation | Rollback Plan |
| :--- | :---: | :---: | :--- | :--- |
| Data overwrite / loss | - | - | Git snapshot + `workspace: "share"` | `git checkout -- <file>` / `git revert` |
| API quota / rate limits | - | - | Batching, backoff, cache | Safe fallback (`flash`) |
| Secret leak / compliance | - | - | `gitleaks` + `guard.py` + `pii_guard.py` | Pre-merge gate (`check_all.py`) |

### B. Simulation (*What-If* / *Dry-Run*)
- Simulate at least **2 adverse scenarios** (*worst-case*: empty/corrupt input, network/permission failure, concurrency) before writing code.
- Whenever `--dry-run`, `--check`, or temporary-directory testing exists, run it before mutating real data.
