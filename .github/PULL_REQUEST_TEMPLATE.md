## Change Summary
- **Affected spirit / subsystem:** (`hamuul` / `ursoc` / `ashamane` / `ghanir` / `elune` / `anzu` / `malorne` / `tortolla` / `ysera`)
- **Problem solved:**
- **Red-Green evidence (if applicable):**

## Mandatory Binary Checklist (`PASS / FAIL`)
- [ ] `python hamuul.py ghanir` passes **7/7 gates** (including `ruff` 0 errors and `gitleaks` 0 leaks).
- [ ] Zero external Python runtime dependencies added.
- [ ] Zero secrets, personal data, or hardcoded local paths.
- [ ] If `GEMINI.md` was modified, it remains strictly `< 550` tokens.
- [ ] If this is a security/logic fix, a regression test was added to `harness2/tests/`.
