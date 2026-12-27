"""Local Knowledge Graph indexer (structured RAG) for Hamuul (Malorne).

Indexes EXPERIENCE.md, EXPERIENCE_ARCHIVE.md, and skills using only the Python
standard library + SQLite FTS5 with SHA-256 content digests and atomic publishing.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
import unicodedata
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Any

STOPWORDS = {
    "para", "como", "pero", "sobre", "entre", "desde", "hasta", "donde",
    "cuando", "todo", "toda", "todos", "todas", "este", "esta", "estos",
    "estas", "cada", "solo", "debe", "deben", "puede", "pueden", "antes",
    "despues", "siempre", "nunca", "regla", "reglas", "archivo", "archivos",
    "with", "from", "that", "this", "have", "will", "your", "when", "into",
    "only", "more", "than", "their", "about", "after", "before", "using",
    "used", "uses", "also", "then", "them", "they", "were", "been", "being",
}


def _normalize_text(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower()


def _clean_text(text: str) -> str:
    cleaned = re.sub(r"[`*_>#]", "", text)
    return re.sub(r"\s+", " ", cleaned).strip()


def _extract_title(text: str) -> str:
    bold = re.search(r"\*\*([^*]{2,80})\*\*", text)
    if bold:
        return _clean_text(bold.group(1))[:80]
    cleaned = _clean_text(text)
    first_sentence = re.split(r"[\.:]\s+", cleaned, maxsplit=1)[0]
    return first_sentence[:80]


def _extract_tags(text: str, extra: list[str] | None = None) -> list[str]:
    tags: list[str] = []
    seen: set[str] = set()

    def _add(tok: str) -> None:
        t = _normalize_text(tok.strip())
        if len(t) < 4 or t in STOPWORDS or t in seen or t.isdigit():
            return
        seen.add(t)
        tags.append(t)

    if extra:
        for item in extra:
            _add(item)

    for bracket in re.findall(r"\[([^\]]{2,40})\]", text):
        for part in re.split(r"[^a-zA-Z0-9áéíóúñü_-]+", bracket):
            _add(part)

    for token in re.findall(r"[a-zA-Z0-9áéíóúñü_-]{4,}", text):
        _add(token)
        if len(tags) >= 12:
            break
    return tags[:12]


def _parse_experience(path: Path, rel_source: str) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = []
    section = "lesson"
    counts = {"rule": 0, "win": 0, "lesson": 0}

    for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("## "):
            header = _normalize_text(line[3:].strip())
            if "protocolo" in header or "reglas base" in header or "protocol" in header or "base rules" in header:
                section = "rule"
            elif "ganador" in header or "playbook" in header or "winning" in header:
                section = "win"
            else:
                section = "lesson"
            continue

        if re.match(r"^[-*]\s+", line) or re.match(r"^\d+\.\s+", line):
            body = re.sub(r"^(?:[-*]|\d+\.)\s+", "", line)
            counts[section] += 1
            cleaned_full = _clean_text(body)
            nodes.append({
                "id": f"{section}:{counts[section]}",
                "type": section,
                "title": _extract_title(body),
                "source": rel_source,
                "tags": _extract_tags(body),
                "summary": cleaned_full[:240],
                "_full_text": cleaned_full,
            })
    return nodes


def _parse_archive(path: Path, rel_source: str) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = []
    idx = 0
    for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if re.match(r"^[-*]\s+", line) or re.match(r"^\d+\.\s+", line):
            body = re.sub(r"^(?:[-*]|\d+\.)\s+", "", line)
            idx += 1
            cleaned_full = _clean_text(body)
            nodes.append({
                "id": f"archive:{idx}",
                "type": "archived_lesson",
                "title": _extract_title(body),
                "source": rel_source,
                "tags": _extract_tags(body),
                "summary": cleaned_full[:240],
                "_full_text": cleaned_full,
            })
    return nodes


def _parse_skill(skill_md: Path, rel_source: str) -> dict[str, Any]:
    text = skill_md.read_text(encoding="utf-8", errors="ignore")
    name = skill_md.parent.name
    description = ""

    fm_match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if fm_match:
        fm = fm_match.group(1)
        m_name = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
        if m_name:
            name = m_name.group(1).strip().strip("\"'")
        m_desc = re.search(r"^description:\s*(>-|>|\|)?\s*(.*)$", fm, re.MULTILINE)
        if m_desc:
            inline = m_desc.group(2).strip()
            if inline:
                description = inline
            else:
                after = fm[m_desc.end():]
                desc_lines = []
                for line in after.splitlines():
                    if line.startswith("  ") or line.startswith("\t"):
                        desc_lines.append(line.strip())
                    elif line.strip():
                        break
                description = " ".join(desc_lines)

    if not description:
        for line in text.splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("---"):
                description = stripped
                break

    cleaned_full = _clean_text(description)
    return {
        "id": f"skill:{name}",
        "type": "skill",
        "title": _clean_text(name)[:80],
        "source": rel_source,
        "tags": _extract_tags(f"{name} {description}", extra=[name]),
        "summary": cleaned_full[:240],
        "_full_text": _clean_text(text)[:4000],
    }


@contextmanager
def _build_lock(root: Path, timeout_s: float = 10.0) -> Iterator[None]:
    lock_path = root / ".knowledge_index.lock"
    deadline = time.monotonic() + timeout_s
    fh = lock_path.open("a+b")
    try:
        if fh.tell() == 0:
            fh.write(b"0")
            fh.flush()
        locked = False
        while not locked:
            try:
                if os.name == "nt":
                    import msvcrt

                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
            except OSError:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timeout acquiring index lock at {lock_path}")
                time.sleep(0.05)
        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt

                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        fh.close()


def _collect_indexed_sources(root: Path) -> list[Path]:
    root_resolved = root.resolve()
    sources: list[Path] = []
    for name in ("EXPERIENCE.md", "EXPERIENCE_ARCHIVE.md"):
        p = root / name
        if p.is_file():
            sources.append(p)
    seen: set[Path] = set()
    for skills_dir in (root / ".agents" / "skills", root / "skills"):
        if not (skills_dir.exists() and skills_dir.is_dir()):
            continue
        for md in sorted(skills_dir.glob("*/SKILL.md")):
            resolved = md.resolve()
            if not resolved.is_relative_to(root_resolved):
                continue
            if resolved not in seen and md.is_file():
                seen.add(resolved)
                sources.append(md)
    sources.sort(key=lambda p: str(p.relative_to(root)).replace("\\", "/"))
    return sources


def _compute_sources_digest(root: Path) -> str:
    """Compute SHA-256 over the raw bytes of all indexed source files."""
    h = hashlib.sha256()
    for src in _collect_indexed_sources(root):
        rel = str(src.relative_to(root)).replace("\\", "/")
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(src.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def _write_sqlite_fts_atomic(root: Path, nodes: list[dict[str, Any]]) -> None:
    db_path = root / "knowledge_index.sqlite"
    tmp_db = root / f"knowledge_index.sqlite.{os.getpid()}.{time.time_ns()}.tmp"
    try:
        with closing(sqlite3.connect(str(tmp_db), timeout=10.0)) as conn:
            conn.execute("PRAGMA journal_mode=DELETE")
            try:
                conn.execute(
                    """
                    CREATE VIRTUAL TABLE nodes_fts USING fts5(
                        node_id UNINDEXED,
                        title,
                        tags,
                        summary,
                        tokenize='unicode61 remove_diacritics 2'
                    )
                    """
                )
            except sqlite3.OperationalError:
                conn.execute(
                    """
                    CREATE VIRTUAL TABLE nodes_fts USING fts5(
                        node_id UNINDEXED,
                        title,
                        tags,
                        summary,
                        tokenize='unicode61'
                    )
                    """
                )

            for node in nodes:
                conn.execute(
                    "INSERT INTO nodes_fts (node_id, title, tags, summary) VALUES (?, ?, ?, ?)",
                    (
                        node["id"],
                        _normalize_text(node.get("title", "")),
                        _normalize_text(" ".join(node.get("tags", []))),
                        _normalize_text(node.get("_full_text") or node.get("summary", "")),
                    ),
                )
            conn.commit()
            check = conn.execute("PRAGMA integrity_check").fetchone()
            if not check or check[0] != "ok":
                raise sqlite3.DatabaseError(f"Integrity check failed: {check}")

        for attempt in range(5):
            try:
                os.replace(tmp_db, db_path)
                break
            except PermissionError:
                if attempt == 4:
                    raise
                time.sleep(0.05)
    finally:
        if tmp_db.exists():
            try:
                tmp_db.unlink()
            except OSError:
                pass


def build_graph(root: Path) -> dict[str, Any]:
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Root directory does not exist: {root}")

    with _build_lock(root):
        digest = _compute_sources_digest(root)
        nodes: list[dict[str, Any]] = []
        root_resolved = root.resolve()

        exp_path = root / "EXPERIENCE.md"
        if exp_path.exists():
            nodes.extend(_parse_experience(exp_path, "EXPERIENCE.md"))

        archive_path = root / "EXPERIENCE_ARCHIVE.md"
        if archive_path.exists():
            nodes.extend(_parse_archive(archive_path, "EXPERIENCE_ARCHIVE.md"))

        skill_dirs = [d for d in (root / ".agents" / "skills", root / "skills") if d.exists() and d.is_dir()]
        seen_skills: set[Path] = set()
        for skills_dir in skill_dirs:
            for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
                resolved_md = skill_md.resolve()
                if resolved_md in seen_skills or not resolved_md.is_relative_to(root_resolved):
                    continue
                seen_skills.add(resolved_md)
                rel = str(skill_md.relative_to(root)).replace("\\", "/")
                nodes.append(_parse_skill(skill_md, rel))

        _write_sqlite_fts_atomic(root, nodes)

        public_nodes = [{k: v for k, v in n.items() if k != "_full_text"} for n in nodes]
        graph = {
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "sources_digest": digest,
            "nodes": public_nodes,
        }
        out_path = root / "knowledge_graph.json"
        tmp_json = root / f"knowledge_graph.json.{os.getpid()}.{time.time_ns()}.tmp"
        try:
            tmp_json.write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")
            for attempt in range(5):
                try:
                    os.replace(tmp_json, out_path)
                    break
                except PermissionError:
                    if attempt == 4:
                        raise
                    time.sleep(0.05)
        finally:
            if tmp_json.exists():
                try:
                    tmp_json.unlink()
                except OSError:
                    pass
        return graph


def _is_index_stale(root: Path, graph_path: Path) -> bool:
    db_path = root / "knowledge_index.sqlite"
    if not graph_path.exists() or not db_path.exists():
        return True
    try:
        stored = json.loads(graph_path.read_text(encoding="utf-8")).get("sources_digest")
    except (OSError, ValueError):
        return True
    return stored != _compute_sources_digest(root)


def query_graph(root: Path, term: str, limit: int = 10) -> dict[str, Any]:
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Root directory does not exist: {root}")

    graph_path = root / "knowledge_graph.json"
    db_path = root / "knowledge_index.sqlite"
    if _is_index_stale(root, graph_path):
        graph = build_graph(root)
    else:
        try:
            graph = json.loads(graph_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            graph = build_graph(root)

    needle = _normalize_text(term.strip())
    max_hits = max(0, limit)
    results: list[dict[str, Any]] = []

    if needle and max_hits > 0:
        tokens = [t for t in re.findall(r"[a-z0-9_]+", needle) if t]
        nodes_by_id = {n.get("id", ""): n for n in graph.get("nodes", [])}
        matched_ids: list[str] = []

        if tokens and db_path.exists():
            fts_sql = """
                SELECT node_id, bm25(nodes_fts, 10.0, 5.0, 2.0) AS rank
                FROM nodes_fts
                WHERE nodes_fts MATCH ?
                ORDER BY rank ASC
                LIMIT ?
            """
            for attempt in range(2):
                try:
                    with closing(sqlite3.connect(str(db_path), timeout=10.0)) as conn:
                        and_expr = " AND ".join(f'"{t}"*' for t in tokens)
                        rows = conn.execute(fts_sql, (and_expr, max_hits)).fetchall()
                        if not rows and len(tokens) > 1:
                            or_expr = " OR ".join(f'"{t}"*' for t in tokens)
                            rows = conn.execute(fts_sql, (or_expr, max_hits)).fetchall()
                        matched_ids = [r[0] for r in rows if r[0] in nodes_by_id]
                    break
                except sqlite3.DatabaseError:
                    if attempt == 0:
                        graph = build_graph(root)
                        nodes_by_id = {n.get("id", ""): n for n in graph.get("nodes", [])}
                    else:
                        raise

        if matched_ids:
            results = [nodes_by_id[nid] for nid in matched_ids[:max_hits]]
        else:
            scored: list[tuple[int, str, dict[str, Any]]] = []
            for node in graph.get("nodes", []):
                score = 0
                if needle in _normalize_text(node.get("title", "")):
                    score += 3
                if any(needle in _normalize_text(t) for t in node.get("tags", [])):
                    score += 2
                if needle in _normalize_text(node.get("summary", "")):
                    score += 1
                if score > 0:
                    scored.append((score, node.get("id", ""), node))
            scored.sort(key=lambda item: (-item[0], item[1]))
            results = [item[2] for item in scored[:max_hits]]

    return {"query": term, "count": len(results), "results": results}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hamuul Knowledge Graph Indexer")
    parser.add_argument("--build", action="store_true", help="Build JSON + SQLite FTS5 index")
    parser.add_argument("--query", type=str, default=None, help="Query relevant nodes as JSON")
    parser.add_argument("--root", type=str, default=None, help="Workspace root directory")
    parser.add_argument("--limit", type=int, default=10, help="Maximum results for --query")
    args = parser.parse_args(argv)

    root = Path(args.root) if args.root else Path(__file__).resolve().parent

    try:
        if args.build:
            graph = build_graph(root)
            count = len(graph["nodes"])
            print(f"NODES={count}")
            if count == 0:
                print("[ERROR] Index built with 0 nodes (missing or empty sources)", file=sys.stderr)
                return 1
            return 0
        if args.query is not None:
            payload = query_graph(root, args.query, limit=args.limit)
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            return 0
        parser.print_help()
        return 0
    except (FileNotFoundError, sqlite3.DatabaseError, TimeoutError) as exc:
        print(f"[ERROR] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
