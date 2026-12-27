# Security Policy — Hamuul

Mechanical security (`PreToolUse` allowlist-first, Win32/NT/ADS path normalization, and anti-PII DLP) is the core of **Hamuul**. We welcome responsible reports of bypasses and vulnerabilities.

## What to Report
- **`guard.py` bypasses:** any reproducible `PreToolUse` JSON payload returning `"allow"` when it should return `"deny"` (secret access) or `"force_ask"` (mutating commands, sensitive PSDrives, Git magic pathspecs, or governance edits).
- **`pii_guard.py` leaks:** unredacted real-world secret formats, ReDoS vectors, or `restore_pii()` evasion.
- **Integrity / Concurrency:** corruption or race conditions in `guard_audit.jsonl`, `.governance_lease`, or `knowledge_index.py`.

## How to Report
1. For exploitable vulnerabilities affecting real installations, use **GitHub Security Advisories** (*Security -> Report a vulnerability*) instead of opening a public Issue.
2. Include: exact file and line number, reproducible payload/PoC, actual vs. expected result, and Python/OS version.
3. **Never** include real keys, tokens, or personal data in reports (use synthetic examples only).
