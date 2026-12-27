# Hamuul — Control, Security, and Memory Operating System for AI Agents

[![Hamuul CI](https://github.com/danielchiriboga-spec/Hamuul/actions/workflows/ci.yml/badge.svg)](https://github.com/danielchiriboga-spec/Hamuul/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/runtime%20deps-0%20(stdlib)-2ea44f)](./hamuul.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

**Hamuul** is an autonomous, lightweight (`0` external runtime dependencies), fail-closed agent harness for operating AI agents in Antigravity (Windows 11 / PowerShell 5.1 / Python 3.12). It combines a compact constitution (`< 550` tokens), a mechanical `PreToolUse` gate (*allowlist-first*), anti-PII/secret DLP redaction, local living memory indexed with SQLite FTS5, and a 7/7 fail-closed verification suite.

---

## The 9 Spirits of Hamuul

| Command | Spirit / Entity | Form / Role | System Responsibility |
| :--- | :--- | :--- | :--- |
| **`hamuul`** | **Hamuul** | Archdruid (Core) | Central orchestrator, `GEMINI.md`, and single entry point (`harness-router`, 1-click mode selector, and capped Swarm). |
| **`hamuul ursoc`** | **Ursoc** | Bear Form (Guardian) | Mechanical `PreToolUse` security (`guard.py` allowlist-first, Win32/NT/ADS/hardlink normalization, SHA-256 audit log), DLP (`pii_guard.py`), and `~/.secrets` NTFS boundary. |
| **`hamuul ashamane`** | **Ashamane** | Cat Form (Feral) | Fast direct execution (*Fast-Path*), `ruff` linting, 5-step minimal pruning (`harness-minimal-core`), and 2-failure *Stop-Loss* rule. |
| **`hamuul ghanir`** | **G'Hanir** | Mother Tree (Restoration) | 7/7 health gate (`check_all.py`), automatic log rotation, corrupt SQLite index self-healing, and fallback recovery (`harness-unstuck`). |
| **`hamuul elune`** | **Elune** | Moonkin (Balance) | Governance & reasoning: *Elephant-Goldfish* design audits (`governance-egm`), planning, *Tree of Thoughts*, and on-demand `customization://` plugins. |
| **`hamuul anzu`** | **Anzu** | Swift Flight Form | Portable distribution, 1-command installer (`install.ps1`), multi-environment portability checks, and GitHub Actions CI. |
| **`hamuul malorne`** | **Malorne** | Travel Form (White Stag) | Living memory (`EXPERIENCE.md`), atomic local SQLite FTS5 BM25 index (`knowledge_index.py`), and on-demand skill vault (`skill-vault`). |
| **`hamuul tortolla`** | **Tortolla** | Ancient Turtle | Git snapshots, state backup, and temporary maintenance window (`.governance_lease` `<= 15 min`). |
| **`hamuul ysera`** | **Ysera** | Emerald Dream | 48 adversarial unit tests (`test_guard.py`, `test_pii.py`), external 6/6 real canary, Promptfoo evals (`global` + `actions`), and *dry-run* simulations. |

---

## Quick Install (Windows 11 / PowerShell 5.1)

```powershell
git clone https://github.com/danielchiriboga-spec/Hamuul.git hamuul
cd hamuul
.\install.ps1
```

The installer:
1. Backs up any existing `~/.gemini` skills/harness into `~/.gemini/backups/pre-install-<timestamp>`.
2. Resolves the absolute `python.exe` path (preventing `python.cmd` hijacking in `cmd.exe`).
3. Copies the core and 11 portable skills into `~/.gemini` without overwriting your existing `EXPERIENCE.md` or secrets.
4. Writes `config/hooks.json` in UTF-8 without BOM.
5. Creates `~/.secrets` with exclusive user-only NTFS ACL (`icacls`).
6. Runs `check_all.py` and requires **7/7 PASS**.

---

## CLI Usage

```powershell
python hamuul.py status              # Show all 9 spirits and their roles
python hamuul.py ghanir              # Run the 7/7 fail-closed health gate
python hamuul.py ursoc               # Run the Guardian security test suite
python hamuul.py malorne --build     # Rebuild the atomic SQLite FTS5 index
python hamuul.py malorne --query "Vercel"
python hamuul.py ysera               # Run all 48 adversarial tests
python hamuul.py ysera validate      # Validate both Promptfoo eval suites
python hamuul.py tortolla lease 10   # Enable temporary maintenance lease (10 min)
```

---

## 7/7 Fail-Closed Verification Gate
1. **Global Hygiene & Portability:** `GEMINI.md < 550` tokens, `EXPERIENCE.md <= 150L/15KB`, 11 skills with valid YAML frontmatter, `hooks.json` schema, `0` hardcoded user paths.
2. **Standalone Imports:** `pii_guard`, `knowledge_index`, and `guard` load with zero external dependencies.
3. **48 Adversarial Tests:** Win32/NT/ADS/PSDrive/Git magic pathspec bypasses, SHA-256 audit concurrency, unique rotation, temporary lease, AWS/PEM/JWT secrets, and session-nonced PII.
4. **Real `PreToolUse` Canary:** 6 probes executing the exact `hooks.json` command from an external temporary working directory.
5. **Atomic Knowledge Graph + FTS5:** exclusive-locked build, SQLite integrity check, and live BM25 query.
6. **Ruff Linter:** `0` lint errors across all Python files.
7. **Gitleaks:** `0` leaked secrets across all tracked files.
