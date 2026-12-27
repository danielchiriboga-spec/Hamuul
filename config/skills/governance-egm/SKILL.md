---
name: governance-egm
description: >-
  Pre-implementation design and audit protocol (Elephant-Goldfish Model) for
  Hamuul. Applies to architecture, production code, DB schemas, or deploys: a
  context-rich Elephant writes design_draft.md and a stateless Goldfish audits it
  before any edits.
metadata:
  model: inherit
---

# Governance Protocol: Elephant-Goldfish Model (EGM)

## When It Applies (and When NOT)
- **Applies:** new architecture, production changes, DB schemas, critical automations, or deploys.
- **Does NOT apply:** `direct` questions, minor text/doc edits, exploratory scripts, or trivial 1-file fixes.
- **Honesty rule:** the EGM gate is disciplined in the agent (and verifiable in review/CI); never stamp a trivial draft or empty stub.

---

## Single EGM Flow (3 Phases)

### Phase 1: Elephant Mode (Context-Rich Design)
1. **Pre-Flight:** Read `EXPERIENCE.md` (or query via `harness-knowledge-graph`) and the `Domain-to-Spec` brief from `harness-router`. For high-risk choices, support with `harness-advanced-reasoning`.
2. **Constraint:** Write zero final production code during the draft.
3. **Deliverable (`design_draft.md`):** Must start with `STATUS: DRAFT` and include 5 substantive sections:
   - `## 1. Objective & Scope` (what it solves and what is out of scope)
   - `## 2. Architecture & Affected Files` (exact paths and components)
   - `## 3. Logic & Data Flow` (step-by-step and error handling)
   - `## 4. Security & Compliance` (permissions, secrets, local overlay if any)
   - `## 5. Acceptance Criteria` (verifiable commands and tests)

### Phase 2: Goldfish Mode (Stateless Audit — Single Flow)
The auditor is spawned **with zero prior memory** (`history=[]` / no `fork`), receiving only `design_draft.md` and referenced files:
- **Light EGM (medium change or scoped refactor):** Run `egm-design` + `egm-implementation-readiness` in parallel (official `egm` plugin), adding `egm-zoom-out` if over-engineering risk exists.
- **Deep EGM (major architecture or high risk):** Run the full `egm` plugin circuit (`egm-design`, `egm-implementation-readiness`, `egm-codebase-details`, `egm-comprehension`, `egm-synthesizer`).
- **Single fallback (when `egm` plugin is disabled):** Launch 1 `research` subagent on `flash` covering all 3 filters (Comprehension, Risks/Edge Cases, and Implementation Readiness).

### Phase 3: Resolution, Stamp & Post-Mortem
- **On blocking findings (`FAIL`):** Elephant revises `design_draft.md`; after **3 failures** (`>= 3`), escalate to **Red HITL**. If a reusable pattern emerges, propose a diff to `EXPERIENCE.md`.
- **On approval (`PASS`):** Update `design_draft.md` header to `STATUS: APPROVED_BY_GOLDFISH`, create a Git snapshot, and release execution.
