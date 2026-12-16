---
name: harness-continuous-learner
description: >-
  Protocolo de memoria viva y mantenimiento de Harness². Registra correcciones
  y fallos verificados en EXPERIENCE.md y SKILL.md al cerrar hitos o bajo /learn,
  mantiene el pruning determinista (150 líneas / 15 KB) y aplica conciencia de cuota.
---

# Harness Continuous Learner (Memoria Viva y Mantenimiento)

Esta skill define cómo se actualiza la memoria operativa (`EXPERIENCE.md` y `SKILL.md`) sin depender de hooks inexistentes ni inflar el contexto.

## 1. Cuándo Se Dispara (Comportamiento Real)
No existe un daemon de fondo que reescriba reglas solo; el agente **propone el diff y escribe únicamente con aprobación humana** (reforzado mecánicamente por `config/hooks.json` → `guard.py`) en 3 momentos concretos:
1. **Pre-Flight (solo tareas complejas o con reglas locales):** Leer `EXPERIENCE.md` (o consultar con `harness-knowledge-graph` si es extenso).
2. **Tras corrección del usuario o fallo técnico resuelto:** Identificar la causa raíz y proponer una regla concisa y verificable para `EXPERIENCE.md` y la `SKILL.md` afectada.
3. **Al invocar `/learn` o cerrar un hito reutilizable:** Consolidar el aprendizaje en disco y verificar con `python ~/.gemini/harness2/check_all.py` y `python ~/.gemini/harness2/knowledge_index.py --build --root ~/.gemini/config`.

## 2. Poda, Compactación y Conciencia de Cuota (`Context Pruning & Quota`)
- **Umbral de `EXPERIENCE.md`:** Al superar **150 líneas** o **15 KB**, archivar las entradas antiguas en `EXPERIENCE_ARCHIVE.md` conservando el encabezado y las **últimas 20 entradas** (`0` tokens externos).
- **Compactación del chat (`/compact`):** Los agentes no pueden invocar `/compact`; al cerrar un hito grande o superar `~40` pasos, sugiere en 1 línea al usuario ejecutar `/compact`.
- **Consulta ligera:** Cuando la memoria sea extensa, usa `harness-knowledge-graph` (`knowledge_index.py --query`) para inyectar solo los nodos relevantes.
- **Semáforo compartido de cuota (los agentes no ven el panel de la UI):**
  - `Instructions and tools > 20K` → apagar plugins/MCP ociosos con `customization://<dir>`.
  - `Conversation > 60K–80K` → ejecutar `/compact` o abrir chat nuevo.
  - `Usage 5h / Weekly < 25%` → activar **Modo Ahorro** (cero `swarm`, mínimas tool calls, subagentes en `flash`) o alternar a Claude/GPT.
- **Aviso preventivo (cuota y apagado de plugins):** Antes de disparar un `swarm` o al cerrar un hito pesado, recuerda en 1 línea revisar `Usage`; al terminar una tarea que usó un plugin (o si detectas plugins pesados activos sin usar), recuerda en 1 línea apagarlo con `customization://<dir>` sin repetirlo en cada turno.
