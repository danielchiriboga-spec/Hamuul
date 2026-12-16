---
name: harness-unstuck
description: >-
  Desbloqueo práctico y degradación elegante (Plan B / C) para Harness². Cuando una
  ruta choca con un limitante real (falta CLI local, usuario fuera del PC/en móvil,
  API sin cuota o servicio no conectado), propone de inmediato 2–3 alternativas
  funcionales legítimas en 1 clic sin rendirse pasivamente ni evadir controles de seguridad.
---

# `harness-unstuck` — Plan B Práctico y Degradación Elegante

**Principio central (*Bloqueo ≠ Fin de Tarea*):** nunca respondas simplemente *"no se puede"* cuando falte una herramienta, estés operando de forma remota desde el teléfono o una ruta principal falle.

---

## 1. Límite de Seguridad Inquebrantable
- Busca **únicamente alternativas legítimas**.
- **Nunca** eludas controles de acceso, permisos, autenticación, pagos ni CAPTCHAs, y **nunca** inventes datos no verificados para simular avance.

---

## 2. Matriz de Desbloqueo Rápido (Plan B / Plan C)

| Limitante Real Detectado | Alternativas Prácticas Inmediatas |
| :--- | :--- |
| **Falta CLI o binario local en PC** (`ffmpeg`, `yt-dlp`, `ghidra`, etc.) | 1) Resolver con herramientas ya activas (`read_file` multimodal, `gemini-api`, `search_web`, Python estándar). 2) Ofrecer instalación limpia en 1 comando si aplica. 3) Relevo nube/móvil. |
| **Usuario fuera del PC / desde el móvil** | Nunca exigir flujos complejos de escritorio. Proponer relevo rápido: pegar análisis/resumen desde la app móvil de **Gemini** aquí, subir archivo/captura a **Google Drive** (`gdrive`) o **Gmail** (`gmail`) —si el plugin está apagado, enlaza primero `customization://<dir>` para encenderlo— y ofrecer siguientes pasos con `ask_question` en 1 clic. |
| **API o modelo sin cuota / saturado (`429`/`503`)** | Priorizar ejecución determinista local (Python/SQLite/scripts) o lotes más pequeños antes de degradar a un modelo alternativo disponible. |
| **Plugin apagado o servicio sin sesión** | Entregar enlace directo `[Plugin](customization://<dir>)` para activarlo en vivo sin reiniciar + ofrecer una vía alternativa que no dependa de ese plugin. |
| **Contradicción técnica ("mejorar X empeora Y")** | Aplicar Primeros Principios (`harness-minimal-core`) o invocar `egm-inventive-catalyst` (TRIZ) antes de descartar el objetivo. |

---

## 3. Formato Obligatorio Ante Cualquier Bloqueo
1. **Diagnóstico honesto (1 frase):** qué limitante real bloquea la ruta A.
2. **2–3 rutas prácticas (Plan B / C) vía `ask_question` (1 clic):** ordenadas de menor a mayor fricción para que el usuario elija sin escribir de más.
