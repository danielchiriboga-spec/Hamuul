# Contributing to Hamuul

Thank you for helping harden and improve **Hamuul**! This project follows a strict philosophy of **minimal complexity, zero external runtime dependencies, and fail-closed verification**.

## PR Acceptance Principles
1. **Zero external runtime dependencies:** core modules (`hamuul.py`, `guard.py`, `pii_guard.py`, `knowledge_index.py`, `check_all.py`) use only the Python 3.12 standard library + built-in SQLite FTS5.
2. **`KEEP_BASE` rule:** any change to `GEMINI.md` or skills must demonstrate real improvement and keep `GEMINI.md < 550` tokens.
3. **Component cost hierarchy:** prefer `On-demand Skill -> Deterministic Script -> PreToolUse Hook -> Always-on Prose` (last resort).
4. **Red-Green TDD:** any security or logic fix in `guard.py`, `pii_guard.py`, or `knowledge_index.py` must include a unit test in `harness2/tests/` that fails without the patch and passes with it.

## Mandatory Pre-PR Verification
Run the 7/7 fail-closed gate from the repository root:

```powershell
python hamuul.py ghanir
```

Every PR must pass **7/7 gates** (`GEMINI < 550` tok, standalone imports, full adversarial suite, 6/6 real canary, FTS5 query, `ruff` 0 errors, and `gitleaks` 0 leaks).
