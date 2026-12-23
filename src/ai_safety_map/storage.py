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
    content_hash TEXT NOT NULL DEFAULT '',
    last_seen_at TEXT NOT NULL DEFAULT '',
    is_current INTEGER NOT NULL DEFAULT 1 CHECK (is_current IN (0, 1)),
    last_change TEXT NOT NULL DEFAULT 'new',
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
    article_count INTEGER NOT NULL,
    source_id TEXT,
    new_count INTEGER NOT NULL DEFAULT 0,
    changed_count INTEGER NOT NULL DEFAULT 0,
    removed_count INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS document_versions (
    article_url TEXT NOT NULL REFERENCES articles(url) ON DELETE CASCADE,
    content_hash TEXT NOT NULL,
    title TEXT NOT NULL,
    observed_at TEXT NOT NULL,
    change_type TEXT NOT NULL CHECK (change_type IN ('new', 'changed')),
    PRIMARY KEY (article_url, content_hash)
);
CREATE TABLE IF NOT EXISTS source_checkpoints (
    source_id TEXT PRIMARY KEY,
    completed_at TEXT NOT NULL,
    last_seen_url TEXT NOT NULL,
    article_count INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS evidence_statements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_url TEXT NOT NULL REFERENCES articles(url) ON DELETE CASCADE,
    source_hash TEXT NOT NULL,
    statement_type TEXT NOT NULL CHECK (
        statement_type IN (
            'publisher_claim', 'observed_measurement',
            'external_critique', 'policy_commitment'
        )
    ),
    statement_text TEXT NOT NULL,
    char_start INTEGER NOT NULL CHECK (char_start >= 0),
    char_end INTEGER NOT NULL CHECK (char_end > char_start),
    source_locator TEXT,
    subject TEXT,
    model_version TEXT,
    statement_date TEXT,
    method TEXT,
    result TEXT,
    limitations TEXT,
    evidence_stream TEXT NOT NULL
        CHECK (evidence_stream IN ('frontier_claim', 'independent_observation')),
    taxonomy_version TEXT NOT NULL,
    extraction_method TEXT NOT NULL,
    confidence REAL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
    review_status TEXT NOT NULL DEFAULT 'candidate'
        CHECK (review_status IN ('candidate', 'accepted', 'rejected')),
    review_summary TEXT,
    reviewer TEXT,
    reviewed_at TEXT,
    is_current INTEGER NOT NULL DEFAULT 1 CHECK (is_current IN (0, 1)),
    UNIQUE (article_url, source_hash, char_start, char_end, statement_type)
);
CREATE INDEX IF NOT EXISTS idx_evidence_review_queue
    ON evidence_statements (review_status, is_current);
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
            "content_hash": "TEXT NOT NULL DEFAULT ''",
            "last_seen_at": "TEXT NOT NULL DEFAULT ''",
            "is_current": "INTEGER NOT NULL DEFAULT 1",
            "last_change": "TEXT NOT NULL DEFAULT 'unknown'",
        },
        "topic_candidates": {
            "taxonomy_version": "TEXT NOT NULL DEFAULT '0.1.0'",
            "review_summary": "TEXT",
            "reviewed_by": "TEXT",
            "reviewed_at": "TEXT",
            "is_current": "INTEGER NOT NULL DEFAULT 1",
        },
        "scan_runs": {
            "source_id": "TEXT",
            "new_count": "INTEGER NOT NULL DEFAULT 0",
            "changed_count": "INTEGER NOT NULL DEFAULT 0",
            "removed_count": "INTEGER NOT NULL DEFAULT 0",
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
    *,
    index_complete: bool = False,
) -> None:
    if not records:
        return
    source_ids = {article.source_id for article, _ in records}
    if index_complete and len(source_ids) != 1:
        raise ValueError("A complete source index must be saved one source at a time.")
    counts_by_source = {
        source_id: {"new": 0, "changed": 0, "removed": 0}
        for source_id in source_ids
    }
    seen_by_source: dict[str, set[str]] = {}
    retrieved_by_source: dict[str, str] = {}
    with connection:
        for article, candidates in records:
            seen_by_source.setdefault(article.source_id, set()).add(article.url)
            retrieved_by_source[article.source_id] = article.retrieved_at
            previous = connection.execute(
                "SELECT content_hash FROM articles WHERE url = ?",
                (article.url,),
            ).fetchone()
            change_type = (
                "new"
                if previous is None
                else "unchanged"
                if previous[0] == article.content_hash
                else "changed"
            )
            if change_type != "unchanged":
                counts_by_source[article.source_id][change_type] += 1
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
                    updated_at, content_hash, last_seen_at, is_current, last_change,
                    summary, first_seen_at, retrieved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?)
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
                    content_hash=excluded.content_hash,
                    last_seen_at=excluded.last_seen_at,
                    is_current=1,
                    last_change=excluded.last_change,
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
                    article.content_hash,
                    article.retrieved_at,
                    change_type,
                    article.summary,
                    article.retrieved_at,
                    article.retrieved_at,
                ),
            )
            if change_type != "unchanged":
                connection.execute(
                    """
                    INSERT OR IGNORE INTO document_versions
                        (article_url, content_hash, title, observed_at, change_type)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        article.url,
                        article.content_hash,
                        article.title,
                        article.retrieved_at,
                        change_type,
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
        for source_id, seen_urls in seen_by_source.items():
            removed_count = 0
            if index_complete:
                placeholders = ", ".join("?" for _ in seen_urls)
                result = connection.execute(
                    f"""
                    UPDATE articles SET is_current = 0, last_change = 'removed'
                    WHERE source_id = ? AND is_current = 1 AND url NOT IN ({placeholders})
                    """,
                    (source_id, *sorted(seen_urls)),
                )
                removed_count = result.rowcount
                counts_by_source[source_id]["removed"] += removed_count
                connection.execute(
                    """
                    UPDATE topic_candidates SET is_current = 0
                    WHERE review_status = 'candidate'
                      AND article_url IN (SELECT url FROM articles WHERE source_id = ? AND is_current = 0)
                    """,
                    (source_id,),
                )
            last_seen_url = max(seen_urls)
            completed_at = retrieved_by_source[source_id]
            connection.execute(
                """
                INSERT INTO source_checkpoints
                    (source_id, completed_at, last_seen_url, article_count)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(source_id) DO UPDATE SET
                    completed_at = excluded.completed_at,
                    last_seen_url = excluded.last_seen_url,
                    article_count = excluded.article_count
                """,
                (source_id, completed_at, last_seen_url, len(seen_urls)),
            )
            connection.execute(
                """
                INSERT INTO scan_runs
                    (completed_at, article_count, source_id, new_count, changed_count, removed_count)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    completed_at,
                    len(seen_urls),
                    source_id,
                    counts_by_source[source_id]["new"],
                    counts_by_source[source_id]["changed"],
                    removed_count,
                ),
            )
