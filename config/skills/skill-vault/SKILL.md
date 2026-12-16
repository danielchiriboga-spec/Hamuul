---
name: skill-vault
description: >-
  Buscador y gestor bajo demanda del catálogo extendido de skills en la bóveda
  global (~/.gemini/skills_vault/). Permite localizar cualquier especialidad con
  SQLite FTS5 (BM25), leer su SKILL.md directo sin inflar el contexto o activarla
  temporalmente en un proyecto.
---

# Harness² Skill Vault (Bóveda Global Bajo Demanda)

Mantiene las ~350+ skills de especialidad fuera del contexto activo de cada proyecto, dejándolas indexadas y listas en `~/.gemini/skills_vault/` para consultarlas en milisegundos con cero costo de tokens en reposo.

---

## Cuándo Activarlo
- Cuando una tarea requiera una **especialidad técnica, de diseño, infraestructura o dominio** que no esté entre las skills activas actuales del proyecto.
- **Nunca** en consultas triviales de Fast-Path `direct`.

---

## Flujo de Uso en 1 Comando

1. **Buscar en la bóveda (BM25 local, < 50 ms):**
   ```powershell
   python ~/.gemini/skills_vault/skill_vault.py search "<tema o palabras clave>" --top 5
   ```
2. **Uso puntual (recomendado — cero archivos duplicados):**
   - Toma la ruta exacta `path` que devuelve el buscador y lee el archivo `SKILL.md` directamente con `read_file` para aplicar sus instrucciones en esa tarea.
3. **Uso recurrente en un proyecto (activar):**
   ```powershell
   python ~/.gemini/skills_vault/skill_vault.py activate <nombre-skill> --target "<ruta_del_proyecto>"
   ```
4. **Limpiar proyecto cuando ya no se necesite (devolver a la bóveda):**
   ```powershell
   python ~/.gemini/skills_vault/skill_vault.py deactivate <nombre-skill> --target "<ruta_del_proyecto>"
   ```
   *(Las skills centrales del harness están protegidas y nunca pueden moverse fuera de la carpeta activa).*
5. **Ver estado / estadísticas del índice:**
   ```powershell
   python ~/.gemini/skills_vault/skill_vault.py stats
   ```
