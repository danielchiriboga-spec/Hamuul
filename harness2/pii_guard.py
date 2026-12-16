"""Filtro ligero anti-PII y anti-fuga de secretos (stdlib Python, cero dependencias pesadas).

Enmascara secretos de forma irreversible ([SECRET_REDACTED]) y datos personales (SSN,
tarjetas válidas por Luhn, correos, teléfonos y pólizas/cuentas etiquetadas) antes de
enviar texto a APIs externas, con tokens autenticados por nonce por sesión.
"""

from __future__ import annotations

import argparse
import json
import re
import secrets
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

MAX_INPUT_BYTES = 5 * 1024 * 1024  # 5 MB anti-DoS

_SECRET_PATTERNS = (
    # PEM / PGP completos o truncados hasta fin de texto
    re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY(?: BLOCK)?-----[\s\S]*?(?:-----END [A-Z0-9 ]*PRIVATE KEY(?: BLOCK)?-----|\Z)"),
    # URI con credenciales (incluye redis://:pass@host) en O(n)
    re.compile(r"(?<![A-Za-z0-9+.-])[a-zA-Z][a-zA-Z0-9+.-]{0,31}://[^:\s/@]{0,64}:[^@\s/]{1,128}@"),
    re.compile(r"\b(?:AKIA|ASIA|AROA|AIDA)[0-9A-Z]{16}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{20,}\b"),
    re.compile(r"\bAQ\.[A-Za-z0-9._-]{20,}"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,50}\b"),
    re.compile(r"\bsk[-_](?:proj[-_]|ant[-_]|live[-_]|test[-_])?[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{30,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bya29\.[0-9A-Za-z_-]{20,}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    re.compile(r'"(?:private_key_id|client_secret)"\s*:\s*"[^"]{8,}"'),
    re.compile(
        r"\b[A-Z0-9_]*(?:SECRET|TOKEN|API_KEY|PASSWORD|PASSWD|PRIVATE_KEY|DATABASE_URL)[A-Z0-9_]*\b\s*[:=]\s*['\"]?[^\s'\"]{10,}",
        re.IGNORECASE,
    ),
)

_SSN_SEP_RE = re.compile(r"\b(?!000|666|9\d{2})\d{3}([- ])(?!00)\d{2}\1(?!0000)\d{4}\b")
_SSN_LABELED_RE = re.compile(
    r"(\bSSN\s*[:#-]?\s*)((?!000|666|9\d{2})\d{3}(?!00)\d{2}(?!0000)\d{4})\b",
    re.IGNORECASE,
)
# Soporta 4x4 con puntos o secuencias con espacio/guion (evita IPs como 192.168.100.1234)
_CARD_CAND_RE = re.compile(r"(?<!\d)(?:\d{4}\.\d{4}\.\d{4}\.\d{4}|\d(?:[ -]?\d){12,24})(?!\d)")
# Lookbehind O(n) + soporte Unicode (josé@ejemplo.com)
_EMAIL_RE = re.compile(
    r"(?<![\w.%+-])[\w.%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63})*\.[A-Za-z]{2,24}(?![\w-])",
    re.UNICODE,
)
# Teléfonos: internacional +CC, (AAA) NNN-NNNN, AAA-NNN-NNNN, AAA.NNN.NNNN (3 segmentos), NANP 10 dígitos
_PHONE_RE = re.compile(
    r"(?<!\w)(?:"
    r"\+\d{1,3}(?:[\s-]\(?\d{2,4}\)?){2,4}(?:\s*(?:ext\.?|x)\s*\d{1,6})?"
    r"|\(\d{3}\)[\s.-]?\d{3}[\s.-]?\d{4}"
    r"|(?:\d{1,3}([\s-]))?\d{3}([\s-])\d{3}\2\d{4}"
    r"|(?<!\.\d)(?<!\d\.)[2-9]\d{2}\.\d{3}\.\d{4}(?!\.\d)"
    r"|[2-9]\d{2}[2-9]\d{6}"
    r")(?!\w)"
)
_POLICY_LABELED_RE = re.compile(
    r"((?:p[oó]liza|policy|account|cuenta|member|afiliado)(?:\s+(?:no\.?|num\.?|number|n[uú]mero|ref(?:erence)?|id|#))?\s*[:#]?\s*)([A-Z0-9][A-Z0-9/_#-]{3,31})(?=$|[\s,;)\]])",
    re.IGNORECASE,
)


def _luhn_valid(digits: str) -> bool:
    """Valida dígito verificador Luhn para distinguir tarjetas reales de IDs numéricos."""
    clean = re.sub(r"\D", "", digits)
    if not (13 <= len(clean) <= 19) or len(set(clean)) == 1:
        return False
    total = 0
    for idx, ch in enumerate(clean[::-1]):
        n = int(ch)
        if idx % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def redact_pii(
    text: str,
    allowlist: set[str] | None = None,
    max_bytes: int = MAX_INPUT_BYTES,
) -> tuple[str, dict[str, str]]:
    """Enmascara secretos (irreversible) y PII (reversible con nonce por sesión)."""
    if not text:
        return text, {}
    if len(text) > max_bytes or len(text.encode("utf-8", errors="ignore")) > max_bytes:
        raise ValueError(f"Entrada excede el límite máximo de {max_bytes} bytes")

    allowed = {a.strip() for a in (allowlist or set()) if a and a.strip()}
    allowed_lower = {a.lower() for a in allowed}
    mapping: dict[str, str] = {}
    value_to_token: dict[str, str] = {}
    counters: dict[str, int] = {}
    session_nonce = secrets.token_hex(3)

    out = text
    for pat in _SECRET_PATTERNS:
        out = pat.sub("[SECRET_REDACTED]", out)

    def _is_allowed(val: str) -> bool:
        s = val.strip()
        return s in allowed or s.lower() in allowed_lower

    def _mask(kind: str, val: str) -> str:
        if _is_allowed(val):
            return val
        if val in value_to_token:
            return value_to_token[val]
        counters[kind] = counters.get(kind, 0) + 1
        token = f"[{kind}_{counters[kind]}_{session_nonce}]"
        value_to_token[val] = token
        mapping[token] = val
        return token

    out = _SSN_SEP_RE.sub(lambda m: _mask("SSN", m.group(0)), out)
    out = _SSN_LABELED_RE.sub(lambda m: f"{m.group(1)}{_mask('SSN', m.group(2))}", out)

    def _replace_card(m: re.Match[str]) -> str:
        raw = m.group(0)
        digit_pos = [i for i, ch in enumerate(raw) if ch.isdigit()]
        if len(digit_pos) < 13:
            return raw
        if len(digit_pos) <= 19 and _luhn_valid(raw):
            return _mask("CARD", raw)
        for length in (16, 15, 19, 18, 17, 14, 13):
            if length <= len(digit_pos):
                end_idx = digit_pos[length - 1] + 1
                if end_idx == len(raw) or not raw[end_idx].isdigit():
                    candidate = raw[:end_idx]
                    if _luhn_valid(candidate):
                        return _mask("CARD", candidate) + raw[end_idx:]
        return raw

    out = _CARD_CAND_RE.sub(_replace_card, out)
    out = _EMAIL_RE.sub(lambda m: _mask("EMAIL", m.group(0)), out)
    out = _PHONE_RE.sub(lambda m: _mask("PHONE", m.group(0)), out)

    def _replace_policy(m: re.Match[str]) -> str:
        prefix, val = m.group(1), m.group(2)
        if val.startswith("[") or not any(ch.isdigit() for ch in val):
            return m.group(0)
        return f"{prefix}{_mask('POLICY_ID', val)}"

    out = _POLICY_LABELED_RE.sub(_replace_policy, out)
    return out, mapping


_TOKEN_RE = re.compile(r"\[[A-Z_]+_\d+(?:_[0-9a-f]{6})?\]")


def restore_pii(text: str, mapping: dict[str, str]) -> str:
    """Restaura únicamente tokens PII autenticados por nonce en una sola pasada."""
    if not text or not mapping:
        return text
    safe_map = {k: v for k, v in mapping.items() if k != "[SECRET_REDACTED]"}
    if not safe_map:
        return text
    return _TOKEN_RE.sub(lambda m: safe_map.get(m.group(0), m.group(0)), text)


def _read_text_with_bom(path: Path) -> str:
    raw_bytes = path.read_bytes()
    if len(raw_bytes) > MAX_INPUT_BYTES:
        raise ValueError(f"Archivo excede el límite máximo de {MAX_INPUT_BYTES} bytes")
    if raw_bytes[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw_bytes.decode("utf-16")
    if raw_bytes[:3] == b"\xef\xbb\xbf":
        return raw_bytes.decode("utf-8-sig")
    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        print(f"[WARN] Bytes no UTF-8 reemplazados al leer {path.name}", file=sys.stderr)
        return raw_bytes.decode("utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Filtro ligero anti-PII y anti-secretos")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Texto directo a sanitizar")
    group.add_argument("--file", help="Archivo de texto a sanitizar")
    parser.add_argument("--allow", default="", help="Lista CSV de valores permitidos")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Salida JSON")
    args = parser.parse_args(argv)

    raw = args.text if args.text is not None else _read_text_with_bom(Path(args.file))
    allow = {x.strip() for x in args.allow.split(",") if x.strip()}
    redacted, mapping = redact_pii(raw, allowlist=allow)

    if args.as_json:
        print(json.dumps({"redacted_text": redacted, "tokens_count": len(mapping), "tokens": list(mapping.keys())}, ensure_ascii=False, indent=2))
    else:
        print(redacted)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
