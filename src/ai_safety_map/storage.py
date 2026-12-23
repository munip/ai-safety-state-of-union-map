from __future__ import annotations

from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Any, Generator

from ai_safety_map.ingest import Article


SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
    url TEXT PRIMARY KEY,
    canonical_url TEXT NOT NULL,
    source_id TEXT NOT NULL,
    source_name TEXT NOT NULL,
    organization TEXT NOT NULL,
    publisher TEXT NOT NULL,
    document_type TEXT NOT NULL,
    evidence_stream TEXT NOT NULL CHECK (evidence_stream IN ('frontier_claim', 'independent_observation')),
    title TEXT NOT NULL,
    model_version TEXT,
    published_at TEXT,
    updated_at TEXT,
    summary TEXT NOT NULL,
    first_seen_at TEXT NOT NULL,
    retrieved_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS topic_candidates (
    article_url TEXT NOT NULL REFERENCES articles(url) ON DELETE CASCADE,
    topic_id TEXT NOT NULL,
    category TEXT NOT NULL,
    pillar TEXT NOT NULL,
    match_count INTEGER NOT NULL,
    excerpt TEXT NOT NULL,
    taxonomy_version TEXT NOT NULL DEFAULT '0.1.0',
    review_status TEXT NOT NULL DEFAULT 'candidate'
        CHECK (review_status IN ('candidate', 'accepted', 'rejected')),
    review_summary TEXT,
    reviewed_by TEXT,
    reviewed_at TEXT,
    is_current INTEGER NOT NULL DEFAULT 1 CHECK (is_current IN (0, 1)),
    PRIMARY KEY (article_url, topic_id)
);
CREATE TABLE IF NOT EXISTS scan_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    completed_at TEXT NOT NULL,
    article_count INTEGER NOT NULL
);
"""


@contextmanager
def connect(path: Path) -> Generator[sqlite3.Connection, None, None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        _migrate(connection)
        with connection:
            yield connection
    finally:
        connection.close()


def _migrate(connection: sqlite3.Connection) -> None:
    additions = {
        "articles": {
            "canonical_url": "TEXT",
            "publisher": "TEXT NOT NULL DEFAULT ''",
            "document_type": "TEXT NOT NULL DEFAULT 'article'",
            "model_version": "TEXT",
            "updated_at": "TEXT",
        },
        "topic_candidates": {
            "taxonomy_version": "TEXT NOT NULL DEFAULT '0.1.0'",
            "review_summary": "TEXT",
            "reviewed_by": "TEXT",
            "reviewed_at": "TEXT",
            "is_current": "INTEGER NOT NULL DEFAULT 1",
        },
    }
    for table, columns in additions.items():
        existing = {
            row[1] for row in connection.execute(f"PRAGMA table_info({table})")
        }
        for column, declaration in columns.items():
            if column not in existing:
                connection.execute(f"ALTER TABLE {table} ADD COLUMN {column} {declaration}")
    connection.execute(
        "UPDATE articles SET canonical_url = url WHERE canonical_url IS NULL OR canonical_url = ''"
    )
    connection.execute(
        "UPDATE articles SET publisher = organization WHERE publisher IS NULL OR publisher = ''"
    )
    connection.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_candidates_review_queue
        ON topic_candidates (review_status, is_current)
        """
    )


def save_records(
    connection: sqlite3.Connection,
    records: list[tuple[Article, list[dict[str, Any]]]],
    taxonomy_version: str = "0.1.0",
) -> None:
    with connection:
        for article, candidates in records:
            connection.execute(
                """
                UPDATE topic_candidates SET is_current = 0
                WHERE article_url = ? AND review_status = 'candidate'
                """,
                (article.url,),
            )
            connection.execute(
                """
                INSERT INTO articles (
                    url, canonical_url, source_id, source_name, organization, publisher,
                    document_type, evidence_stream, title, model_version, published_at,
                    updated_at, summary, first_seen_at, retrieved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(url) DO UPDATE SET
                    canonical_url=excluded.canonical_url,
                    source_id=excluded.source_id,
                    source_name=excluded.source_name,
                    organization=excluded.organization,
                    publisher=excluded.publisher,
                    document_type=excluded.document_type,
                    evidence_stream=excluded.evidence_stream,
                    title=excluded.title,
                    model_version=excluded.model_version,
                    published_at=excluded.published_at,
                    updated_at=excluded.updated_at,
                    summary=excluded.summary,
                    retrieved_at=excluded.retrieved_at
                """,
                (
                    article.url,
                    article.canonical_url,
                    article.source_id,
                    article.source_name,
                    article.organization,
                    article.organization,
                    article.document_type,
                    article.evidence_stream,
                    article.title,
                    article.model_version,
                    article.published_at,
                    article.updated_at,
                    article.summary,
                    article.retrieved_at,
                    article.retrieved_at,
                ),
            )
            connection.executemany(
                """
                INSERT INTO topic_candidates
                    (article_url, topic_id, category, pillar, match_count, excerpt,
                     taxonomy_version, is_current)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                ON CONFLICT(article_url, topic_id) DO UPDATE SET
                    category=excluded.category,
                    pillar=excluded.pillar,
                    match_count=excluded.match_count,
                    excerpt=excluded.excerpt,
                    taxonomy_version=excluded.taxonomy_version,
                    is_current=1
                """,
                [
                    (
                        article.url,
                        candidate["topic_id"],
                        candidate["category"],
                        candidate["pillar"],
                        candidate["match_count"],
                        candidate["excerpt"],
                        taxonomy_version,
                    )
                    for candidate in candidates
                ],
            )
        if records:
            connection.execute(
                "INSERT INTO scan_runs (completed_at, article_count) VALUES (?, ?)",
                (records[-1][0].retrieved_at, len(records)),
            )
