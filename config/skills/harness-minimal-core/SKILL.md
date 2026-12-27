---
name: harness-minimal-core
description: >-
  5-step pruning, minimal-viable testing, and anti-over-engineering method for
  Hamuul: question requirements with a real owner, delete everything non-essential,
  simplify, accelerate iteration, and automate last—verifying the real critical
  path and adding back only what fails.
---

# Hamuul Minimal Core (5-Step Method & Minimal-Viable Proof)

Prevents over-engineering, ownerless legacy requirements, and premature automation. Apply **before** designing in EGM (`design_draft.md`), when refactoring/debugging, and before adding new automation layers.

---

## 1. Mandatory Protection Rules (UNTOUCHABLES — Never Prune or Weaken)
No pruning or simplification step may remove, weaken, or skip:
1. **Security, Governance, Rollback & Verification:** EGM (`governance-egm`), mechanical guard (`config/hooks.json` + `guard.py`), HITL Matrix (Green/Yellow/Red), `harness-verification-judge` (Reflection + CoVe), Git backups, and `check_all.py`.
2. **Active Project Brand/Business/Compliance Rules (if any):** Respect intact any local overlay rules registered in `EXPERIENCE.md`.
3. **Critical Memory Records:** `EXPERIENCE.md` and `EXPERIENCE_ARCHIVE.md`.

---

## 1.5 Pre-Pruning Diagnosis (*Idiot Index* & First Principles)
1. **Inefficiency Ratio (*Idiot Index*):** Compare current/proposed complexity (files, steps, layers, dependencies, tokens) against the **bare minimum** needed to solve the real problem. If inflated, trigger mandatory pruning before coding.
2. **First Principles vs. Untouchables:** Separate **Section 1 Untouchables** from **inherited bureaucracy** that can be deleted.

---

## 2. The 5-Step Method (Strict Order — Do Not Skip)
Before pruning any executable component, create a Git checkpoint (or `share` workspace).

### Step 1 — Question every requirement with a real owner
- Every requirement must have a **named person or concrete role** (never an abstract "department" or "just in case").
- Challenge legacy assumptions—even prior user or expert requests—if they add complexity without a clear owner or real problem today.

### Step 2 — Delete everything non-essential
- Cut steps, modules, flags, abstractions, scripts, or dependencies outside the real critical path (respecting Section 1 Untouchables).
- **Calibration rule (~10%):** If you never have to add back at least ~10% of what you deleted after testing, you probably did not cut enough unnecessary complexity.

### Step 3 — Simplify and optimize (only what survived Step 2)
- Never optimize or refactor a component that should have been deleted in Step 2.
- Reduce coupling, intermediate layers, and duplicate config down to a **minimal working scope**.

### Step 4 — Accelerate the iteration loop
- Speed up test/build/feedback time **only** after simplifying.
- Prioritize fast deterministic tests on the **real path actually used** (not hypothetical edge cases).

### Step 5 — Automate last (and add back only what fails)
- Automate only once the minimal flow is proven and stable in real execution.
- **Minimal-viable proof:** Run the real critical path; if something fails from a real omission, **reintroduce only the minimal piece needed** to pass—never the entire old block.

### Stop-Loss Rule (Anti-Loop in Debugging)
- If a technical fix fails **2 times in a row**, **stop incremental patches** immediately, diagnose root cause from scratch, and propose a simpler alternative before burning more quota or dirtying the diff.

---

## 3. Integration with Hamuul
- **Pre-Flight:** Consult `EXPERIENCE.md` before pruning so learned lessons are not deleted.
- **With `governance-egm`:** Elephant justifies minimal scope and exclusions in `design_draft.md`; Goldfish rejects speculative complexity.
- **With `harness-verification-judge`:** No pruning merges without Git backup and passing real-path tests.
- **Post-Mortem:** If a pruned piece proves essential and is restored, propose a diff to `EXPERIENCE.md`.
