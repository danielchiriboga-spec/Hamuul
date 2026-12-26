"""Guardián mecánico PreToolUse para Hamuul (Ursoc) (Antigravity hooks.json).

Contrato oficial (stdout JSON):
  {"decision": "allow" | "deny" | "force_ask", "reason": "..."}
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

if hasattr(sys.stdin, "reconfigure"):
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

GLOBAL_DIR = Path(os.environ.get("HARNESS_GLOBAL_DIR", str(Path.home() / ".gemini"))).resolve()
ANTIGRAVITY_INTERNAL_DIR = GLOBAL_DIR / "antigravity"

SAFE_ENV_RE = re.compile(r"\.env\.(?:example|sample|template)$", re.IGNORECASE)

# Archivos de secretos en basename o segmento normalizado (evita falsos deny en jq .key o $_.Key)
SECRET_BASENAME_RE = re.compile(
    r"^(?:"
    r"\.env(?:\.[\w.-]+)?"
    r"|[\w.-]+\.env"
    r"|env~\d+(?:\.[\w.-]+)?"
    r"|credentials(?:[\w.-]*\.json)?"
    r"|[\w.-]*credentials[\w.-]*\.json"
    r"|token[\w.-]*\.json"
    r"|service[-_]?account[\w.-]*\.json"
    r"|application_default_credentials\.json"
    r"|\.git-credentials"
    r"|id_(?:rsa|ed25519|ecdsa|dsa)(?:\.pub)?"
    r"|config\.json"
    r"|mcp_config\.json"
    r"|[A-Za-z0-9_-][\w.-]*\.(?:pem|key|p12|pfx)"
    r")$",
    re.IGNORECASE,
)

# Patrones de secretos y ofuscación directa de .env dentro de CommandLine
SECRET_CMD_RE = re.compile(
    r"(?:^|[\s'\"(/\\=:@])(?:"
    r"\.env(?:\.(?!example\b|sample\b|template\b)[\w.-]*)?"
    r"|[\w.-]+\.env"
    r"|\.`env|\.\*env|\.e\*"
    r"|env~\d+"
    r"|['\"]\.e(?:n)?['\"]\s*\+\s*['\"](?:n)?v['\"]"
    r"|credentials[\w.-]*\.json|application_default_credentials\.json|service[-_]?account[\w.-]*\.json"
    r"|token[\w.-]*\.json|\.git-credentials"
    r"|[A-Za-z0-9_-][\w.-]*\.(?:pem|key|p12|pfx)"
    r"|(?:[\\/]\.ssh[\\/]|id_(?:rsa|ed25519|ecdsa|dsa))"
    r"|(?:[\\/]\.aws[\\/]credentials)"
    r"|(?:[\\/]\.gemini[\\/]config[\\/](?:config|mcp_config)\.json)"
    r")(?=$|[\s'\")/\\,;:])",
    re.IGNORECASE,
)

# Gobernanza por nombre (incluye nombres cortos NTFS 8.3)
GOVERN_BASENAME_RE = re.compile(
    r"^(?:"
    r"gemini\.md|gemini~\d+\.md"
    r"|experience\w*\.md|experi~\d+\.md"
    r"|playbook_wins\.md|playbo~\d+\.md"
    r"|skill\.md|skill~\d+\.md"
    r"|hooks\.json|hooks~\d+\.jso?"
    r"|guard\.py|guard~\d+\.py"
    r"|check_all\.py|pii_guard\.py|knowledge_index\.py"
    r"|promptfooconfig[\w.-]*\.yaml|ruff\.toml"
    r"|python\.(?:cmd|bat|exe|com)"
    r")$",
    re.IGNORECASE,
)

# Metacaracteres de shell prohibidos en la allowlist de comandos de solo lectura
SHELL_META_RE = re.compile(r"[;&|><`\r\n]|\$\(|\$\{")

# Flags peligrosos dentro de comandos git de lectura
GIT_DANGEROUS_FLAGS_RE = re.compile(
    r"(?:^|\s)(?:-c\b|--config|--output\b|-o\b|--no-index\b|--ext-diff\b|--textconv\b|--exec\b|--upload-pack\b|-D\b|-d\b|--delete\b|-f\b|--force\b|-m\b|-M\b|--move\b|--copy\b|--set-upstream|:[!^(/\\*])",
    re.IGNORECASE,
)

# Allowlist estricta de comandos de solo lectura / diagnóstico / verificación sin efectos colaterales
SAFE_CMD_RE = re.compile(
    r"^(?:"
    r"git(?:\.exe)?\s+(?:status|diff|log|rev-parse|ls-files)(?:\s+(?:--short|--stat|--oneline|--grep\s+[A-Za-z0-9._-]+|-[A-Za-z0-9]+|[A-Za-z0-9_./\\:=-]+))*"
    r"|git(?:\.exe)?\s+branch(?:\s+(?:--list|--show-current|-a|--all|-r|--remotes|-v|-vv))*"
    r"|(?:Get-ChildItem|gci|dir|ls)(?:\s+(?!(?:-(?:Literal)?Path[:=])?['\"]?(?:Env|Variable|Function|Alias|Cert|HKCU|HKLM|WSMan):(?:\\[:*]?)?)(?:[A-Za-z0-9_./\\:*=-]+|\"[A-Za-z0-9_./\\: -]+\"|'[A-Za-z0-9_./\\: -]+'))*"
    r"|ruff(?:\.exe)?\s+check(?:\s+(?:--no-cache|--select(?:=|\s+)[A-Za-z0-9_,]+|--ignore(?:=|\s+)[A-Za-z0-9_,]+|--exit-zero|-q|--quiet|-v|--verbose|(?!-)[A-Za-z0-9_./\\:]+))*"
    r"|(?:py(?:\.exe)?\s+-3|python(?:\.exe)?)\s+-m\s+unittest\s+discover\s+-s\s+(?:tests|[A-Za-z0-9_./\\:-]+[/\\]tests)(?:\s+(?:-q|-v))*"
    r"|(?:py(?:\.exe)?\s+-3|python(?:\.exe)?)\s+[^\s]*(?:check_all|knowledge_index)\.py(?:\s+(?:--build|--query\s+['\"]?[A-Za-z0-9_.-]+['\"]?|--root\s+['\"]?[A-Za-z0-9_./\\:~$-]+['\"]?|--limit\s+\d+))*"
    r")$",
    re.IGNORECASE,
)

UI_SAFE_TOOLS = frozenset({"ask_question", "notify_user", "task_boundary", "update_focus", "update_steps"})
READ_TOOLS = frozenset({
    "read_file",
    "view_file",
    "view_file_outline",
    "view_code_item",
    "grep_search",
    "find_by_name",
    "list_dir",
})
WRITE_TOOLS = frozenset({
    "write_file",
    "edit_file",
    "write_to_file",
    "replace_file_content",
    "multi_replace_file_content",
    "apply_patch",
    "delete_file",
})
CONTENT_KEYS = frozenset({
    "content",
    "codecontent",
    "replacementcontent",
    "targetcontent",
    "replacement",
    "target",
    "old_str",
    "new_str",
    "patch",
    "diff",
    "body",
    "text",
    "message",
})


def _strip_win32_ads(path_str: str) -> str:
    """Elimina Alternate Data Streams NTFS (:stream o ::$DATA) conservando letra de unidad C:."""
    if len(path_str) >= 2 and path_str[1] == ":" and path_str[0].isalpha():
        return path_str[:2] + path_str[2:].split(":", 1)[0]
    return path_str.split(":", 1)[0]


def _strip_win32_device_prefix(path_str: str) -> str:
    upper = path_str.upper()
    if upper.startswith(("\\\\?\\UNC\\", "\\\\.\\UNC\\", "\\??\\UNC\\", "//?/UNC/")):
        return "\\\\" + path_str[8:]
    if path_str.startswith(("\\\\?\\", "\\\\.\\", "\\??\\", "//?/", "//./")):
        return path_str[4:]
    return path_str


def _normalize_candidate_path(raw: str) -> tuple[str, Path | None]:
    """Normaliza URL-encoding, file://, prefijos Win32/NT, ~, env vars, ADS y puntos finales."""
    s = raw.strip().strip("'\"")
    s = urllib.parse.unquote(s)
    low = s.lower()
    if low.startswith("file://localhost/"):
        s = s[17:]
    elif low.startswith("file:///"):
        s = s[8:]
    elif low.startswith("file://"):
        s = s[7:]
    s = re.sub(r"\$(?:HOME|env:USERPROFILE)", lambda _: str(Path.home()), s, flags=re.IGNORECASE)
    s = os.path.expandvars(os.path.expanduser(s))
    s = _strip_win32_device_prefix(s)
    s = _strip_win32_ads(s)
    if len(s) >= 3 and s[0].isalpha() and s[1] == ":" and s[2] not in ("/", "\\"):
        s = s[:2] + "/" + s[2:]
    s = s.replace("\\", "/")

    parts = [p.rstrip(" .") for p in s.split("/") if p not in ("", ".")]
    cleaned = "/".join(parts)
    try:
        resolved = Path(s).resolve(strict=False)
    except (OSError, ValueError):
        resolved = None
    return cleaned, resolved


def _is_secret_path(raw: str) -> bool:
    cleaned, resolved = _normalize_candidate_path(raw)
    candidates = [cleaned]
    if resolved is not None:
        candidates.append(str(resolved).replace("\\", "/"))

    for cand in candidates:
        if not cand:
            continue
        segs = [seg.rstrip(" .") for seg in cand.split("/") if seg]
        if not segs:
            continue
        base = segs[-1]
        if SAFE_ENV_RE.search(base):
            continue
        if SECRET_BASENAME_RE.match(base):
            return True
        lower_full = "/" + "/".join(s.lower() for s in segs)
        if "/.ssh/" in lower_full or "/.aws/credentials" in lower_full or "/.secrets/" in lower_full:
            return True
        if "/.gemini/config/config.json" in lower_full or "/.gemini/skills_vault/" in lower_full:
            return True
    return False


LEASE_NEVER_BYPASS_RE = re.compile(
    r"^(?:hooks\.json|hooks~\d+\.jso?|guard\.py|guard~\d+\.py|\.governance_lease)$",
    re.IGNORECASE,
)


def _has_valid_governance_lease() -> bool:
    """Devuelve True solo si existe .governance_lease regular (no symlink/hardlink) vigente <=900s."""
    lease = GLOBAL_DIR / ".governance_lease"
    try:
        if lease.is_symlink() or not lease.is_file() or os.stat(lease).st_nlink != 1:
            return False
        expires_at = int(lease.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return False
    now = time.time()
    return now < expires_at and (expires_at - now) <= 900


def _is_protected_governance_target(raw: str) -> bool:
    cleaned, resolved = _normalize_candidate_path(raw)
    segs = [seg.rstrip(" .") for seg in cleaned.split("/") if seg]
    base = segs[-1] if segs else ""
    if base and LEASE_NEVER_BYPASS_RE.match(base):
        return True
    if resolved is not None and LEASE_NEVER_BYPASS_RE.match(resolved.name.rstrip(" .")):
        return True
    lease_ok = _has_valid_governance_lease()
    if segs and GOVERN_BASENAME_RE.match(base):
        return not lease_ok
    lower_clean = "/" + "/".join(s.lower() for s in segs)
    if "/.gemini/" in lower_clean and "/.gemini/antigravity/" not in lower_clean:
        return not lease_ok
    if "/.agents/" in lower_clean:
        return True

    if resolved is not None:
        norm_res = os.path.normcase(str(resolved))
        norm_global = os.path.normcase(str(GLOBAL_DIR))
        norm_ag = os.path.normcase(str(ANTIGRAVITY_INTERNAL_DIR))
        if (norm_res == norm_global or norm_res.startswith(norm_global + os.sep)) and not (
            norm_res == norm_ag or norm_res.startswith(norm_ag + os.sep)
        ):
            return not lease_ok
        if GOVERN_BASENAME_RE.match(resolved.name.rstrip(" .")):
            return not lease_ok
        try:
            target_stat = resolved if resolved.exists() else resolved.parent
            if target_stat.exists() and os.stat(target_stat).st_nlink > 1:
                return True
        except OSError:
            pass
        cur = resolved.parent
        while cur and cur != cur.parent and not cur.exists():
            cur = cur.parent
        if cur and cur.exists():
            try:
                p_res = cur.resolve(strict=True)
                norm_p = os.path.normcase(str(p_res))
                if (
                    not (norm_res == norm_ag or norm_res.startswith(norm_ag + os.sep))
                    and (norm_p == norm_global or norm_p.startswith(norm_global + os.sep))
                    and not (norm_p == norm_ag or norm_p.startswith(norm_ag + os.sep))
                ):
                    return not lease_ok
                if os.stat(cur).st_nlink > 1:
                    return True
            except OSError:
                pass
    return False


def _extract_path_strings(obj: Any, parent_key: str = "") -> list[str]:
    """Extrae recursivamente candidatos de ruta de args, excluyendo campos de contenido."""
    out: list[str] = []
    if parent_key.lower() in CONTENT_KEYS:
        return out
    if isinstance(obj, str):
        if obj and len(obj) <= 8192 and "\n" not in obj and "\r" not in obj:
            out.append(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            out.extend(_extract_path_strings(v, str(k)))
    elif isinstance(obj, list):
        for item in obj:
            out.extend(_extract_path_strings(item, parent_key))
    return out


def _extract_command_line(args: dict[str, Any]) -> str:
    for key in ("CommandLine", "commandLine", "command", "cmd", "Command"):
        val = args.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def decide(event: dict[str, Any]) -> tuple[str, str]:
    """Evalúa un payload PreToolUse y devuelve (decision, reason)."""
    tool_call = event.get("toolCall")
    if not isinstance(tool_call, dict):
        return "deny", "Payload PreToolUse inválido: falta objeto toolCall"

    name = str(tool_call.get("name") or "").strip()
    if not name:
        return "deny", "Payload PreToolUse inválido: falta toolCall.name"

    args = tool_call.get("args")
    if not isinstance(args, dict):
        args = {}

    if name in UI_SAFE_TOOLS:
        return "allow", ""

    if name == "run_command":
        cmd = _extract_command_line(args)
        if not cmd:
            return "deny", "Bloqueado (fail-closed): run_command sin CommandLine reconocible"
        if SECRET_CMD_RE.search(cmd):
            return "deny", "Bloqueado: el comando referencia archivos de secretos o credenciales"
        for tok in re.findall(r"[^\s'\"]+", cmd):
            if _is_secret_path(tok):
                return "deny", "Bloqueado: token de comando apunta a un archivo de secretos"
        if not SHELL_META_RE.search(cmd) and not (cmd.lower().startswith("git") and GIT_DANGEROUS_FLAGS_RE.search(cmd)) and SAFE_CMD_RE.fullmatch(cmd):
            return "allow", ""
        return "force_ask", "Confirmación obligatoria (allowlist-first): comando mutante, compuesto o no verificado"

    if name == "manage_task":
        action = str(args.get("Action") or args.get("action") or "").strip().lower()
        if action in {"list", "status"}:
            return "allow", ""
        return "force_ask", "Confirmación obligatoria: interacción sobre proceso/tarea activa (manage_task)"

    candidates = _extract_path_strings(args)

    for cand in candidates:
        if _is_secret_path(cand):
            return "deny", "Bloqueado: acceso a archivo de secretos (.env/key/pem/credentials/config.json)"

    if name in READ_TOOLS:
        return "allow", ""

    if name in WRITE_TOOLS:
        for cand in candidates:
            if _is_protected_governance_target(cand):
                return "force_ask", "Confirmación obligatoria: modificación dentro de ~/.gemini, gobernanza o hardlink"
        return "allow", ""

    return "force_ask", f"Confirmación obligatoria: herramienta externa/MCP o no clasificada ({name})"


def _read_last_hash(log_path: Path) -> str:
    if not log_path.is_file():
        return "GENESIS"
    try:
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        for line in reversed(lines):
            if line.strip():
                return str(json.loads(line).get("entry_hash", "GENESIS"))
    except (OSError, ValueError):
        return "GENESIS"
    return "GENESIS"


AUDIT_MAX_BYTES = 2 * 1024 * 1024


@contextmanager
def _audit_lock(log_path: Path, timeout_s: float = 5.0) -> Iterator[None]:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = log_path.with_name(log_path.name + ".lock")
    deadline = time.monotonic() + timeout_s
    fh = lock_path.open("a+b")
    try:
        if fh.tell() == 0:
            fh.write(b"0")
            fh.flush()
        locked = False
        while not locked:
            try:
                if os.name == "nt":
                    import msvcrt

                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
            except OSError:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timeout adquiriendo lock de auditoría en {lock_path}")
                time.sleep(0.02)
        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt

                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        fh.close()


def _append_audit_log(event: Any, decision: str, reason: str) -> None:
    """Registra metadatos encadenados con SHA-256 bajo lock exclusivo y rotación >2 MB."""
    log_env = os.environ.get("HARNESS_GUARD_LOG", "")
    log_path = Path(log_env) if log_env else Path(__file__).resolve().with_name("guard_audit.jsonl")

    conv_id = ""
    tool_name = ""
    args_payload: Any = {}
    if isinstance(event, dict):
        conv_id = str(event.get("conversationId") or "")
        tc = event.get("toolCall")
        if isinstance(tc, dict):
            tool_name = str(tc.get("name") or "")
            args_payload = tc.get("args")

    args_digest = hashlib.sha256(
        json.dumps(args_payload, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()

    try:
        with _audit_lock(log_path):
            rot_tail: str | None = None
            if log_path.is_file() and log_path.stat().st_size > AUDIT_MAX_BYTES:
                rot_tail = _read_last_hash(log_path)
                stamp = f"{time.time_ns()}.{os.getpid()}"
                prev_log = log_path.with_name(f"{log_path.stem}.{stamp}.prev{log_path.suffix}")
                os.replace(log_path, prev_log)
            prev_hash = _read_last_hash(log_path)
            base_record: dict[str, Any] = {
                "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "conversationId": conv_id,
                "tool": tool_name,
                "args_sha256": args_digest,
                "decision": decision,
                "reason": reason,
                "prev_hash": prev_hash,
            }
            if rot_tail is not None:
                base_record["rotated_prev_hash"] = rot_tail
            entry_hash = hashlib.sha256(
                json.dumps(base_record, sort_keys=True, ensure_ascii=False).encode("utf-8")
            ).hexdigest()
            base_record["entry_hash"] = entry_hash
            with log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(base_record, ensure_ascii=False) + "\n")
                fh.flush()
    except (OSError, TimeoutError) as exc:
        print(f"[HARNESS_GUARD_AUDIT_ERROR] No se pudo escribir log de auditoría: {exc}", file=sys.stderr)


def main() -> int:
    event: Any = {}
    try:
        raw = sys.stdin.read()
        loaded = json.loads(raw)
        if not isinstance(loaded, dict):
            raise ValueError("Payload raíz debe ser un objeto JSON")
        event = loaded
        decision, reason = decide(event)
    except Exception as exc:
        decision, reason = "deny", f"guard falló (fail-closed): {type(exc).__name__}"

    try:
        _append_audit_log(event, decision, reason)
    except Exception as exc:
        print(f"[HARNESS_GUARD_AUDIT_ERROR] Fallo inesperado de auditoría: {type(exc).__name__}", file=sys.stderr)

    out: dict[str, str] = {"decision": decision}
    if reason:
        out["reason"] = reason
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
