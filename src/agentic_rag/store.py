from __future__ import annotations

import hashlib
import re
import sqlite3
from pathlib import Path
from typing import Any


def chunks(text: str, max_chars: int = 1100, overlap: int = 140) -> list[tuple[str | None, str]]:
    heading: str | None = None
    groups: list[tuple[str | None, str]] = []
    current: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            if current:
                groups.append((heading, "\n".join(current)))
                current = []
            heading = stripped.lstrip("# ").strip() or heading
        elif stripped:
            current.append(stripped)
    if current:
        groups.append((heading, "\n".join(current)))
    output: list[tuple[str | None, str]] = []
    for title, body in groups:
        while len(body) > max_chars:
            split_at = body.rfind(". ", 0, max_chars)
            if split_at < max_chars // 2:
                split_at = max_chars
            piece = body[:split_at].strip()
            if piece:
                output.append((title, piece))
            body = body[max(0, split_at - overlap):].strip()
        if body:
            output.append((title, body))
    return output


class SQLiteCorpus:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("""CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY, namespace TEXT NOT NULL, source_path TEXT NOT NULL,
                heading TEXT, body TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            db.execute("CREATE INDEX IF NOT EXISTS idx_chunks_namespace ON chunks(namespace)")
            db.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
                chunk_id UNINDEXED, namespace UNINDEXED, source_path UNINDEXED,
                heading, body, tokenize='unicode61 remove_diacritics 2'
            )""")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        return db

    def ingest(self, namespace: str, source_path: str, content: str) -> int:
        parsed = chunks(content)
        inserted = 0
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM chunks_fts WHERE namespace=? AND source_path=?", (namespace, source_path))
            db.execute("DELETE FROM chunks WHERE namespace=? AND source_path=?", (namespace, source_path))
            for index, (heading, body) in enumerate(parsed):
                chunk_id = hashlib.sha256(f"{namespace}\0{source_path}\0{index}\0{body}".encode()).hexdigest()[:20]
                db.execute("DELETE FROM chunks WHERE chunk_id=?", (chunk_id,))
                db.execute("DELETE FROM chunks_fts WHERE chunk_id=?", (chunk_id,))
                db.execute("INSERT INTO chunks(chunk_id,namespace,source_path,heading,body) VALUES(?,?,?,?,?)", (chunk_id, namespace, source_path, heading, body))
                db.execute("INSERT INTO chunks_fts(chunk_id,namespace,source_path,heading,body) VALUES(?,?,?,?,?)", (chunk_id, namespace, source_path, heading or "", body))
                inserted += 1
        return inserted

    @staticmethod
    def _fts_query(query: str) -> str:
        tokens = re.findall(r"[\w-]{2,}", query.lower())[:32]
        return " OR ".join('"' + token.replace('"', '""') + '"' for token in tokens)

    def search(self, namespace: str, query: str, limit: int = 8) -> list[dict[str, Any]]:
        expression = self._fts_query(query)
        if not expression:
            return []
        with self._connect() as db:
            rows = db.execute("""
                SELECT c.chunk_id,c.namespace,c.source_path,c.heading,c.body,bm25(chunks_fts,0,0,0,2.0,1.0) AS rank
                FROM chunks_fts JOIN chunks c ON c.chunk_id=chunks_fts.chunk_id
                WHERE chunks_fts MATCH ? AND c.namespace=?
                ORDER BY rank LIMIT ?
            """, (expression, namespace, limit)).fetchall()
        # Convert BM25's lower-is-better rank to a bounded display score.
        return [dict(row) | {"score": round(1 / (1 + abs(float(row["rank"]))), 4)} for row in rows]

    def count(self, namespace: str | None = None) -> int:
        with self._connect() as db:
            if namespace is None:
                return int(db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0])
            return int(db.execute("SELECT COUNT(*) FROM chunks WHERE namespace=?", (namespace,)).fetchone()[0])
