---
name: harness-swarm-orchestrator
description: >-
  Orquestador de Enjambres (Swarm) integrado a Harness². Guía a los agentes para
  activar la herramienta nativa `swarm` (subordinada al modo elegido en harness-router)
  cuando una tarea requiera trabajo paralelo, múltiples especialidades o auditoría
  aislada Elephant-Goldfish (EGM).
---

# Harness² Swarm Orchestrator (Enjambre Controlado)

Esta habilidad integra la función nativa de **Enjambre (`swarm`)** de Antigravity dentro del marco **Harness²**.

---

## 1. Precedencia de Modo y Cuándo Activar el Enjambre

**Regla de precedencia:** `harness-swarm-orchestrator` está siempre subordinado al modo elegido en `harness-router`:
- **`Modo Ahorro`:** `swarm` queda **congelado (0 workers)**.
- **`Normal`:** máximo **3 workers simultáneos**, avisando antes de escalar.
- **`Boost`:** máximo **5 workers simultáneos**.

Activa `swarm` (si el modo lo permite) cuando la tarea cumpla al menos uno de estos criterios:
1. **Paralelismo real (2 o más frentes independientes):** Frontend + backend, múltiples módulos/archivos, refactorización amplia o pruebas + desarrollo en paralelo.
2. **Protocolo EGM (Elephant–Goldfish Model):** Cambios técnicos de arquitectura, código de producción, bases de datos o despliegues que requieran separación estricta entre el diseñador con contexto (`elefante`) y un auditor 100% *stateless* (`pez-dorado`).
3. **Producción multidisciplinaria:** Tareas que combinen creación, auditoría de seguridad, QA y optimización simultáneamente.

**Cuándo NO usar `swarm`:**
- Preguntas directas, lecturas rápidas, `Modo Ahorro` o ediciones simples de 1–2 archivos.

---

## 2. Reglas Operativas del Enjambre bajo Harness²

### A. Preparación, Visibilidad y DAG (`depends_on`)
1. Antes de añadir los primeros workers, nombra el enjambre con `swarm(action="title", title="...")`.
2. Al crear los workers, escribe `.system_generated/swarm/plan.json` estructurando las tareas como un **DAG (Grafo Acíclico Dirigido)** por olas de ejecución:
   - Agrupa en la **Ola 1** los workers independientes (sin dependencias previas) para que corran en paralelo real.
   - Declara dependencias explícitas (`depends_on`) en el `brief` y en los hilos de `plan.json`; no lances workers de la **Ola 2** hasta que los nodos de los que dependen entreguen y pasen verificación.
   - Si un nodo falla, bloquea únicamente su rama dependiente mientras los frentes independientes continúan.

### B. Aislamiento de Workspaces y Presupuesto de Contexto
- **Workers autores (editan código, crean archivos o compilan):** usar siempre `workspace: "share"` (copia independiente del repositorio) o `"branch"` (clon aislado).
- **Workers lectores/auditores (QA, Compliance, Pez Dorado, investigadores):** mantener `workspace: "inherit"`.
- **Presupuesto de contexto (Context Pruning):** mantén cada `brief` conciso (máximo ~1,500 tokens de contexto relevante), pasando solo las reglas/archivos que ese worker necesita (o resultados filtrados de `harness-knowledge-graph`) en lugar de pegar historiales enteros.

### C. Herencia del Proyecto vs. Aislamiento Goldfish y Compuerta Pre-Merge
- **Workers regulares:** Todo `brief` público debe indicar claramente:
  1. Qué archivos/alcance posee el worker y cuál es su criterio de "terminado".
  2. La obligación pre-flight de leer `EXPERIENCE.md` (aplicando las reglas locales vigentes del proyecto o su overlay corporativo, si existe).
- **Worker `pez-dorado` (EGM):** Debe crearse **sin `fork`** (historial limpio) y con instrucción explícita de auditar **exclusivamente** `design_draft.md` y el árbol de archivos referenciados en 3 filtros (Comprensión, Riesgos/Edge Cases y Preparación para Ejecución).
- **Compuerta pre-merge (`harness-verification-judge`):** Antes de fusionar cambios de un worker `share` al workspace principal, el coordinador aplica verificación *Skip-Level* (inspección directa de diff, archivos modificados y salida real de pruebas en el workspace `share`), valida con checklist binario `PASS/FAIL` y respeta la Matriz HITL para acciones en Semáforo Rojo.

### D. Memoria Viva sin Corrupción Concurrente
- Los workers **no** deben escribir en `EXPERIENCE.md` para evitar conflictos y modificaciones sin aprobación.
- Cada worker reporta hallazgos, errores o patrones ganadores en el tablero compartido; **el coordinador propone el diff consolidado** para `EXPERIENCE.md` y solo escribe tras aprobación humana.

### E. Gestión de Modelos y Cierre Limpio
- **Modelos (alineado con conciencia de cuota):** Lanza workers de soporte, lectura, investigación, auditoría o QA en `flash`/`flash_lite` por defecto; deja `model` sin especificar (herencia del coordinador) únicamente para workers autores de alta complejidad o en Modo Boost. Si un worker se queda sin cuota o capacidad, usa `swarm(action="model", ...)` para cambiarle el modelo conservando su conversación; nunca hagas `kill` + `add` para eso.
- **Cierre (`kill`):** Antes de eliminar un worker con `workspace: "share"` o `"branch"`, integra/fusiona primero sus cambios al workspace principal, ya que `kill` borra el workspace del worker de forma permanente.

---

## 3. Patrones Recomendados de Enjambre

| Escenario | Workers sugeridos | Workspace |
| :--- | :--- | :--- |
| **Feature técnica con EGM** | `elefante` (diseño) → `pez-dorado` (auditor stateless) → `dev-1`, `dev-2` (ejecución) + `qa` (verificación) | `elefante`/`pez-dorado`/`qa`: `inherit`; `dev-*`: `share` |
| **Auditoría multi-ángulo** | `seguridad`, `compliance`, `arquitectura` en paralelo | `inherit` |
| **Refactorización o tareas en lote** | Grupo shardeado con `tasks: [...]` (ej. `worker-1..k`) | `share` |
