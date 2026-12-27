"""Hamuul — Unified CLI orchestrator for the AI agent ecosystem.

Usage:
    python hamuul.py [status|ursoc|ashamane|ghanir|elune|anzu|malorne|tortolla|ysera] [args...]
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
H2_DIR = ROOT / "harness2"
CFG_DIR = ROOT / "config"

SPIRITS: list[tuple[str, str, str]] = [
    ("hamuul", "Archdruid (Core)", "Central orchestrator, GEMINI.md, and mode router"),
    ("ursoc", "Bear Form (Guardian)", "PreToolUse security (guard.py), DLP (pii_guard.py), and .secrets"),
    ("ashamane", "Cat Form (Feral)", "Fast direct execution, Ruff linting, and minimal pruning"),
    ("ghanir", "Mother Tree (Restoration)", "7/7 health gate (check_all.py), log rotation, and self-healing"),
    ("elune", "Moonkin (Balance)", "EGM (Elephant/Goldfish), advanced reasoning, and plugins"),
    ("anzu", "Swift Flight Form", "Portable packaging, distribution check, and installer"),
    ("malorne", "White Stag (Travel)", "Living memory EXPERIENCE.md and atomic SQLite FTS5 index"),
    ("tortolla", "Ancient Turtle", "Git snapshots, state backup, and temporary lease (<=15 min)"),
    ("ysera", "Emerald Dream", "Adversarial tests (48 tests), Canary, and Promptfoo validation"),
]


def _run(cmd: list[str], env_extra: dict[str, str] | None = None) -> int:
    env = {**os.environ, "HARNESS_GLOBAL_DIR": str(ROOT), **(env_extra or {})}
    return subprocess.run(cmd, cwd=str(ROOT), env=env, check=False).returncode


def cmd_status() -> int:
    print("HAMUUL :: AI Agent Control, Security & Memory Ecosystem")
    print("=" * 72)
    for name, form, role in SPIRITS:
        print(f"  {name:<10} | {form:<30} | {role}")
    print("=" * 72)
    return 0


def cmd_ursoc(rest: list[str]) -> int:
    if rest and rest[0] == "pii":
        return _run([sys.executable, str(H2_DIR / "pii_guard.py"), *rest[1:]])
    return _run([sys.executable, "-m", "unittest", "discover", "-s", str(H2_DIR / "tests"), "-p", "test_guard.py", "-v"])


def cmd_ashamane() -> int:
    ruff = shutil.which("ruff")
    if not ruff:
        print("[ERROR] ruff is not installed in PATH.", file=sys.stderr)
        return 1
    return _run([ruff, "check", "--no-cache", "--config", str(H2_DIR / "ruff.toml"), str(ROOT)])


def cmd_ghanir() -> int:
    return _run([sys.executable, str(H2_DIR / "check_all.py")])


def cmd_elune() -> int:
    skills = sorted(p.parent.name for p in (CFG_DIR / "skills").glob("*/SKILL.md"))
    print(f"ELUNE :: Active governance & reasoning skills ({len(skills)}):")
    for s in skills:
        print(f"  - {s}")
    return 0


def cmd_malorne(rest: list[str]) -> int:
    args = rest or ["--build"]
    return _run([sys.executable, str(H2_DIR / "knowledge_index.py"), *args, "--root", str(CFG_DIR)])


def cmd_ysera(rest: list[str]) -> int:
    if rest and rest[0] == "validate":
        rc1 = _run(["npx.cmd" if os.name == "nt" else "npx", "--yes", "promptfoo@latest", "validate", "-c", str(H2_DIR / "promptfooconfig.global.yaml")])
        rc2 = _run(["npx.cmd" if os.name == "nt" else "npx", "--yes", "promptfoo@latest", "validate", "-c", str(H2_DIR / "promptfooconfig.actions.yaml")])
        return 0 if (rc1 == 0 and rc2 == 0) else 1
    return _run([sys.executable, "-m", "unittest", "discover", "-s", str(H2_DIR / "tests"), "-v"])


def cmd_tortolla(rest: list[str]) -> int:
    if rest and rest[0] == "lease":
        try:
            mins = int(rest[1]) if len(rest) > 1 else 10
        except ValueError:
            print("[ERROR] Lease duration must be an integer between 1 and 15 minutes.", file=sys.stderr)
            return 1
        if not (1 <= mins <= 15):
            print("[ERROR] Temporary lease must be between 1 and 15 minutes.", file=sys.stderr)
            return 1
        lease = ROOT / ".governance_lease"
        if lease.is_symlink() or (lease.exists() and os.stat(lease).st_nlink > 1):
            print("[ERROR] .governance_lease is a symlink or hardlink; write blocked.", file=sys.stderr)
            return 1
        lease.write_text(str(int(time.time()) + mins * 60), encoding="utf-8")
        print(f"TORTOLLA :: .governance_lease active for {mins} min.")
        return 0
    return _run(["git", "status", "--short"])


def cmd_anzu() -> int:
    print("ANZU :: Portability and distribution integrity check")
    return _run([sys.executable, str(H2_DIR / "check_all.py")])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hamuul", description="Hamuul CLI orchestrator")
    parser.add_argument(
        "spirit",
        nargs="?",
        default="status",
        choices=["status", "ursoc", "ashamane", "ghanir", "elune", "anzu", "malorne", "tortolla", "ysera"],
        help="Spirit / subsystem to invoke",
    )
    parser.add_argument("rest", nargs=argparse.REMAINDER, help="Additional arguments for the subsystem")
    ns = parser.parse_args(argv)

    dispatch = {
        "status": lambda: cmd_status(),
        "ursoc": lambda: cmd_ursoc(ns.rest),
        "ashamane": lambda: cmd_ashamane(),
        "ghanir": lambda: cmd_ghanir(),
        "elune": lambda: cmd_elune(),
        "anzu": lambda: cmd_anzu(),
        "malorne": lambda: cmd_malorne(ns.rest),
        "tortolla": lambda: cmd_tortolla(ns.rest),
        "ysera": lambda: cmd_ysera(ns.rest),
    }
    return dispatch[ns.spirit]()


if __name__ == "__main__":
    raise SystemExit(main())
