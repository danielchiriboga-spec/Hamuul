---
name: governance-egm
description: >-
  Protocolo de diseño y auditoría previa (Elephant-Goldfish Model) para Harness².
  Aplica en arquitectura, código de producción, BD o despliegues: un Elefante con
  contexto redacta design_draft.md y un Pez Dorado stateless lo audita antes de editar.
metadata:
  model: inherit
---

# Protocolo de Gobernanza: Elephant-Goldfish Model (EGM)

## Cuándo Aplica (y Cuándo NO)
- **Aplica:** arquitectura nueva, cambios de producción, esquemas de BD, automatizaciones críticas o despliegues.
- **NO aplica:** preguntas `direct`, ajustes menores de texto/docs, scripts exploratorios o correcciones triviales de 1 archivo.
- **Regla de honestidad:** la compuerta EGM es disciplinaria en el agente (y verificable en revisión/CI); nunca sella un borrador trivial ni un stub vacío.

---

## Flujo Único EGM (3 Fases)

### Fase 1: Modo Elefante (Diseño con Contexto)
1. **Pre-Flight:** Lee `EXPERIENCE.md` (o consulta con `harness-knowledge-graph`) y el brief `Domain-to-Spec` de `harness-router`. Para alto riesgo, apoya la decisión con `harness-advanced-reasoning`.
2. **Restricción:** No escribir código final durante el borrador.
3. **Entregable (`design_draft.md`):** Debe iniciar con `STATUS: DRAFT` e incluir 5 secciones sustantivas:
   - `## 1. Objetivo y Alcance` (qué resuelve y qué queda fuera)
   - `## 2. Arquitectura y Archivos Afectados` (rutas exactas y componentes)
   - `## 3. Lógica y Flujo de Datos` (paso a paso y manejo de errores)
   - `## 4. Seguridad y Cumplimiento` (permisos, secretos, overlay local si existe)
   - `## 5. Criterios de Aceptación` (comandos y pruebas verificables)

### Fase 2: Modo Pez Dorado (Auditoría Stateless — Flujo Único)
El auditor se instancia **sin memoria previa** (`history=[]` / sin `fork`), recibiendo únicamente `design_draft.md` y los archivos referenciados:
- **EGM Ligero (cambio medio o refactor acotado):** Lanza en paralelo `egm-design` + `egm-implementation-readiness` (del plugin oficial `egm`), añadiendo `egm-zoom-out` si hay riesgo de sobre-ingeniería.
- **EGM Profundo (arquitectura mayor o alto riesgo):** Ejecuta el circuito completo del plugin `egm` (`egm-design`, `egm-implementation-readiness`, `egm-codebase-details`, `egm-comprehension`, `egm-synthesizer`).
- **Fallback único (si el plugin `egm` está apagado):** Lanza 1 subagente `research` en modelo `flash` con los 3 filtros (Comprensión, Riesgos/Edge Cases y Preparación para Ejecución).

### Fase 3: Resolución, Sello y Post-Mortem
- **Si hay hallazgos bloqueantes (`FAIL`):** El Elefante corrige `design_draft.md`; al alcanzar **3 fallos** (`>= 3`), escala obligatoriamente a **Semáforo Rojo HITL**. Si surge un patrón reutilizable, propón el diff para `EXPERIENCE.md`.
- **Si aprueba (`PASS`):** Actualiza la cabecera de `design_draft.md` a `STATUS: APPROVED_BY_GOLDFISH`, crea respaldo/snapshot Git y libera la ejecución.
