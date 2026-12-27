# Reference Catalog — `harness-router` (On-Demand Load)

Loaded only when a task needs installed plugin links, equivalent slash commands, or style shortcuts.

---

## 1. On-Demand Installed Plugins (1-Click Link `customization://<dir>`)

| Use Case | Plugin(s) (1-Click Link) |
| :--- | :--- |
| **GCP / gcloud infrastructure** | [Google Cloud](customization://google-cloud-developer) |
| **Web debugging / LCP / a11y** | [Chrome DevTools](customization://chrome-devtools-plugin) |
| **GCP Data (BigQuery/Spark/Airflow/dbt)** | [Data Agent Kit](customization://data-agent-kit-plugin) |
| **Native mobile apps (Flutter/Dart/Android)** | [Flutter](customization://flutter), [Android CLI](customization://android-cli-plugin) |
| **Unity games (C#)** | [Unity](customization://unity) |
| **n8n automations** | [n8n](customization://n8n-skills) |
| **Visual design & review** | [Canva](customization://canva) |
| **Versioned official docs** | [Context7](customization://context7) |
| **Web deploy / Next.js / domains** | [Vercel](customization://vercel-plugin) |
| **Postgres / Auth / Hosting** | [Supabase](customization://supabase), [Firebase](customization://firebase) |
| **Google Workspace** | [Google Sheets](customization://gsheets), [Google Docs](customization://gdocs), [Google Calendar](customization://gcalendar), [Google Slides](customization://gslides), [Google Drive](customization://gdrive), [Gmail](customization://gmail) |
| **Science & Robotics** | [Chemistry](customization://chemistry), [Genomics](customization://genomics), [Structural Biology](customization://structural-biology), [Scientific Literature](customization://scientific-literature), [Robotics](customization://robotics) |

---

## 2. Alignment Commands (`/grill-me`, `/plan`, `/boost`, `/teamwork`, `/goal`, `/schedule`, `/browser`, `/learn`, `/compact`)

Agents **cannot** invoke UI slash commands directly. Offer actionable choices via `ask_question` (**never** in `direct`), except `/compact` which is a 1-line manual reminder after ~40 steps or a major milestone:

| Command / Mode | When to Offer | Equivalent Internal Flow |
| :--- | :--- | :--- |
| **`/grill-me`** | New project or open-ended design with unknowns. | Structured interview (`ask_question`) before designing. |
| **`/plan`** | Medium or complex multi-file changes. | Step-by-step alignment before editing. |
| **`/boost`** | Hard coding, security, or architecture problem. | ToT (`harness-advanced-reasoning`) -> EGM -> `harness-verification-judge`. |
| **`/teamwork`** | 2+ parallel fronts from the start. | Team under `harness-swarm-orchestrator` (DAG + `share` + *Skip-Level*). |
| **`/goal`** | Long-running task requiring full persistence. | Exhaustive execution with continuous verification until done. |
| **`/schedule`** | Reminders or recurring tasks. | Scheduling via the `schedule` tool. |
| **`/browser`** | Web/app navigation or UI interaction in Chrome. | Direct delegation to the `browser` subagent (`flash`). |
| **`/learn`** | After correcting the agent or solving complex setup. | Persist lesson to `EXPERIENCE.md` and affected `SKILL.md`. |
| **`/compact`** | Long conversation (`>40` steps) or milestone close. | 1-line reminder for the user to compact the thread. |

---

## 3. Style & Reasoning Shortcuts

| Shortcut | Exact Behavior |
| :--- | :--- |
| **`/ELI5` or `/ELI10`** | Simple explanation with zero jargon. |
| **`/HUMAN`** | Natural, approachable tone without robotic phrasing. |
| **`/ALT3`** | 3 distinct approaches to the same idea. |
| **`/REDTEAM` or `/CRITIC`** | Adversarial audit hunting for flaws, risks, and weak points. |
| **`/TRUTH`** | Direct, objective answer with zero fluff. |
| **`/STEPBYSTEP` or `/ACTIONPLAN`** | Ordered, executable step-by-step plan. |
| **`META`** | Reviews the current prompt and suggests improvements before answering. |
