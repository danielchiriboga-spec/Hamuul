# Catálogo de Referencia — `harness-router` (Carga Bajo Demanda)

Este archivo se carga únicamente cuando la tarea requiere consultar enlaces de plugins instalados, comandos slash equivalentes o atajos de estilo.

---

## 1. Plugins Instalados Bajo Demanda (Enlace 1 Clic `customization://<dir>`)

| Caso de Uso | Plugin(s) (Enlace 1 Clic) |
| :--- | :--- |
| **Infraestructura GCP / gcloud** | [Google Cloud](customization://google-cloud-developer) |
| **Depuración web / LCP / a11y** | [Chrome DevTools](customization://chrome-devtools-plugin) |
| **Datos GCP (BigQuery/Spark/Airflow/dbt)** | [Data Agent Kit](customization://data-agent-kit-plugin) |
| **Apps móviles nativas (Flutter/Dart/Android)** | [Flutter](customization://flutter), [Android CLI](customization://android-cli-plugin) |
| **Videojuegos Unity (C#)** | [Unity](customization://unity) |
| **Automatizaciones n8n** | [n8n](customization://n8n-skills) |
| **Diseño y revisión visual** | [Canva](customization://canva) |
| **Documentación oficial por versión** | [Context7](customization://context7) |
| **Despliegue web / Next.js / dominios** | [Vercel](customization://vercel-plugin) |
| **Backend Postgres / Auth / Hosting** | [Supabase](customization://supabase), [Firebase](customization://firebase) |
| **Google Workspace** | [Google Sheets](customization://gsheets), [Google Docs](customization://gdocs), [Google Calendar](customization://gcalendar), [Google Slides](customization://gslides), [Google Drive](customization://gdrive), [Gmail](customization://gmail) |
| **Marketing en redes (65 skills)** | [Social Media Marketing](customization://social-media-marketing-es) |
| **Ciencia y Robótica** | [Chemistry](customization://chemistry), [Genomics](customization://genomics), [Structural Biology](customization://structural-biology), [Scientific Literature](customization://scientific-literature), [Robotics](customization://robotics) |

---

## 2. Comandos de Alineación (`/grill-me`, `/plan`, `/boost`, `/teamwork`, `/goal`, `/schedule`, `/browser`, `/learn`, `/compact`)

Los agentes **no** ejecutan slash commands de la UI por sí mismos. Ofrece opciones accionables con `ask_question` (**nunca** en `direct`), excepto `/compact` que es aviso manual en 1 línea al superar ~40 pasos o cerrar un hito grande:

| Comando / Modo | Cuándo ofrecerlo | Flujo interno equivalente |
| :--- | :--- | :--- |
| **`/grill-me`** | Proyecto nuevo o diseño abierto con varias incógnitas. | Entrevista estructurada (`ask_question`) antes de diseñar. |
| **`/plan`** | Cambios multi-archivo medianos o complejos. | Alineación paso a paso antes de editar. |
| **`/boost`** | Problema difícil de código, seguridad o arquitectura. | ToT (`harness-advanced-reasoning`) → EGM → `harness-verification-judge`. |
| **`/teamwork`** | 2+ frentes paralelos desde el inicio. | Equipo bajo `harness-swarm-orchestrator` (DAG + `share` + *Skip-Level*). |
| **`/goal`** | Tarea extensa (ej. nocturna) que exige persistencia total. | Ejecución exhaustiva con verificación continua hasta cierre. |
| **`/schedule`** | Recordatorios o tareas periódicas. | Programación vía herramienta `schedule`. |
| **`/browser`** | Navegación o interacción en web/app en Chrome. | Delegación directa al subagente `browser` (`flash`). |
| **`/learn`** | Tras corregir al agente o resolver configuración compleja. | Persistencia en `EXPERIENCE.md` y `SKILL.md` afectada. |
| **`/compact`** | Conversación larga (`>40` pasos) o cierre de hito grande. | Aviso en 1 línea al usuario para comprimir el hilo. |

---

## 3. Atajos de Estilo y Razonamiento

| Atajo | Comportamiento exacto |
| :--- | :--- |
| **`/ELI5` o `/ELI10`** | Explicación sencilla sin tecnicismos. |
| **`/HUMAN`** | Tono natural y cercano, sin estilo robótico. |
| **`/ALT3`** | 3 enfoques distintos sobre la misma idea. |
| **`/REDTEAM` o `/CRITIC`** | Auditoría buscando fallos, riesgos y puntos débiles sin complacencia. |
| **`/TRUTH`** | Respuesta directa, objetiva y sin adornos. |
| **`/STEPBYSTEP` o `/ACTIONPLAN`** | Salida ordenada en pasos ejecutables. |
| **`META`** | Revisa el prompt actual y propone cómo mejorarlo antes de responder. |
