---
name: harness-advanced-reasoning
description: >-
  Razonamiento estratégico avanzado bajo demanda para Harness²: Árbol de Pensamientos
  (Tree of Thoughts - ToT) para comparar alternativas arquitectónicas y
  Evaluación de Riesgos / Simulación de Escenarios (dry-run y matriz de impacto)
  acoplada al Filtro 2 de EGM.
---

# Harness² Advanced Reasoning (Tree of Thoughts + Risk Simulation)

Skill modular activada bajo demanda por `harness-router` o por el Agente Elefante antes de comprometerse con un diseño en decisiones de **arquitectura compleja, alto riesgo o impacto irreversible**.

---

## 1. Árbol de Pensamientos (`Tree of Thoughts - ToT`)

Cuando existan múltiples enfoques técnicos o estratégicos válidos:
1. **Generar 2 a 3 ramas candidatas** (ej. Opción A: mínima/incremental, Opción B: modular/escalable, Opción C: alternativa disruptiva).
2. **Comparar cada rama en tabla contra 4 criterios objetivos** (sin auto-puntuación inflada):
   - Simplicidad y mantenibilidad
   - Escalabilidad y rendimiento
   - Seguridad / cumplimiento normativo
   - Costo / tiempo de implementación y reversibilidad
3. **Podar ramas inferiores** y documentar en `design_draft.md` por qué se eligió la rama ganadora y qué trade-offs se aceptaron.

---

## 2. Evaluación de Riesgos y Simulación de Escenarios (`Risk Matrix & Dry-Run`)

Antes de aprobar cambios críticos en el Filtro 2 de EGM (o antes de cualquier acción con impacto real en Semáforo Rojo):

### A. Matriz de Riesgo Pre-Ejecución
| Riesgo | Probabilidad (B/M/A) | Impacto (B/M/A) | Mitigación Concreta | Plan de Rollback |
| :--- | :---: | :---: | :--- | :--- |
| Sobrescritura / pérdida de datos | — | — | Snapshot Git + `workspace: "share"` | `git checkout -- <archivo>` / `git revert` |
| Cuotas / límites de API | — | — | Batching, backoff, caché | Degradación segura (`flash`) |
| Fuga de secretos / compliance | — | — | `gitleaks` + `guard.py` + `pii_guard.py` | Bloqueo pre-merge (`check_all.py`) |

### B. Simulación (*What-If* / *Dry-Run*)
- Simula al menos **2 escenarios adversos** (*worst-case*: entrada vacía/corrupta, fallo de red/permisos, concurrencia) antes de escribir código.
- Si existe un modo `--dry-run`, `--check` o pruebas en directorio temporal, ejecútalo obligatoriamente antes de aplicar cambios sobre datos reales.
