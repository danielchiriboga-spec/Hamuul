---
name: harness-knowledge-graph
description: >-
  Índice RAG local FTS5 (BM25) para Harness². Indexa EXPERIENCE.md,
  EXPERIENCE_ARCHIVE.md y skills en knowledge_graph.json y knowledge_index.sqlite
  mediante knowledge_index.py con digest SHA-256 de contenido y publicación atómica.
---

# Harness² Knowledge Graph (Índice FTS5 Local)

Esta habilidad permite consultar de forma rápida y estructurada la memoria viva (`EXPERIENCE.md`, `EXPERIENCE_ARCHIVE.md`) y el catálogo de skills sin cargar archivos completos al contexto cuando la base crezca.

---

## 1. Cuándo Activarla
- En **Pre-Flight** cuando `EXPERIENCE.md` y el historial sean extensos y necesites recuperar lecciones o skills sobre un tema puntual.
- Al construir `briefs` acotados (~1,500 tokens) para workers del Enjambre (`harness-swarm-orchestrator`).
- Tras aprobar nuevas entradas en `EXPERIENCE.md` o añadir skills, para refrescar el índice.

---

## 2. Uso del Indexador Local (`knowledge_index.py`)

El script vive en `~/.gemini/harness2/knowledge_index.py` (100% Python estándar con SQLite FTS5, sin red ni dependencias externas):

```powershell
# Reconstruir índice atómicamente (genera knowledge_index.sqlite y knowledge_graph.json)
python ~/.gemini/harness2/knowledge_index.py --build --root "<ruta_proyecto>"

# Consultar nodos relevantes (reconstruye automáticamente si cambió el SHA-256 del contenido)
python ~/.gemini/harness2/knowledge_index.py --query "Vercel" --root "<ruta_proyecto>" --limit 10
```

### Estructura del Índice (`knowledge_graph.json` + `knowledge_index.sqlite`)
- **Nodos (`nodes`):** `rule`, `lesson`, `win` (sección `## Patrones Ganadores`), `archived_lesson` y `skill`.
- **Integridad:** Digest SHA-256 sobre los bytes reales de cada fuente, indexación FTS5 del texto completo (sin truncado a 240 chars) y publicación atómica con lock exclusivo.
- **Salida de `--query`:** JSON `{ "query", "count", "results": [...] }` ordenado por BM25.
