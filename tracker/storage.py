"""SQLite persistence for scrape runs and discovered posts."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional

DB_PATH = Path("tracker.db")


@dataclass
class PostRecord:
    portfolio: str
    platform: str
    handle: str
    post_id: str
    posted_at: Optional[datetime]
    content_snippet: str
    source_url: str


@contextmanager
def get_conn(db_path: Path = DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS scrape_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                started_at TEXT NOT NULL,
                completed_at TEXT,
                status TEXT NOT NULL,
                notes TEXT
            );

            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                portfolio TEXT NOT NULL,
                platform TEXT NOT NULL,
                handle TEXT NOT NULL,
                post_id TEXT NOT NULL,
                posted_at TEXT,
                content_snippet TEXT,
                source_url TEXT NOT NULL,
                discovered_at TEXT NOT NULL,
                UNIQUE(platform, handle, post_id)
            );
            """
        )
        conn.commit()


def create_run(status: str = "running", notes: str = "") -> int:
    with get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO scrape_runs(started_at, status, notes) VALUES (?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(), status, notes),
        )
        conn.commit()
        return int(cursor.lastrowid)


def close_run(run_id: int, status: str, notes: str = "") -> None:
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE scrape_runs
            SET completed_at = ?, status = ?, notes = ?
            WHERE id = ?
            """,
            (datetime.now(timezone.utc).isoformat(), status, notes, run_id),
        )
        conn.commit()


def upsert_posts(records: Iterable[PostRecord]) -> int:
    inserted = 0
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        for record in records:
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO posts(
                    portfolio, platform, handle, post_id, posted_at,
                    content_snippet, source_url, discovered_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.portfolio,
                    record.platform,
                    record.handle,
                    record.post_id,
                    record.posted_at.isoformat() if record.posted_at else None,
                    record.content_snippet,
                    record.source_url,
                    now,
                ),
            )
            if cursor.rowcount:
                inserted += 1
        conn.commit()
    return inserted


def load_posts(hours_back: int = 24) -> List[sqlite3.Row]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM posts
            WHERE discovered_at >= datetime('now', ?)
            ORDER BY portfolio, platform, COALESCE(posted_at, discovered_at) DESC
            """,
            (f"-{hours_back} hours",),
        ).fetchall()
    return rows


def load_all_posts() -> List[sqlite3.Row]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM posts
            ORDER BY portfolio, platform, COALESCE(posted_at, discovered_at) DESC
            """
        ).fetchall()
    return rows


def latest_run() -> Optional[Dict[str, str]]:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM scrape_runs ORDER BY id DESC LIMIT 1"
        ).fetchone()
    return dict(row) if row else None
