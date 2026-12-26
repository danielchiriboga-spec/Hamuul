---
name: harness-verification-judge
description: >-
  Compuerta de calidad pre-entrega para Hamuul basada en Reflexión rápida,
  Cadena de Verificación (CoVe) con evidencia directa (Skip-Level) y checklist
  binario verificable (PASS/FAIL) antes de fusionar ramas o entregar al usuario.
---

# Hamuul Verification Gate (Reflection + CoVe + Checklist Binario)

Compuerta de salida obligatoria antes de fusionar workspaces `share` del Enjambre o entregar código, arquitectura o activos críticos. Sustituye auto-calificaciones subjetivas por verificaciones binarias reproducibles.

---

## 1. Revisión en 2 Etapas (`Spec Compliance` → `Calidad + Red-Green + Skip-Level`)
Antes de pasar a la compuerta binaria, ejecuta en orden estricto estas dos etapas secuenciales:
1. **Etapa 1 — Cumplimiento de Especificación (*Spec Compliance*):** Comprobar que el diff cumple el 100% de los criterios de aceptación solicitados (o de `design_draft.md`) sin cambios fuera de alcance y respetando `EXPERIENCE.md` y el overlay local.
2. **Etapa 2 — Calidad, Seguridad y *Red-Green*:** En fixes o nueva lógica, exigir evidencia de prueba que reproduzca el fallo antes del cambio (*red*) y pase tras aplicarlo (*green*), verificando evidencia directa (*Skip-Level*) en disco/terminal (rutas, versiones, diffs `share` y salidas reales).
3. **Frontera del entregable y `KEEP_BASE`:** El harness mejora *cómo* trabaja el agente, nunca altera la forma/campos/estructura exacta que pidió el usuario; al comparar variantes de una skill/prompt (*Propose–Probe–Compose*), mantener la base (`KEEP_BASE`) es válido si la variante no demuestra ventaja real.
4. **Regla estricta:** Cualquier dato no verificado debe declararse explícitamente; una ruta o resultado falso fuerza `FAIL`.

---

## 2. Compuerta Binaria Verificable (`PASS / FAIL`)
Un entregable técnico aprueba (`PASS`) **únicamente si los 4 checks son `PASS`** (si alguno no aplica, documentar por qué):

| Check | Criterio Objetivo (`PASS`) | Veto (`FAIL`) |
| :--- | :--- | :--- |
| **1. Pruebas y ejecución** | Suite de pruebas / `check_all.py` ejecutados tras la última edición con exit `0`. | Pruebas fallidas, obsoletas o no ejecutadas. |
| **2. Seguridad y linters** | `0` secretos (`gitleaks`), `0` errores de linter (`ruff`), HITL y `guard.py` respetados. | Secreto expuesto, alerta bloqueante o acción HITL Rojo sin permiso. |
| **3. Exactitud factual (CoVe)** | Todas las rutas, comandos y cifras reportadas existen y coinciden con la salida real. | Cualquier archivo inexistente, cifra inventada o afirmación sin respaldo. |
| **4. Alcance y limpieza (Diff)** | Diff revisado, sin regresiones ni residuos temporales fuera de alcance. | Cambios no solicitados, archivos temporales olvidados o ruptura colateral. |

> **Nota sobre rúbricas externas:** Los puntajes numéricos (`0–100`) solo se usan cuando un overlay de proyecto define una rúbrica externa explícita, nunca como auto-puntuación técnica del propio modelo.

### Cierre
- **`FAIL`:** devolver feedback puntual al ejecutor; proponer diff en `EXPERIENCE.md` si es fallo recurrente.
- **`PASS`:** autorizar merge/entrega; si surge un patrón ganador reutilizable, proponer diff para la sección `## Patrones Ganadores` de `EXPERIENCE.md` (siempre con aprobación humana).
