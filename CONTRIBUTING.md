# Contribuir a Hamuul

¡Gracias por ayudar a endurecer y mejorar **Hamuul**! Este proyecto sigue una filosofía estricta de **mínima complejidad, cero dependencias externas en runtime y verificación fail-closed**.

## Principios de Aceptación de PRs
1. **Cero dependencias externas en runtime:** el núcleo (`hamuul.py`, `guard.py`, `pii_guard.py`, `knowledge_index.py`, `check_all.py`) usa únicamente librería estándar de Python 3.12 + SQLite FTS5.
2. **Regla `KEEP_BASE`:** todo cambio en `GEMINI.md` o en skills debe demostrar mejora real y mantener `GEMINI.md < 550` tokens.
3. **Jerarquía de costo:** prefiere `Skill bajo demanda → Script determinista → Hook PreToolUse → Texto always-on` (último recurso).
4. **TDD *Red-Green*:** cualquier corrección de seguridad o bug en `guard.py`, `pii_guard.py` o `knowledge_index.py` debe incluir una prueba unitaria en `harness2/tests/` que falle sin el parche y pase con él.

## Verificación Obligatoria Antes de Abrir un PR
Ejecuta la compuerta fail-closed 7/7 desde la raíz del repositorio:

```powershell
python hamuul.py ghanir
```

Todos los PRs deben pasar **7/7 compuertas** (`GEMINI < 550` tok, imports autónomos, suite adversarial completa, Canario real `6/6`, FTS5, `ruff` en `0` y `gitleaks` en `0`).
