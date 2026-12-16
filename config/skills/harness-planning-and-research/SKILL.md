---
name: harness-planning-and-research
description: >-
  Planificación por hitos y dependencias (Gantt Planner) e Investigación con
  Síntesis Estructurada (Research Brief) bajo demanda para Harness². Genera
  cronogramas claros (solo en iniciativas multi-hito) y dossiers verificados que
  alimentan al Agente Elefante antes de redactar design_draft.md.
---

# Harness² Planning & Research (Gantt Planner + Research Brief)

Skill modular activada bajo demanda por `harness-router` cuando una iniciativa requiere investigación profunda previa o coordinación de hitos multi-semana.

---

## 1. Investigación y Síntesis (`research_brief.md`)

Antes de diseñar soluciones sobre mercados, APIs, normativas o tecnologías nuevas, produce un dossier conciso (`research_brief.md`) con 5 bloques obligatorios:
1. **Pregunta Central y Alcance:** Qué decisión debe desbloquear la investigación.
2. **Hallazgos Verificados (con fuente):** Hechos concretos con URLs, archivos o citas verificadas (listos para CoVe).
3. **Brechas e Incertidumbres:** Qué NO se pudo confirmar y qué supuestos requieren validación.
4. **Implicaciones para el Proyecto:** Impacto en cumplimiento, costos, arquitectura o plazos.
5. **Recomendación Ejecutiva:** Opción sugerida en 3–5 líneas para el Agente Elefante.

---

## 2. Planificación y Desglose (`gantt-planner`, solo iniciativas multi-hito)

Para proyectos con múltiples fases, hitos o entregables dependientes, genera un plan estructurado en Markdown (y diagrama `flowchart LR` en Mermaid si se requiere visualización):

| ID | Fase / Hito | Responsable / Agente | Depende de | Duración Est. | Entregable Verificable | Ruta Crítica |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| `M1` | Investigación y Brief | `research` | — | 1 día | `research_brief.md` | Sí |
| `M2` | Diseño EGM | `elefante` + `pez-dorado` | `M1` | 1 día | `design_draft.md` (`APPROVED`) | Sí |
| `M3` | Ejecución en Olas DAG | `swarm` (`share`) | `M2` | 2–3 días | Código + pruebas en verde | Sí |
| `M4` | Validación CoVe/Checklist + HITL | `harness-verification-judge` | `M3` | 0.5 días | Checklist binario `PASS` + OK humano | Sí |

### Reglas del Gantt Planner
- Toda tarea debe tener **un entregable verificable** y dependencias explícitas (compatibles con `depends_on` del DAG de `harness-swarm-orchestrator`).
- Señala siempre la **ruta crítica** (qué retrasos afectan la fecha final) y los **puntos de control HITL** (Semáforo Rojo).
