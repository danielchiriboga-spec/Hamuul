---
name: harness-minimal-core
description: >-
  Método de 5 pasos de depuración, poda controlada y prueba mínima indispensable
  para Harness²: cuestionar requisitos con responsable real, eliminar todo lo
  prescindible, simplificar, acelerar iteración y automatizar al final, verificando
  en pruebas reales el camino que sí se usa y reincorporando solo lo necesario si falla.
---

# Harness² Minimal Core (Método de 5 Pasos y Prueba Mínima Indispensable)

Esta skill evita la sobre-ingeniería, los requisitos heredados sin dueño y la automatización prematura. Se aplica **antes** de diseñar en EGM (`design_draft.md`), al depurar o refactorizar sistemas existentes y antes de introducir automatizaciones o nuevas capas de complejidad.

---

## 1. Reglas Obligatorias de Protección (INTOCABLES — NUNCA Podar ni Debilitar)

Ningún paso de poda o simplificación puede eliminar, relajar ni omitir:
1. **Seguridad, Gobernanza, Rollback y Validación del Harness:**
   - Protocolo EGM (`governance-egm`), guardián mecánico (`config/hooks.json` + `guard.py`), Matriz HITL (Verde/Amarillo/Rojo), compuerta `harness-verification-judge` (Reflection + CoVe), respaldos Git y suites de verificación (`check_all.py`).
2. **Reglas de Marca, Negocio o Cumplimiento del Proyecto Activo (si aplica):**
   - Si trabajas bajo un proyecto con manual de marca u overlay corporativo local, respeta intactos sus colores, tipografías, contactos y restricciones normativas registradas en `EXPERIENCE.md`.
3. **Registros Críticos de Memoria:**
   - `EXPERIENCE.md` y `EXPERIENCE_ARCHIVE.md`.

---

## 1.5 Diagnóstico Pre-Poda (*Idiot Index* y Primeros Principios)

Antes de iniciar el Paso 1, aplica estas dos comprobaciones rápidas:
1. **Índice de Ineficiencia (*Idiot Index* de software/tokens):** Compara la complejidad actual o propuesta (número de archivos, pasos, capas, dependencias y tokens) frente al **mínimo indispensable** para resolver el problema real. Si el ratio está inflado, dispara poda obligatoria antes de escribir código.
2. **Primeros Principios vs. Intocables:** Separa estrictamente las **Leyes/Intocables de la Sección 1** de las **convenciones heredadas o burocracia cuestionable** que sí pueden eliminarse.

---

## 2. El Método de 5 Pasos (Orden Estricto — No Saltar Pasos)

Antes de podar cualquier componente ejecutable, crea un checkpoint Git (o rama/workspace `share`).

### Paso 1 — Cuestionar cada requisito con responsable real
- Todo requisito debe tener un **responsable real con nombre o rol concreto** (nunca un "departamento" abstracto ni un "por si acaso").
- Desafía suposiciones heredadas **e incluso requisitos previos del propio usuario o de expertos** si introducen complejidad sin dueño claro o sin problema real que resolver hoy.

### Paso 2 — Eliminar todo lo prescindible
- Recorta pasos, módulos, flags, abstracciones, scripts o dependencias que no sean indispensables para el camino crítico real (respetando siempre la Sección 1 de Intocables).
- **Regla de calibración (~10%):** Si nunca terminas teniendo que reincorporar al menos ~10% de lo que eliminaste tras probar, probablemente no podaste suficiente complejidad innecesaria.

### Paso 3 — Simplificar y optimizar (solo lo que sobrevivió al Paso 2)
- Jamás optimices ni refactorices un componente que debía haberse eliminado en el Paso 2.
- Reduce acoplamientos, capas intermedias y configuraciones duplicadas hasta dejar el **alcance mínimo funcional** fácil de leer y verificar.

### Paso 4 — Acelerar el ciclo de iteración
- Acelera el tiempo de prueba, compilación o feedback **únicamente** después de simplificar.
- Prioriza pruebas rápidas y deterministas sobre el **camino real que sí se usa** (no sobre escenarios hipotéticos).

### Paso 5 — Automatizar al final (y reincorporar solo lo necesario si falla)
- Automatiza únicamente cuando el flujo mínimo esté probado y estable en ejecución real.
- **Prueba mínima indispensable:** Ejecuta el camino crítico real; si algo falla por una omisión real, **reincorpora únicamente la pieza mínima necesaria** para que la prueba pase, nunca el bloque completo anterior.

### Regla Stop-Loss (Anti-Bucle en Depuración)
- Si un fix técnico o depuración falla **2 veces seguidas**, **detén los parches incrementales** de inmediato, diagnostica la causa raíz desde cero y propón un camino alternativo más simple antes de seguir gastando cuota o ensuciando el diff.

---

## 3. Integración con Harness² (EGM, Swarm y Memoria)

- **Pre-Flight (`EXPERIENCE.md`):** Consulta `EXPERIENCE.md` antes de podar para no eliminar lecciones ya aprendidas.
- **Con `governance-egm`:** El Agente Elefante debe justificar en `design_draft.md` el alcance mínimo funcional y qué quedó fuera; el Pez Dorado rechaza complejidad especulativa o automatización prematura sin pruebas del camino usado.
- **Con `harness-verification-judge`:** Ninguna poda se fusiona sin respaldo previo (Git) y pruebas en verde del camino real del proyecto.
- **Post-Mortem:** Si al probar el camino mínimo una pieza podada resulta indispensable y se reincorpora, propón el diff en `EXPERIENCE.md` para futuras iteraciones.
