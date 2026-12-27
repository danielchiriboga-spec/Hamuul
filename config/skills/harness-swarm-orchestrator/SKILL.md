---
name: harness-swarm-orchestrator
description: >-
  Swarm orchestrator integrated with Hamuul. Guides agents to invoke the native
  `swarm` tool (subordinate to the mode selected in harness-router) when a task
  requires parallel work, multiple specialties, or isolated Elephant-Goldfish
  (EGM) audits.
---

# Hamuul Swarm Orchestrator (Controlled Swarm)

Integrates Antigravity's native **Swarm (`swarm`)** capability within the **Hamuul** framework.

---

## 1. Mode Precedence & When to Activate
**Precedence rule:** `harness-swarm-orchestrator` is always subordinate to the mode chosen in `harness-router`:
- **Saver Mode:** `swarm` is **frozen (`0` workers)**.
- **Normal:** max **3 concurrent workers**, notifying before scaling.
- **Boost:** max **5 concurrent workers**.

Activate `swarm` (when mode allows) when the task meets at least one criterion:
1. **True parallelism (2+ independent fronts):** Frontend + backend, multiple modules/files, broad refactors, or parallel dev + testing.
2. **EGM Protocol (Elephant-Goldfish):** Architecture, production code, DB schemas, or deploys requiring strict separation between the context-rich designer (`elephant`) and a 100% *stateless* auditor (`goldfish`).
3. **Multidisciplinary production:** Tasks combining creation, security audit, QA, and optimization simultaneously.

**When NOT to use `swarm`:** Direct questions, quick reads, Saver Mode, or simple 1-2 file edits.

---

## 2. Operational Rules under Hamuul

### A. Setup, Visibility & DAG (`depends_on`)
1. Before adding the first workers, name the swarm with `swarm(action="title", title="...")`.
2. Write `.system_generated/swarm/plan.json` structuring tasks as a **DAG (Directed Acyclic Graph)** by waves:
   - Group independent workers in **Wave 1** (`depends_on: []`) for true parallelism.
   - Declare explicit `depends_on` in briefs and `plan.json`; do not launch **Wave 2** until upstream nodes pass verification.
   - If a node fails, block only its dependent branch while independent fronts continue.

### B. Workspace Isolation & Context Budget
- **Author workers (editing code, creating files, building):** always use `workspace: "share"` (independent working copy) or `"branch"` (isolated clone).
- **Reader/auditor workers (QA, Compliance, Goldfish, researchers):** keep `workspace: "inherit"`.
- **Context budget:** keep each `brief` concise (`<= 1,500` tokens of relevant context), passing only needed files/rules or filtered `harness-knowledge-graph` hits.

### C. Project Inheritance vs. Goldfish Isolation & Pre-Merge Gate
- **Regular workers:** Every public `brief` must state: (1) owned files/scope and "done" criterion, and (2) Pre-Flight duty to read `EXPERIENCE.md` (and any active local overlay).
- **`goldfish` worker (EGM):** Spawn **without `fork`** (clean history) to audit **only** `design_draft.md` and referenced files across 3 filters (Comprehension, Risks/Edge Cases, Implementation Readiness).
- **Pre-merge gate (`harness-verification-judge`):** Before merging a `share` worker into the main workspace, apply *Skip-Level* inspection (direct diff, modified files, real test output), binary `PASS/FAIL` checklist, and Red HITL where required.

### D. Living Memory Without Concurrent Corruption
- Workers must **not** write to `EXPERIENCE.md`.
- Workers report findings/patterns on the shared board; **the coordinator proposes the consolidated diff** to `EXPERIENCE.md` and writes only after human approval.

### E. Model Management & Clean Shutdown
- **Models (quota-aware):** Launch support, read, research, audit, or QA workers on `flash`/`flash_lite` by default; inherit coordinator model only for high-complexity authors or Boost mode. On quota exhaustion, use `swarm(action="model", ...)`—never `kill` + `add`.
- **Shutdown (`kill`):** Integrate/merge `share`/`branch` edits BEFORE calling `kill`, as `kill` permanently deletes the worker's workspace.

---

## 3. Recommended Swarm Patterns
| Scenario | Suggested Workers | Workspace |
| :--- | :--- | :--- |
| **Technical feature with EGM** | `elephant` (design) -> `goldfish` (stateless audit) -> `dev-1`, `dev-2` (build) + `qa` (verify) | `elephant`/`goldfish`/`qa`: `inherit`; `dev-*`: `share` |
| **Multi-angle audit** | `security`, `compliance`, `architecture` in parallel | `inherit` |
| **Batch refactor / sharded work** | Sharded group with `tasks: [...]` (`worker-1..k`) | `share` |
