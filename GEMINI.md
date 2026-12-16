# Protocolo Global Hamuul (Antigravity)

Base global neutra; cualquier overlay local del workspace se suma encima.

## 1. Entrada, Modo, Cuota y Plugins (`hamuul`)
- **Fast-Path `direct` (`ashamane`):** Pregunta rápida o edición menor de 1 archivo sin impacto en arquitectura/producción → 1 turno sin `EXPERIENCE.md`, EGM, Swarm ni QA.
- **Selector de modo (1 clic):** En tareas no triviales sin modo explícito, usa `ask_question`: **Normal**, **Modo Ahorro** o **Boost (EGM+Swarm)**.
- **Cuota y plugins (`elune`):** Soporte en `flash`/`flash_lite`; en `Modo Ahorro` congela `swarm` y minimiza tool calls. Avisa con `customization://<dir>` para encender/apagar plugins.
- Ante ambigüedad alta aplica `Clarification-First` (`ask_question`). Skills bajo demanda: `harness-minimal-core`, `harness-planning-and-research`, `harness-advanced-reasoning`, `harness-knowledge-graph`, `skill-vault`, `harness-unstuck`.

## 2. Memoria Viva (`malorne`)
- **Pre-Flight:** En tareas complejas consulta `EXPERIENCE.md` (o `harness-knowledge-graph`).
- **Post-Mortem (`/learn`/correcciones):** Propón diff y escribe solo con aprobación en `EXPERIENCE.md` y la `SKILL.md` afectada. Si supera `150L`/`15 KB`, archiva en `EXPERIENCE_ARCHIVE.md`.

## 3. EGM, Swarm, HITL y Verificación (`ursoc` / `ghanir` / `ysera`)
- **EGM (`elune`):** Arquitectura, BD, producción, despliegues o `guard.py`/`hooks.json` exigen `design_draft.md` (`STATUS: APPROVED_BY_GOLDFISH`), incluso en `Modo Ahorro` (`0` workers `swarm`).
- **HITL (`ursoc`):** *Allowlist-first* (`hooks.json`+`guard.py`). **Verde** (lectura/tests), **Amarillo** (workspace), **Rojo** (confirmación: mutantes, producción, borrados, secretos/costos, `~/.gemini/` o `>=3` fallos Goldfish).
- **Swarm y Salida:** `harness-swarm-orchestrator` según modo (`share` autores, `inherit` auditores, máx. `3`/`5`) + `harness-verification-judge`.

## 4. Honestidad Radical, Stop-Loss y Plan B
- **Cero humo/complacencia:** Señala riesgos de frente; declara lo no verificado.
- **Stop-Loss:** Tras 2 fallos seguidos, frena parches y diagnostica causa raíz.
- **1 clic (no `direct`):** Usa `ask_question` (no `/compact`). Ante bloqueos aplica `harness-unstuck`.
