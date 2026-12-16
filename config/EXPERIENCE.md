# Memoria Global de Experiencia (Hamuul — Registro Episódico)
Registro de lecciones técnicas verificadas universales y patrones ganadores. El agente propone el diff y solo escribe con aprobación humana (`guard.py` / `force_ask`). Al superar `150` líneas o `15 KB`, archivar lo antiguo en `EXPERIENCE_ARCHIVE.md`.

## Historial de Lecciones Verificadas
- **[plugin-on-demand-catalog]:** Si una tarea requiere un plugin apagado (Vercel, Supabase, Canva, Context7, Workspace u otros), ofrecer activarlo en vivo con `customization://<dir>` y recordar apagarlo al terminar.

## Patrones Ganadores
- **[allowlist-first-hook]:** En Windows/PowerShell 5.1 nunca confiar en denylists regex sobre comandos; permitir solo comandos de lectura/verificación conocidos y exigir `force_ask` al resto, respaldado por canario real en `check_all.py`.
