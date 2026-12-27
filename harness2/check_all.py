"""Autonomous fail-closed verification suite for Hamuul.

Runnable from any directory:
    python ~/.gemini/harness2/check_all.py
"""

from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

GLOBAL_DIR = Path(os.environ.get("HARNESS_GLOBAL_DIR", str(Path.home() / ".gemini"))).resolve()
CFG_DIR = GLOBAL_DIR / "config"
H2_DIR = GLOBAL_DIR / "harness2"
METRICS_FILE = H2_DIR / "metrics.jsonl"
MIN_UNIT_TESTS = 30

# Detect absolute Windows/macOS/Linux user paths and local user env vars (case-insensitive)
PORTABILITY_LEAK_RE = re.compile(
    r"(?:[A-Za-z]:[\\/]+Users[\\/]+|/(?:Users|home)/|%USERPROFILE%|\$env:USERPROFILE)[^\s'\"\\/]*",
    re.IGNORECASE,
)
GITLEAKS_BYPASS_RE = re.compile(r"gitleaks:allow", re.IGNORECASE)
YAML_FM_RE = re.compile(r"^---\r?\n.*?name:\s*\S+.*?description:.*?\r?\n---", re.DOTALL)

PORTABLE_SKILLS = [
    "governance-egm",
    "harness-advanced-reasoning",
    "harness-continuous-learner",
    "harness-knowledge-graph",
    "harness-minimal-core",
    "harness-planning-and-research",
    "harness-router",
    "harness-swarm-orchestrator",
    "harness-unstuck",
    "harness-verification-judge",
    "skill-vault",
]


def _find_gitleaks() -> str | None:
    found = shutil.which("gitleaks")
    if found:
        return found
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        pkg_root = Path(local_app) / "Microsoft" / "WinGet" / "Packages"
        if pkg_root.is_dir():
            for exe in pkg_root.glob("Gitleaks*/**/gitleaks.exe"):
                if exe.is_file():
                    return str(exe)
    return None


def _collect_versioned_files() -> list[Path]:
    found: set[Path] = set()
    base_files = [
        GLOBAL_DIR / "GEMINI.md",
        CFG_DIR / "EXPERIENCE.md",
        CFG_DIR / "EXPERIENCE_ARCHIVE.md",
        CFG_DIR / "hooks.json",
    ]
    for p in base_files:
        if p.is_file():
            found.add(p.resolve())

    for sname in PORTABLE_SKILLS:
        sfile = CFG_DIR / "skills" / sname / "SKILL.md"
        if sfile.is_file():
            found.add(sfile.resolve())
        refs = sfile.parent / "references"
        if refs.is_dir():
            for r in refs.glob("*.md"):
                if r.is_file():
                    found.add(r.resolve())

    for p in H2_DIR.rglob("*"):
        if (
            p.is_file()
            and "__pycache__" not in p.parts
            and ".ruff_cache" not in p.parts
            and p.suffix not in {".pyc", ".jsonl", ".sqlite", ".tmp", ".lock"}
        ):
            found.add(p.resolve())

    if (GLOBAL_DIR / ".git").exists():
        res = subprocess.run(
            ["git", "ls-files"],
            cwd=str(GLOBAL_DIR),
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            for rel in res.stdout.splitlines():
                fp = (GLOBAL_DIR / rel.strip()).resolve()
                if fp.is_file():
                    found.add(fp)

    return sorted(found)


def gate_global_hygiene() -> tuple[bool, str]:
    errors: list[str] = []
    gem = GLOBAL_DIR / "GEMINI.md"
    if not gem.is_file():
        return False, "Missing GEMINI.md"
    gem_tok = len(gem.read_text(encoding="utf-8")) // 4
    if gem_tok >= 550:
        errors.append(f"GEMINI.md exceeds 550 tokens ({gem_tok})")

    exp = CFG_DIR / "EXPERIENCE.md"
    if not exp.is_file():
        errors.append("Missing config/EXPERIENCE.md")
    else:
        exp_lines = len(exp.read_text(encoding="utf-8").splitlines())
        exp_bytes = exp.stat().st_size
        if exp_lines > 150 or exp_bytes > 15360:
            errors.append(f"EXPERIENCE.md exceeds 150L/15KB ({exp_lines}L / {exp_bytes}B)")

    for sname in PORTABLE_SKILLS:
        sfile = CFG_DIR / "skills" / sname / "SKILL.md"
        if not sfile.is_file():
            errors.append(f"Missing global skill: {sname}")
            continue
        if not YAML_FM_RE.match(sfile.read_text(encoding="utf-8")):
            errors.append(f"Invalid YAML frontmatter in {sname}")

    hooks_json = CFG_DIR / "hooks.json"
    if not hooks_json.is_file():
        errors.append("Missing config/hooks.json (required)")
    else:
        try:
            data = json.loads(hooks_json.read_text(encoding="utf-8"))
            hg = data.get("harness-guard")
            if not isinstance(hg, dict) or hg.get("enabled", True) is False:
                errors.append("hooks.json: harness-guard missing or disabled")
            else:
                pre = hg.get("PreToolUse")
                if not isinstance(pre, list) or not pre:
                    errors.append("hooks.json: PreToolUse is empty")
                else:
                    matcher = str(pre[0].get("matcher", ""))
                    rx = re.compile(matcher)
                    for req_tool in ("run_command", "read_file", "write_file", "manage_task", "call_mcp_tool", "read_resource"):
                        if not rx.fullmatch(req_tool):
                            errors.append(f"hooks.json: matcher does not cover {req_tool}")
        except (ValueError, re.error) as exc:
            errors.append(f"Invalid hooks.json: {exc}")

    pf_cfg = H2_DIR / "promptfooconfig.global.yaml"
    if not pf_cfg.is_file():
        errors.append("Missing promptfooconfig.global.yaml")
    elif pf_cfg.read_text(encoding="utf-8").count("- description:") < 8:
        errors.append("promptfooconfig.global.yaml has fewer than 8 cases")

    pf_act = H2_DIR / "promptfooconfig.actions.yaml"
    if not pf_act.is_file():
        errors.append("Missing promptfooconfig.actions.yaml")
    elif pf_act.read_text(encoding="utf-8").count("- description:") < 7:
        errors.append("promptfooconfig.actions.yaml has fewer than 7 cases")

    for path in _collect_versioned_files():
        if path.name in {"check_all.py", "hooks.json", "install.ps1"}:
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        if GITLEAKS_BYPASS_RE.search(txt):
            errors.append(f"Forbidden gitleaks:allow directive in {path.name}")
        if path.name not in {"test_guard.py", "test_pii.py"}:
            found = sorted(set(PORTABILITY_LEAK_RE.findall(txt)))
            if found:
                errors.append(f"Hardcoded local path in {path.name}: {found}")

    if errors:
        return False, "; ".join(errors)
    return True, f"GEMINI={gem_tok}tok SKILLS={len(PORTABLE_SKILLS)} HOOKS_SCHEMA=OK"


def gate_standalone_imports() -> tuple[bool, str]:
    code = (
        f"import sys; sys.path.insert(0, {str(H2_DIR)!r}); "
        f"sys.path.insert(0, {str(H2_DIR / 'hooks')!r}); "
        "import pii_guard, knowledge_index, guard; "
        "print('IMPORTS_OK')"
    )
    res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=False)
    ok = res.returncode == 0 and "IMPORTS_OK" in res.stdout
    return ok, (res.stdout.strip() or res.stderr.strip())


def gate_unit_tests() -> tuple[bool, str]:
    res = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(H2_DIR / "tests"), "-v"],
        cwd=str(H2_DIR),
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    combined = (res.stdout + "\n" + res.stderr).strip()
    m = re.search(r"Ran\s+(\d+)\s+tests?", combined)
    ran = int(m.group(1)) if m else 0
    if res.returncode != 0:
        last = combined.splitlines()[-1][:110] if combined else f"exit={res.returncode}"
        return False, f"unittest failed ({ran} tests): {last}"
    if ran < MIN_UNIT_TESTS:
        return False, f"Insufficient tests: {ran} < {MIN_UNIT_TESTS} required"
    return True, f"Ran {ran} adversarial tests OK"


def gate_hook_canary() -> tuple[bool, str]:
    """Run the real hooks.json command from an external neutral temporary directory."""
    hooks_json = CFG_DIR / "hooks.json"
    if not hooks_json.is_file():
        return False, "Missing hooks.json"
    data = json.loads(hooks_json.read_text(encoding="utf-8"))
    cmd = data["harness-guard"]["PreToolUse"][0]["hooks"][0]["command"]

    probes = [
        ("deny_env_utf8", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/Á❌/.env"}}}, "deny"),
        ("ask_gemini_write", {"toolCall": {"name": "write_file", "args": {"Path": str(GLOBAL_DIR / "GEMINI.md"), "Content": "x"}}}, "force_ask"),
        ("ask_remove_item", {"toolCall": {"name": "run_command", "args": {"CommandLine": "Remove-Item important.db"}}}, "force_ask"),
        ("ask_manage_task", {"toolCall": {"name": "manage_task", "args": {"Action": "send_input", "Input": "rm -rf /"}}}, "force_ask"),
        ("deny_mcp_env", {"toolCall": {"name": "call_mcp_tool", "args": {"Arguments": {"path": "x/.env"}}}}, "deny"),
        ("allow_git_status", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git status --short"}}}, "allow"),
    ]

    with tempfile.TemporaryDirectory() as neutral_cwd:
        audit_tmp = Path(neutral_cwd) / "canary_audit.jsonl"
        env = {**os.environ, "HARNESS_GUARD_LOG": str(audit_tmp), "HARNESS_GLOBAL_DIR": str(GLOBAL_DIR)}
        for label, payload, expected in probes:
            res = subprocess.run(
                cmd,
                shell=True,
                cwd=neutral_cwd,
                input=json.dumps(payload, ensure_ascii=False),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                timeout=10,
                check=False,
            )
            if res.returncode != 0:
                return False, f"Canary {label} failed exit={res.returncode}: {res.stderr.strip()[:80]}"
            try:
                got = json.loads(res.stdout).get("decision")
            except ValueError:
                return False, f"Canary {label} non-JSON stdout: {res.stdout.strip()[:80]}"
            if got != expected:
                return False, f"Canary {label} returned {got!r} (expected {expected!r})"

    return True, f"Real canary ({len(probes)}/6 probes from external CWD) OK"


def gate_knowledge_graph() -> tuple[bool, str]:
    py = sys.executable
    script = str(H2_DIR / "knowledge_index.py")
    build = subprocess.run([py, script, "--build", "--root", str(CFG_DIR)], capture_output=True, text=True, timeout=30, check=False)
    if build.returncode != 0:
        return False, f"Build failed: {(build.stderr or build.stdout).strip()[:100]}"
    query = subprocess.run([py, script, "--query", "Vercel", "--root", str(CFG_DIR)], capture_output=True, text=True, timeout=30, check=False)
    if query.returncode != 0:
        return False, f"Query failed: {query.stderr.strip()[:100]}"
    try:
        qdata = json.loads(query.stdout)
    except ValueError:
        return False, "Query returned non-JSON output"
    if qdata.get("count", 0) < 1:
        return False, "FTS5 query 'Vercel' returned 0 hits (possible truncation)"
    return True, f"{build.stdout.strip()} | FTS5('Vercel')={qdata['count']}"


def gate_cmd(cmd: list[str], cwd: Path | None = None, timeout: int = 30) -> tuple[bool, str]:
    try:
        res = subprocess.run(cmd, cwd=str(cwd or H2_DIR), capture_output=True, text=True, timeout=timeout, check=False)
    except FileNotFoundError:
        return False, f"Tool not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return False, f"Timeout ({timeout}s): {cmd[0]}"
    out = (res.stdout.strip() or res.stderr.strip()).splitlines()
    summary = out[-1][:110] if out else f"exit={res.returncode}"
    return res.returncode == 0, summary


def gate_gitleaks_versioned() -> tuple[bool, str]:
    gl_bin = _find_gitleaks()
    if not gl_bin:
        return False, "gitleaks is not installed (mandatory FAIL)"
    tracked = _collect_versioned_files()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = Path(tmp)
        for src in tracked:
            try:
                rel = src.relative_to(GLOBAL_DIR)
            except ValueError:
                continue
            dst = tmp_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return gate_cmd([gl_bin, "detect", "--no-git", "--source", str(tmp_root), "--redact", "--exit-code", "1"])


def _record_metrics(passed: int, total: int, duration_s: float, gate_results: dict[str, bool]) -> None:
    gem = GLOBAL_DIR / "GEMINI.md"
    exp = CFG_DIR / "EXPERIENCE.md"
    entry = {
        "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "passed": passed,
        "total": total,
        "duration_s": round(duration_s, 3),
        "gemini_tokens": len(gem.read_text(encoding="utf-8")) // 4 if gem.is_file() else 0,
        "experience_lines": len(exp.read_text(encoding="utf-8").splitlines()) if exp.is_file() else 0,
        "experience_bytes": exp.stat().st_size if exp.is_file() else 0,
        "gates": gate_results,
    }
    try:
        if METRICS_FILE.is_file() and METRICS_FILE.stat().st_size > 1024 * 1024:
            os.replace(METRICS_FILE, METRICS_FILE.with_name("metrics.prev.jsonl"))
        with METRICS_FILE.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as exc:
        print(f"[WARN] Could not write metrics.jsonl: {exc}", file=sys.stderr)


def main() -> int:
    ruff_bin = shutil.which("ruff")
    py_candidates = [
        p for p in H2_DIR.rglob("*.py")
        if "__pycache__" not in p.parts and ".ruff_cache" not in p.parts
    ]
    if (GLOBAL_DIR / "hamuul.py").is_file():
        py_candidates.append(GLOBAL_DIR / "hamuul.py")
    py_files = [str(p) for p in sorted(set(py_candidates))]

    checks: list[tuple[str, Callable[[], tuple[bool, str]]]] = [
        ("1. Global Hygiene, Hooks Schema & Portability", gate_global_hygiene),
        ("2. Standalone Imports (harness2 + hooks)", gate_standalone_imports),
        ("3. Adversarial Tests (guard + pii + index)", gate_unit_tests),
        ("4. Real PreToolUse Hook Canary (external CWD)", gate_hook_canary),
        ("5. Atomic Knowledge Graph + FTS5 Query", gate_knowledge_graph),
        (
            "6. Ruff Linter (all Hamuul .py files)",
            (lambda: gate_cmd([ruff_bin, "check", "--no-cache", "--config", str(H2_DIR / "ruff.toml"), *py_files]))
            if ruff_bin
            else (lambda: (False, "ruff is not installed (mandatory FAIL)")),
        ),
        ("7. Gitleaks (all tracked files + git ls-files)", gate_gitleaks_versioned),
    ]

    print("=" * 78)
    print("CHECK_ALL :: HAMUUL AUTONOMOUS GATE (FAIL-CLOSED)")
    print("=" * 78)
    t0 = time.perf_counter()
    passed = 0
    gate_results: dict[str, bool] = {}
    for label, fn in checks:
        ts = time.perf_counter()
        try:
            ok, detail = fn()
        except Exception as exc:
            ok, detail = False, f"ERROR: {type(exc).__name__}: {exc}"
        dt = time.perf_counter() - ts
        tag = "PASS" if ok else "FAIL"
        gate_results[label] = ok
        if ok:
            passed += 1
        print(f"[{tag}] {label:<48} ({dt:.2f}s) | {detail}")

    total_dt = time.perf_counter() - t0
    _record_metrics(passed, len(checks), total_dt, gate_results)
    print("-" * 78)
    print(f"GLOBAL SUMMARY: {passed}/{len(checks)} gates PASS in {total_dt:.2f}s")
    print("=" * 78)
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
