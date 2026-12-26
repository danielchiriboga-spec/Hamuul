# Política de Seguridad — Hamuul

La seguridad mecánica (`PreToolUse` allowlist-first, normalización Win32/NT/ADS y DLP anti-PII) es el núcleo de **Hamuul**. Agradecemos los reportes responsables de bypasses y vulnerabilidades.

## Qué Reportar
- **Bypass de `guard.py`:** cualquier payload JSON `PreToolUse` que devuelva `"allow"` cuando debería devolver `"deny"` (acceso a secretos) o `"force_ask"` (comandos mutantes, PSDrives sensibles, pathspecs mágicos o gobernanza).
- **Fugas en `pii_guard.py`:** secretos reales no redactados, vectores de ReDoS o evasión de `restore_pii()`.
- **Integridad / Concurrencia:** corrupción o race conditions en `guard_audit.jsonl`, `.governance_lease` o `knowledge_index.py`.

## Cómo Reportar
1. Si la vulnerabilidad es explotable en instalaciones reales, usa **GitHub Security Advisories** (*Security → Report a vulnerability*) en lugar de abrir un Issue público.
2. Incluye: archivo y línea exacta, payload/PoC reproducible, resultado actual vs. esperado y versión de Python/SO.
3. **Nunca** incluyas claves reales, tokens ni datos personales en el reporte (usa ejemplos sintéticos).
