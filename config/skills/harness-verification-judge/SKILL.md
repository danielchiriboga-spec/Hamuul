---
name: harness-verification-judge
description: >-
  Pre-delivery quality gate for Hamuul based on 2-stage review (Spec Compliance
  and Quality/Red-Green), Chain of Verification (CoVe) with direct Skip-Level
  evidence, and a verifiable binary PASS/FAIL checklist before merging or shipping.
---

# Hamuul Verification Gate (Reflection + CoVe + Binary Checklist)

Mandatory exit gate before merging `share` Swarm workspaces or delivering code, architecture, or critical assets. Replaces subjective self-scoring with reproducible binary checks.

---

## 1. Two-Stage Review (`Spec Compliance` -> `Quality + Red-Green + Skip-Level`)
Before running the binary gate, execute these two sequential stages in strict order:
1. **Stage 1 — Spec Compliance:** Verify the diff fulfills 100% of requested acceptance criteria (or `design_draft.md`) with no out-of-scope edits while respecting `EXPERIENCE.md` and any local overlay.
2. **Stage 2 — Quality, Security & Red-Green:** For fixes or new logic, require test evidence reproducing the failure before the change (*red*) and passing afterward (*green*), verifying direct (*Skip-Level*) evidence on disk/terminal (paths, versions, `share` diffs, real outputs).
3. **Deliverable Shape Boundary & `KEEP_BASE`:** The harness improves *how* the agent works and never alters the exact format/fields/structure requested by the user; when comparing skill/prompt variants (*Propose-Probe-Compose*), keeping the base (`KEEP_BASE`) is valid when the variant shows no proven gain.
4. **Strict rule:** Any unverified claim must be declared openly; a fabricated path or result forces `FAIL`.

---

## 2. Verifiable Binary Gate (`PASS / FAIL`)
A technical deliverable passes (`PASS`) **only if all 4 checks are `PASS`** (if one does not apply, document why):

| Check | Objective `PASS` Criterion | Veto (`FAIL`) |
| :--- | :--- | :--- |
| **1. Tests & Execution** | Test suite / `check_all.py` run after the final edit with exit `0`. | Failed, stale, or unexecuted tests. |
| **2. Security & Linters** | `0` secrets (`gitleaks`), `0` lint errors (`ruff`), HITL and `guard.py` respected. | Exposed secret, blocking alert, or unapproved Red HITL action. |
| **3. Factual Accuracy (CoVe)** | All reported paths, commands, and metrics exist and match real output. | Any missing file, invented figure, or unsupported claim. |
| **4. Scope & Clean Diff** | Diff reviewed with no regressions or leftover temporary files. | Unrequested edits, stray temp files, or collateral breakage. |

> **External rubrics:** Numeric scores (`0-100`) are used only when a project overlay defines an explicit external rubric—never as technical self-scoring by the model.

### Closing
- **`FAIL`:** return targeted feedback to the executor; propose a diff to `EXPERIENCE.md` if recurring.
- **`PASS`:** authorize merge/delivery; if a reusable winning pattern emerged, propose a diff to `## Winning Patterns` in `EXPERIENCE.md` (always with human approval).
