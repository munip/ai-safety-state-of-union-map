from __future__ import annotations

from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Any, Iterator

from ai_safety_map.ingest import Article


SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
    url TEXT PRIMARY KEY,
    source_id TEXT NOT NULL,
    source_name TEXT NOT NULL,
    organization TEXT NOT NULL,
    evidence_stream TEXT NOT NULL CHECK (evidence_stream IN ('frontier_claim', 'independent_observation')),
    title TEXT NOT NULL,
    published_at TEXT,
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
    review_status TEXT NOT NULL DEFAULT 'candidate',
    PRIMARY KEY (article_url, topic_id)
);
CREATE TABLE IF NOT EXISTS scan_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    completed_at TEXT NOT NULL,
    article_count INTEGER NOT NULL
);
"""


@contextmanager
def connect(path: Path) -> Iterator[sqlite3.Connection]:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        with connection:
            yield connection
    finally:
        connection.close()


def save_records(
    connection: sqlite3.Connection,
    records: list[tuple[Article, list[dict[str, Any]]]],
) -> None:
    with connection:
        for article, candidates in records:
            connection.execute(
                """
                INSERT INTO articles (
                    url, source_id, source_name, organization, evidence_stream,
                    title, published_at, summary, first_seen_at, retrieved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(url) DO UPDATE SET
                    source_id=excluded.source_id,
                    source_name=excluded.source_name,
                    organization=excluded.organization,
                    evidence_stream=excluded.evidence_stream,
                    title=excluded.title,
                    published_at=excluded.published_at,
                    summary=excluded.summary,
                    retrieved_at=excluded.retrieved_at
                """,
                (
                    article.url,
                    article.source_id,
                    article.source_name,
                    article.organization,
                    article.evidence_stream,
                    article.title,
                    article.published_at,
                    article.summary,
                    article.retrieved_at,
                    article.retrieved_at,
                ),
            )
            connection.execute("DELETE FROM topic_candidates WHERE article_url = ?", (article.url,))
            connection.executemany(
                """
                INSERT INTO topic_candidates
                    (article_url, topic_id, category, pillar, match_count, excerpt)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        article.url,
                        candidate["topic_id"],
                        candidate["category"],
                        candidate["pillar"],
                        candidate["match_count"],
                        candidate["excerpt"],
                    )
                    for candidate in candidates
                ],
            )
        if records:
            connection.execute(
                "INSERT INTO scan_runs (completed_at, article_count) VALUES (?, ?)",
                (records[-1][0].retrieved_at, len(records)),
            )
