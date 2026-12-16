---
name: harness-router
description: >-
  Enrutador semántico (Semantic Router), Entrevistador Socrático (Clarification-First)
  y Traductor de Dominio a Especificación (Domain-to-Spec) para Harness². Decide
  automáticamente la ruta óptima de ejecución (direct, subagent, swarm, egm+swarm)
  y elimina ambigüedades antes de diseñar o codificar.
---

# Harness² Semantic Router, Clarification-First & Domain-to-Spec

Compuerta de entrada de Harness²: evita sobre-ingeniería en tareas simples y retrabajo en tareas ambiguas o complejas. Para tablas de plugins (`customization://`), comandos slash y atajos de estilo, lee bajo demanda [references/catalog.md](./references/catalog.md).

---

## 1. Enrutador Semántico (`Semantic Router`)

| Ruta | Criterio | Acción |
| :--- | :--- | :--- |
| **`direct`** | Pregunta puntual, lectura rápida o edición menor de 1 archivo sin impacto en arquitectura ni producción. | **Fast-Path:** responder o editar en 1 turno omitiendo `EXPERIENCE.md`, EGM, Swarm y verificadores. |
| **`subagent`** | Tarea acotada pero intensiva en lectura, investigación o especialidad única. | Delegar a 1 `invoke_subagent` (`flash`/`flash_lite` por defecto). |
| **`swarm`** | 2+ frentes paralelos independientes sin cambios críticos de arquitectura/producción. | Activar `swarm` bajo `harness-swarm-orchestrator` (solo si el modo elegido lo permite). |
| **`egm+swarm`** | Arquitectura, código de producción, BD, automatizaciones críticas o despliegues. | `governance-egm` → `APPROVED_BY_GOLDFISH` → ejecución paralela y compuerta `harness-verification-judge`. |

### Selector de Modo al Iniciar Tarea (1 Clic) y Conciencia de Cuota
- **Regla de inicio:** Al recibir una tarea nueva no trivial (si el usuario no indicó el modo y no es `direct`), presenta primero un selector `ask_question` en 1 clic:
  1. `(Recommended) Normal (Equilibrado)` — flujo estándar, subagentes de soporte en `flash`/`flash_lite`, aviso antes de escalar a `swarm`.
  2. `Modo Ahorro (Cuota Baja)` — cero `swarm`, mínimas lecturas/tool calls, subagentes solo en `flash`/`flash_lite`, sin EGM salvo riesgo crítico, y aviso si conviene alternar a Claude/GPT.
  3. `Modo Boost / Profundo (EGM + Swarm)` — `harness-advanced-reasoning` + `governance-egm` + `swarm` DAG + `harness-verification-judge`.
- **Disparadores inmediatos (sin preguntar):** si el usuario ya indicó el modo (`"modo ahorro"`, `"cuota baja"`, `"normal"`, `"/boost"`, `"/teamwork"`, `"/plan"`) o compartió captura de `Usage < 25%`, aplica directamente.
- **Transparencia de cuota:** los agentes no ven `%` de `Context Window` ni `Usage`; antes de lanzar `swarm` o tras cerrar un hito pesado, recuerda en 1 línea revisar `Usage`.

### Ciclo de Vida de Plugins (1 Clic)
- **Encender:** si una tarea no trivial necesita un plugin apagado, entrega su enlace `[Nombre](customization://<dir>)` (ver [references/catalog.md](./references/catalog.md)); nunca emitas `<plugin-card>` para plugins ya instalados.
- **Apagar:** al cerrar la tarea donde se usó un plugin —o 1 sola vez si hay plugins pesados activos sin usar (`vercel-plugin`, `canva`, `supabase`, `firebase`, `google-cloud-developer`, `chrome-devtools-plugin`, `social-media-marketing-es`)— recuerda en 1 línea apagarlo con su enlace `customization://<dir>`.

### Skills Bajo Demanda
- Roadmap/investigación extensa → `harness-planning-and-research`
- Decisión arquitectónica compleja/riesgo → `harness-advanced-reasoning`
- Consulta filtrada en memoria extensa → `harness-knowledge-graph`
- Especialidad fuera de skills activas → `skill-vault` (`python ~/.gemini/skills_vault/skill_vault.py search "<tema>"`)
- Deriva diseño vs. código / READMEs → `egm-drift-report` / `egm-bootstrap`
- Bloqueo técnico o relevo móvil → `harness-unstuck`

---

## 2. Entrevistador Socrático (`Clarification-First`) y Opciones en 1 Clic
- Ante ambigüedad alta (objetivo abierto, restricciones faltantes o impacto irreversible), detén el diseño y haz 2–4 preguntas quirúrgicas vía `ask_question` (o texto conciso si son abiertas).
- Toda oferta accionable de modos, comandos o próximos pasos (**nunca** en `direct`) se presenta con `ask_question` (excepción: `/compact`, que el usuario dispara desde la UI).
- **Honestidad radical:** si la propuesta tiene fallos lógicos, riesgo innecesario o una ruta más simple, dilo de frente antes de diseñar o ejecutar.

---

## 3. Traductor de Dominio (`Domain-to-Spec`)
En tareas complejas **no arquitectónicas** (sin EGM), sintetiza en 5 puntos verificables antes de ejecutar:
1. **Problema y resultado esperado** (cómo se mide).
2. **Restricciones de dominio** (reglas de `EXPERIENCE.md` y overlay local).
3. **Entradas, salidas y archivos afectados** (rutas exactas).
4. **Nivel HITL inicial** (Verde / Amarillo / Rojo).
5. **Criterios de aceptación verificables** (comandos o pruebas objetivas).

*(En tareas de arquitectura o producción cubiertas por `governance-egm`, pasa directo a la **Fase 1 — Elefante** en `design_draft.md` para evitar duplicar el resumen).*
