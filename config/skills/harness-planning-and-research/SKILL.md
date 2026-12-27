---
name: harness-planning-and-research
description: >-
  On-demand milestone planning (Gantt Planner) and structured research synthesis
  (Research Brief) for Hamuul. Produces clear schedules (only for multi-milestone
  initiatives) and verified dossiers feeding the Elephant agent before
  design_draft.md.
---

# Hamuul Planning & Research (Gantt Planner + Research Brief)

Modular skill activated on demand by `harness-router` when an initiative requires deep upfront research or multi-week milestone coordination.

---

## 1. Research & Synthesis (`research_brief.md`)
Before designing solutions for new markets, APIs, regulations, or technologies, produce a concise dossier (`research_brief.md`) with 5 mandatory blocks:
1. **Core Question & Scope:** Which decision the research must unblock.
2. **Verified Findings (with sources):** Concrete facts with verified URLs, files, or citations (CoVe-ready).
3. **Gaps & Uncertainties:** What could NOT be confirmed and which assumptions need validation.
4. **Project Implications:** Impact on compliance, cost, architecture, or schedule.
5. **Executive Recommendation:** Suggested path in 3-5 lines for the Elephant agent.

---

## 2. Planning & Breakdown (`gantt-planner`, multi-milestone only)
For projects with multiple dependent phases, produce a structured Markdown plan (and a Mermaid `flowchart LR` diagram if visual timeline helps):

| ID | Phase / Milestone | Owner / Agent | Depends On | Est. Duration | Verifiable Deliverable | Critical Path |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| `M1` | Research & Brief | `research` | - | 1 day | `research_brief.md` | Yes |
| `M2` | EGM Design | `elephant` + `goldfish` | `M1` | 1 day | `design_draft.md` (`APPROVED`) | Yes |
| `M3` | DAG Wave Execution | `swarm` (`share`) | `M2` | 2-3 days | Code + passing tests | Yes |
| `M4` | CoVe/Binary Gate + HITL | `harness-verification-judge` | `M3` | 0.5 days | Binary `PASS` + human OK | Yes |

### Gantt Planner Rules
- Every task must have **one verifiable deliverable** and explicit dependencies (compatible with `depends_on` in `harness-swarm-orchestrator`).
- Always mark the **critical path** and **Red HITL checkpoints**.
