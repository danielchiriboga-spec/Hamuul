---
name: harness-knowledge-graph
description: >-
  Local SQLite FTS5 (BM25) RAG index for Hamuul. Indexes EXPERIENCE.md,
  EXPERIENCE_ARCHIVE.md, and skills into knowledge_graph.json and
  knowledge_index.sqlite via knowledge_index.py with SHA-256 content digest and
  atomic publishing.
---

# Hamuul Knowledge Graph (Local FTS5 Index)

Enables fast, structured lookup over living memory (`EXPERIENCE.md`, `EXPERIENCE_ARCHIVE.md`) and skills without loading full files into context as the knowledge base grows.

---

## 1. When to Activate
- During **Pre-Flight** when `EXPERIENCE.md` and history are large and you need lessons or skills on a specific topic.
- When building scoped briefs (`<= 1,500` tokens) for Swarm workers (`harness-swarm-orchestrator`).
- After approving new `EXPERIENCE.md` entries or adding skills, to refresh the index.

---

## 2. Using the Local Indexer (`knowledge_index.py`)
Lives at `~/.gemini/harness2/knowledge_index.py` (100% stdlib Python + SQLite FTS5, offline, zero external dependencies):

```powershell
# Rebuild index atomically (generates knowledge_index.sqlite and knowledge_graph.json)
python ~/.gemini/harness2/knowledge_index.py --build --root "<project_root>"

# Query relevant nodes (auto-rebuilds if SHA-256 content digest changed)
python ~/.gemini/harness2/knowledge_index.py --query "Vercel" --root "<project_root>" --limit 10
```

### Index Structure (`knowledge_graph.json` + `knowledge_index.sqlite`)
- **Nodes (`nodes`):** `rule`, `lesson`, `win` (`## Winning Patterns`), `archived_lesson`, and `skill`.
- **Integrity:** SHA-256 digest over raw source bytes, full-text FTS5 indexing (no 240-char truncation), and atomic publishing under an exclusive file lock.
- **`--query` output:** JSON `{ "query", "count", "results": [...] }` ranked by BM25.
