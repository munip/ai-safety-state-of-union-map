from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import json
import sqlite3
from pathlib import Path
from typing import Any, Generator

from ai_safety_map.ingest import Article


SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    organization TEXT NOT NULL,
    evidence_stream TEXT NOT NULL
        CHECK (evidence_stream IN ('frontier_claim', 'independent_observation')),
    document_type TEXT NOT NULL,
    listing_url TEXT NOT NULL DEFAULT '',
    host TEXT NOT NULL DEFAULT '',
    allowed_hosts_json TEXT NOT NULL DEFAULT '[]',
    config_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS taxonomy_versions (
    version TEXT PRIMARY KEY,
    effective_date TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS taxonomy_topics (
    version TEXT NOT NULL REFERENCES taxonomy_versions(version),
    topic_id TEXT NOT NULL,
    parent_id TEXT,
    category TEXT NOT NULL,
    pillar TEXT NOT NULL CHECK (pillar IN ('alignment', 'control', 'both')),
    description TEXT NOT NULL DEFAULT '',
    keywords_json TEXT NOT NULL,
    reference_ids_json TEXT NOT NULL DEFAULT '[]',
    PRIMARY KEY (version, topic_id),
    FOREIGN KEY (version, parent_id)
        REFERENCES taxonomy_topics(version, topic_id)
);
CREATE TABLE IF NOT EXISTS articles (
    url TEXT PRIMARY KEY,
    canonical_url TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(id),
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
    reviewed_hash TEXT,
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
    removed_count INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'success'
        CHECK (status IN ('success', 'failed')),
    error TEXT
);
CREATE TABLE IF NOT EXISTS source_health (
    source_id TEXT PRIMARY KEY REFERENCES sources(id),
    last_attempt_at TEXT NOT NULL,
    last_success_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('running', 'healthy', 'failed')),
    consecutive_failures INTEGER NOT NULL DEFAULT 0 CHECK (consecutive_failures >= 0),
    last_error TEXT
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
CREATE TABLE IF NOT EXISTS topic_assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_url TEXT NOT NULL,
    topic_id TEXT NOT NULL,
    taxonomy_version TEXT NOT NULL,
    evidence_statement_id INTEGER REFERENCES evidence_statements(id),
    review_status TEXT NOT NULL CHECK (review_status IN ('accepted', 'rejected')),
    rationale TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    confidence REAL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
    reviewed_hash TEXT,
    reviewed_at TEXT NOT NULL,
    UNIQUE (article_url, topic_id),
    FOREIGN KEY (article_url, topic_id)
        REFERENCES topic_candidates(article_url, topic_id),
    FOREIGN KEY (taxonomy_version, topic_id)
        REFERENCES taxonomy_topics(version, topic_id)
);
CREATE TABLE IF NOT EXISTS topic_urgency_assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id TEXT NOT NULL,
    taxonomy_version TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    urgency_score INTEGER NOT NULL CHECK (urgency_score BETWEEN 1 AND 5),
    confidence REAL NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    rationale TEXT NOT NULL,
    uncertainty TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    progress_status TEXT NOT NULL DEFAULT 'unassessed'
        CHECK (progress_status IN (
            'emerging', 'active', 'mitigation_underway',
            'partially_resolved', 'resolved', 'unassessed'
        )),
    assessor_type TEXT NOT NULL DEFAULT 'human'
        CHECK (assessor_type IN ('human', 'llm')),
    judge_provider TEXT,
    judge_model TEXT,
    reviewed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_current INTEGER NOT NULL DEFAULT 1 CHECK (is_current IN (0, 1)),
    CHECK (period_start <= period_end),
    FOREIGN KEY (taxonomy_version, topic_id)
        REFERENCES taxonomy_topics(version, topic_id)
);
CREATE INDEX IF NOT EXISTS idx_urgency_assessment_topic_period
    ON topic_urgency_assessments (topic_id, period_start, period_end, is_current);
CREATE TABLE IF NOT EXISTS urgency_assessment_evidence (
    assessment_id INTEGER NOT NULL
        REFERENCES topic_urgency_assessments(id) ON DELETE CASCADE,
    evidence_statement_id INTEGER NOT NULL REFERENCES evidence_statements(id),
    PRIMARY KEY (assessment_id, evidence_statement_id)
);
CREATE TABLE IF NOT EXISTS evidence_relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_statement_id INTEGER NOT NULL REFERENCES evidence_statements(id),
    target_statement_id INTEGER NOT NULL REFERENCES evidence_statements(id),
    relationship_type TEXT NOT NULL CHECK (
        relationship_type IN (
            'supports', 'contradicts', 'compares', 'extends', 'associated_with', 'causal'
        )
    ),
    direction TEXT NOT NULL DEFAULT 'source_to_target'
        CHECK (direction = 'source_to_target'),
    source_span TEXT,
    explanation TEXT NOT NULL,
    confidence REAL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
    review_status TEXT NOT NULL DEFAULT 'candidate'
        CHECK (review_status IN ('candidate', 'accepted', 'rejected')),
    submitted_by TEXT NOT NULL,
    reviewer TEXT,
    review_summary TEXT,
    reviewed_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (source_statement_id != target_statement_id),
    UNIQUE (source_statement_id, target_statement_id, relationship_type)
);
CREATE TABLE IF NOT EXISTS model_releases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    organization TEXT NOT NULL,
    model_name TEXT NOT NULL,
    version_label TEXT NOT NULL,
    release_date TEXT NOT NULL,
    source_statement_id INTEGER NOT NULL REFERENCES evidence_statements(id),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (organization, model_name, version_label)
);
CREATE TABLE IF NOT EXISTS model_lineage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    predecessor_release_id INTEGER NOT NULL REFERENCES model_releases(id),
    successor_release_id INTEGER NOT NULL REFERENCES model_releases(id),
    source_statement_id INTEGER NOT NULL REFERENCES evidence_statements(id),
    relation_type TEXT NOT NULL CHECK (
        relation_type IN ('succeeds', 'fine_tuned_from', 'compared_with')
    ),
    rationale TEXT NOT NULL,
    confidence REAL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
    review_status TEXT NOT NULL DEFAULT 'candidate'
        CHECK (review_status IN ('candidate', 'accepted', 'rejected')),
    reviewer TEXT,
    review_summary TEXT,
    reviewed_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (predecessor_release_id != successor_release_id),
    UNIQUE (predecessor_release_id, successor_release_id, relation_type)
);
CREATE TABLE IF NOT EXISTS review_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_type TEXT NOT NULL CHECK (
        subject_type IN (
            'topic', 'evidence', 'relationship', 'model_release', 'model_lineage'
        )
    ),
    subject_key TEXT NOT NULL,
    action TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    rationale TEXT NOT NULL,
    details_json TEXT NOT NULL DEFAULT '{}',
    occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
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
            "reviewed_hash": "TEXT",
            "is_current": "INTEGER NOT NULL DEFAULT 1",
        },
        "scan_runs": {
            "source_id": "TEXT",
            "new_count": "INTEGER NOT NULL DEFAULT 0",
            "changed_count": "INTEGER NOT NULL DEFAULT 0",
            "removed_count": "INTEGER NOT NULL DEFAULT 0",
            "status": "TEXT NOT NULL DEFAULT 'success'",
            "error": "TEXT",
        },
        "topic_urgency_assessments": {
            "progress_status": "TEXT NOT NULL DEFAULT 'unassessed'",
            "assessor_type": "TEXT NOT NULL DEFAULT 'human'",
            "judge_provider": "TEXT",
            "judge_model": "TEXT",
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


def save_source_metadata(
    connection: sqlite3.Connection,
    source: dict[str, Any],
) -> None:
    allowed_hosts = source.get("allowed_hosts", [source["host"]])
    with connection:
        connection.execute(
            """
            INSERT INTO sources (
                id, name, organization, evidence_stream, document_type,
                listing_url, host, allowed_hosts_json, config_json, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                organization = excluded.organization,
                evidence_stream = excluded.evidence_stream,
                document_type = excluded.document_type,
                listing_url = excluded.listing_url,
                host = excluded.host,
                allowed_hosts_json = excluded.allowed_hosts_json,
                config_json = excluded.config_json,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                source["id"],
                source["name"],
                source["organization"],
                source["evidence_stream"],
                source.get("document_type", "article"),
                source["listing_url"],
                source["host"],
                json.dumps(allowed_hosts, sort_keys=True),
                json.dumps(source, sort_keys=True),
            ),
        )


def save_taxonomy(
    connection: sqlite3.Connection,
    version: str,
    topics: list[dict[str, Any]],
    effective_date: str | None = None,
) -> None:
    with connection:
        connection.execute(
            """
            INSERT INTO taxonomy_versions (version, effective_date)
            VALUES (?, ?)
            ON CONFLICT(version) DO UPDATE SET
                effective_date = COALESCE(excluded.effective_date, taxonomy_versions.effective_date)
            """,
            (version, effective_date),
        )
        for topic in topics:
            connection.execute(
                """
                INSERT INTO taxonomy_topics (
                    version, topic_id, parent_id, category, pillar,
                    description, keywords_json, reference_ids_json
                ) VALUES (?, ?, NULL, ?, ?, ?, ?, ?)
                ON CONFLICT(version, topic_id) DO UPDATE SET
                    category = excluded.category,
                    pillar = excluded.pillar,
                    description = excluded.description,
                    keywords_json = excluded.keywords_json,
                    reference_ids_json = excluded.reference_ids_json
                """,
                (
                    version,
                    topic["id"],
                    topic["category"],
                    topic["pillar"],
                    topic.get("description", ""),
                    json.dumps(topic["keywords"], sort_keys=True),
                    json.dumps(topic.get("reference_ids", []), sort_keys=True),
                ),
            )
        for topic in topics:
            parent_id = topic.get("parent_id")
            if parent_id:
                connection.execute(
                    """
                    UPDATE taxonomy_topics SET parent_id = ?
                    WHERE version = ? AND topic_id = ?
                    """,
                    (parent_id, version, topic["id"]),
                )


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def record_source_attempt(connection: sqlite3.Connection, source_id: str) -> None:
    attempted_at = _utc_now()
    with connection:
        connection.execute(
            """
            INSERT INTO source_health (
                source_id, last_attempt_at, status, consecutive_failures
            ) VALUES (?, ?, 'running', 0)
            ON CONFLICT(source_id) DO UPDATE SET
                last_attempt_at = excluded.last_attempt_at,
                status = 'running'
            """,
            (source_id, attempted_at),
        )


def record_source_success(connection: sqlite3.Connection, source_id: str) -> None:
    completed_at = _utc_now()
    with connection:
        connection.execute(
            """
            INSERT INTO source_health (
                source_id, last_attempt_at, last_success_at, status,
                consecutive_failures, last_error
            ) VALUES (?, ?, ?, 'healthy', 0, NULL)
            ON CONFLICT(source_id) DO UPDATE SET
                last_success_at = excluded.last_success_at,
                status = 'healthy',
                consecutive_failures = 0,
                last_error = NULL
            """,
            (source_id, completed_at, completed_at),
        )


def record_source_failure(
    connection: sqlite3.Connection,
    source_id: str,
    error: str,
) -> None:
    failed_at = _utc_now()
    error_summary = error.strip()[:1000] or "Source scan failed without an error message."
    with connection:
        connection.execute(
            """
            INSERT INTO source_health (
                source_id, last_attempt_at, status, consecutive_failures, last_error
            ) VALUES (?, ?, 'failed', 1, ?)
            ON CONFLICT(source_id) DO UPDATE SET
                status = 'failed',
                consecutive_failures = source_health.consecutive_failures + 1,
                last_error = excluded.last_error
            """,
            (source_id, failed_at, error_summary),
        )
        connection.execute(
            """
            INSERT INTO scan_runs (
                completed_at, article_count, source_id, status, error
            ) VALUES (?, 0, ?, 'failed', ?)
            """,
            (failed_at, source_id, error_summary),
        )


def list_source_health(connection: sqlite3.Connection) -> list[tuple[Any, ...]]:
    return connection.execute(
        """
        SELECT s.id, s.name, sh.status, sh.last_attempt_at,
               sh.last_success_at, sh.consecutive_failures, sh.last_error
        FROM sources AS s
        LEFT JOIN source_health AS sh ON sh.source_id = s.id
        ORDER BY s.id
        """
    ).fetchall()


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
            connection.execute(
                """
                INSERT OR IGNORE INTO sources (
                    id, name, organization, evidence_stream, document_type
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    article.source_id,
                    article.source_name,
                    article.organization,
                    article.evidence_stream,
                    article.document_type,
                ),
            )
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
                if change_type == "changed":
                    connection.execute(
                        """
                        UPDATE topic_candidates SET is_current = 0
                        WHERE article_url = ?
                        """,
                        (article.url,),
                    )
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
                    category=CASE WHEN topic_candidates.review_status = 'candidate'
                        THEN excluded.category ELSE topic_candidates.category END,
                    pillar=CASE WHEN topic_candidates.review_status = 'candidate'
                        THEN excluded.pillar ELSE topic_candidates.pillar END,
                    match_count=excluded.match_count,
                    excerpt=CASE WHEN topic_candidates.review_status = 'candidate'
                        THEN excluded.excerpt ELSE topic_candidates.excerpt END,
                    taxonomy_version=CASE WHEN topic_candidates.review_status = 'candidate'
                        THEN excluded.taxonomy_version ELSE topic_candidates.taxonomy_version END,
                    is_current=CASE WHEN topic_candidates.review_status = 'candidate'
                        THEN 1 ELSE topic_candidates.is_current END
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
