"""Local SQLite index for fast dedup and search."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from .models import Paper

_DB_PATH = Path("papers.db")


def _db_path(base: Optional[Path] = None) -> Path:
    return (base / "papers.db") if base else _DB_PATH


def get_connection(base: Optional[Path] = None) -> sqlite3.Connection:
    """Get a connection to the SQLite index."""
    path = _db_path(base)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    _ensure_schema(conn)
    return conn


def _ensure_schema(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS papers (
            key TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            authors TEXT,
            year INTEGER,
            venue TEXT,
            doi TEXT,
            arxiv_id TEXT,
            url TEXT,
            pdf_url TEXT,
            abstract TEXT,
            entry_type TEXT DEFAULT 'article',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_doi ON papers(doi);
        CREATE INDEX IF NOT EXISTS idx_arxiv ON papers(arxiv_id);
        CREATE VIRTUAL TABLE IF NOT EXISTS papers_fts USING fts5(
            key, title, authors, venue, abstract,
            content='papers',
            content_rowid='rowid'
        );
        CREATE TRIGGER IF NOT EXISTS papers_ai AFTER INSERT ON papers BEGIN
            INSERT INTO papers_fts(key, title, authors, venue, abstract)
            VALUES (new.key, new.title, new.authors, new.venue, new.abstract);
        END;
        CREATE TRIGGER IF NOT EXISTS papers_ad AFTER DELETE ON papers BEGIN
            INSERT INTO papers_fts(papers_fts, key, title, authors, venue, abstract)
            VALUES ('delete', old.key, old.title, old.authors, old.venue, old.abstract);
        END;
        CREATE TRIGGER IF NOT EXISTS papers_au AFTER UPDATE ON papers BEGIN
            INSERT INTO papers_fts(papers_fts, key, title, authors, venue, abstract)
            VALUES ('delete', old.key, old.title, old.authors, old.venue, old.abstract);
            INSERT INTO papers_fts(key, title, authors, venue, abstract)
            VALUES (new.key, new.title, new.authors, new.venue, new.abstract);
        END;
    """)


def upsert_paper(paper: Paper, base: Optional[Path] = None) -> None:
    """Insert or update a paper in the index."""
    conn = get_connection(base)
    key = paper.generate_key()
    conn.execute(
        """INSERT INTO papers (key, title, authors, year, venue, doi, arxiv_id, url, pdf_url, abstract, entry_type)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(key) DO UPDATE SET
             title=excluded.title, authors=excluded.authors, year=excluded.year,
             venue=excluded.venue, doi=excluded.doi, arxiv_id=excluded.arxiv_id,
             url=excluded.url, pdf_url=excluded.pdf_url, abstract=excluded.abstract,
             entry_type=excluded.entry_type, updated_at=CURRENT_TIMESTAMP""",
        (
            key,
            paper.title,
            ", ".join(paper.authors),
            paper.year,
            paper.venue,
            paper.doi,
            paper.arxiv_id,
            paper.url,
            paper.pdf_url,
            paper.abstract,
            paper.entry_type,
        ),
    )
    conn.commit()
    conn.close()


def search_papers(query: str, base: Optional[Path] = None) -> list[dict]:
    """Full-text search across papers."""
    conn = get_connection(base)
    rows = conn.execute(
        "SELECT p.* FROM papers_fts f JOIN papers p ON f.key = p.key WHERE papers_fts MATCH ? LIMIT 20",
        (query,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_paper(key: str, base: Optional[Path] = None) -> Optional[dict]:
    """Get a paper by key."""
    conn = get_connection(base)
    row = conn.execute("SELECT * FROM papers WHERE key = ?", (key,)).fetchone()
    conn.close()
    return dict(row) if row else None


def list_all_papers(base: Optional[Path] = None) -> list[dict]:
    """List all papers in the index."""
    conn = get_connection(base)
    rows = conn.execute("SELECT key, title, authors, year, venue FROM papers ORDER BY key").fetchall()
    conn.close()
    return [dict(r) for r in rows]
