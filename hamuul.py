"""Hamuul — Orquestador CLI unificado del ecosistema de agentes.

Uso:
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
    ("hamuul", "Archidruida (Núcleo)", "Orquestador central, GEMINI.md y enrutador de modos"),
    ("ursoc", "Forma de Oso (Guardián)", "Seguridad PreToolUse (guard.py), DLP (pii_guard.py) y .secrets"),
    ("ashamane", "Forma Felina (Feral)", "Ejecución directa rápida, linting Ruff y poda mínima"),
    ("ghanir", "Árbol Madre (Restauración)", "Salud integral 7/7 (check_all.py), rotación y autocuración"),
    ("elune", "Lechúcico Lunar (Equilibrio)", "EGM (Elefante/Goldfish), razonamiento avanzado y plugins"),
    ("anzu", "Forma de Vuelo Presto", "Empaquetado portable, verificación de distribución e instalador"),
    ("malorne", "Ciervo Blanco (Terrestre)", "Memoria viva EXPERIENCE.md e índice atómico SQLite FTS5"),
    ("tortolla", "Antiguo Tortuga", "Snapshots Git, respaldo de estado y lease temporal (<=15 min)"),
    ("ysera", "Sueño Esmeralda", "Pruebas adversariales (47 tests), Canario y validación Promptfoo"),
]


def _run(cmd: list[str], env_extra: dict[str, str] | None = None) -> int:
    env = {**os.environ, "HARNESS_GLOBAL_DIR": str(ROOT), **(env_extra or {})}
    return subprocess.run(cmd, cwd=str(ROOT), env=env, check=False).returncode


def cmd_status() -> int:
    print("HAMUUL :: Ecosistema de Control y Seguridad para Agentes IA")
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
        print("[ERROR] ruff no está instalado en PATH.", file=sys.stderr)
        return 1
    return _run([ruff, "check", "--no-cache", "--config", str(H2_DIR / "ruff.toml"), str(ROOT)])


def cmd_ghanir() -> int:
    return _run([sys.executable, str(H2_DIR / "check_all.py")])


def cmd_elune() -> int:
    skills = sorted(p.parent.name for p in (CFG_DIR / "skills").glob("*/SKILL.md"))
    print(f"ELUNE :: Skills de gobernanza y razonamiento activas ({len(skills)}):")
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
            print("[ERROR] La duración del lease debe ser un entero entre 1 y 15 minutos.", file=sys.stderr)
            return 1
        if not (1 <= mins <= 15):
            print("[ERROR] El lease temporal debe estar entre 1 y 15 minutos.", file=sys.stderr)
            return 1
        lease = ROOT / ".governance_lease"
        if lease.is_symlink() or (lease.exists() and os.stat(lease).st_nlink > 1):
            print("[ERROR] .governance_lease es un symlink o hardlink; escritura bloqueada.", file=sys.stderr)
            return 1
        lease.write_text(str(int(time.time()) + mins * 60), encoding="utf-8")
        print(f"TORTOLLA :: .governance_lease activo por {mins} min.")
        return 0
    return _run(["git", "status", "--short"])


def cmd_anzu() -> int:
    print("ANZU :: Verificación de portabilidad e integridad para distribución")
    return _run([sys.executable, str(H2_DIR / "check_all.py")])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hamuul", description="Orquestador CLI de Hamuul")
    parser.add_argument(
        "spirit",
        nargs="?",
        default="status",
        choices=["status", "ursoc", "ashamane", "ghanir", "elune", "anzu", "malorne", "tortolla", "ysera"],
        help="Espíritu / subsistema a invocar",
    )
    parser.add_argument("rest", nargs=argparse.REMAINDER, help="Argumentos adicionales para el subsistema")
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
