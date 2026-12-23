from __future__ import annotations

from datetime import datetime, timezone
import json
import sqlite3
from typing import Any

from ai_safety_map.storage import save_taxonomy


REVIEW_STATUSES = {"candidate", "accepted", "rejected"}
REVIEW_DECISIONS = {"accept", "reject", "classify", "reclassify"}


def list_reviews(
    connection: sqlite3.Connection,
    status: str = "candidate",
    limit: int = 50,
    include_stale: bool = False,
) -> list[tuple[Any, ...]]:
    if status not in REVIEW_STATUSES:
        raise ValueError(f"Unknown review status: {status}")
    if not 1 <= limit <= 500:
        raise ValueError("Review queue limit must be between 1 and 500.")
    stale_filter = "" if include_stale else "AND tc.is_current = 1"
    return connection.execute(
        f"""
        SELECT tc.article_url, a.canonical_url, a.title, a.publisher, a.document_type,
               a.published_at, tc.topic_id, tc.category, tc.pillar, tc.review_status,
               tc.excerpt, tc.review_summary, tc.reviewed_by, tc.reviewed_at,
               tc.taxonomy_version, tc.is_current
        FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        WHERE tc.review_status = ? {stale_filter}
        ORDER BY COALESCE(a.published_at, a.retrieved_at) DESC, a.title, tc.topic_id
        LIMIT ?
        """,
        (status, limit),
    ).fetchall()


def apply_review(
    connection: sqlite3.Connection,
    *,
    article_url: str,
    topic_id: str,
    decision: str,
    reviewer: str,
    summary: str,
    excerpt: str | None,
    taxonomy: list[dict[str, Any]],
    taxonomy_version: str,
    new_topic_id: str | None = None,
    confidence: float | None = None,
    evidence_statement_id: int | None = None,
) -> None:
    if decision not in REVIEW_DECISIONS:
        raise ValueError(f"Unknown review decision: {decision}")
    if not reviewer.strip():
        raise ValueError("Reviewer name is required.")
    if not summary.strip():
        raise ValueError("A concise review summary or rejection rationale is required.")
    if confidence is not None and not 0 <= confidence <= 1:
        raise ValueError("Review confidence must be between 0 and 1.")
    if excerpt and len(excerpt) > 500:
        raise ValueError("Review excerpts must be 500 characters or fewer.")

    topic_by_id = {topic["id"]: topic for topic in taxonomy}
    if topic_id not in topic_by_id:
        raise ValueError(f"Unknown taxonomy topic: {topic_id}")
    if decision == "reclassify":
        if not new_topic_id or new_topic_id not in topic_by_id:
            raise ValueError("Reclassification requires a valid --new-topic.")
        if new_topic_id == topic_id:
            raise ValueError("The replacement topic must differ from the current topic.")
        if not excerpt:
            raise ValueError("Reclassification requires a short supporting --excerpt.")
    elif new_topic_id:
        raise ValueError("--new-topic is only valid for reclassification.")
    if decision == "classify" and not excerpt:
        raise ValueError("A new manual classification requires a short supporting --excerpt.")

    article = connection.execute(
        "SELECT content_hash FROM articles WHERE url = ?",
        (article_url,),
    ).fetchone()
    if article is None:
        raise ValueError(f"Article URL is not stored: {article_url}")
    if evidence_statement_id is not None:
        if decision not in {"accept", "classify", "reclassify"}:
            raise ValueError("Only accepted topic reviews can cite an evidence statement.")
        evidence = connection.execute(
            """
            SELECT 1 FROM evidence_statements
            WHERE id = ? AND article_url = ?
              AND review_status = 'accepted' AND is_current = 1
            """,
            (evidence_statement_id, article_url),
        ).fetchone()
        if evidence is None:
            raise ValueError(
                "A topic assessment can cite only an accepted, current evidence "
                "statement from the same article."
            )
    reviewed_hash = article[0]
    save_taxonomy(connection, taxonomy_version, taxonomy)

    def save_assessment(
        assessment_topic_id: str,
        review_status: str,
        rationale: str,
        cited_statement_id: int | None = None,
    ) -> None:
        connection.execute(
            """
            INSERT INTO topic_assessments (
                article_url, topic_id, taxonomy_version, review_status,
                evidence_statement_id, rationale, reviewer, confidence,
                reviewed_hash, reviewed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(article_url, topic_id) DO UPDATE SET
                taxonomy_version = excluded.taxonomy_version,
                review_status = excluded.review_status,
                evidence_statement_id = excluded.evidence_statement_id,
                rationale = excluded.rationale,
                reviewer = excluded.reviewer,
                confidence = excluded.confidence,
                reviewed_hash = excluded.reviewed_hash,
                reviewed_at = excluded.reviewed_at
            """,
            (
                article_url,
                assessment_topic_id,
                taxonomy_version,
                review_status,
                cited_statement_id,
                rationale,
                reviewer.strip(),
                confidence,
                reviewed_hash,
                reviewed_at,
            ),
        )

    existing = connection.execute(
        """
        SELECT excerpt, review_status FROM topic_candidates
        WHERE article_url = ? AND topic_id = ?
        """,
        (article_url, topic_id),
    ).fetchone()
    if decision in {"accept", "reject", "reclassify"} and existing is None:
        raise ValueError(f"No candidate exists for topic {topic_id}; use classify for a missed topic.")
    if decision == "classify" and existing is not None:
        raise ValueError(f"Topic {topic_id} already exists for this article; use accept or reject.")

    reviewed_at = datetime.now(timezone.utc).isoformat()
    with connection:
        if decision in {"accept", "reject"}:
            if decision == "accept":
                excerpt = excerpt or existing[0]
                if not excerpt:
                    raise ValueError("Accepting a candidate requires a supporting excerpt.")
            connection.execute(
                """
                UPDATE topic_candidates
                SET review_status = ?, review_summary = ?, reviewed_by = ?,
                    reviewed_at = ?, excerpt = ?, reviewed_hash = ?
                WHERE article_url = ? AND topic_id = ?
                """,
                ({"accept": "accepted", "reject": "rejected"}[decision],
                 summary.strip(), reviewer.strip(), reviewed_at, excerpt or existing[0],
                 reviewed_hash, article_url, topic_id),
            )
            review_status = "accepted" if decision == "accept" else "rejected"
            save_assessment(
                topic_id,
                review_status,
                summary.strip(),
                evidence_statement_id if decision == "accept" else None,
            )
            connection.execute(
                """
                INSERT INTO review_events (
                    subject_type, subject_key, action, reviewer, rationale, details_json
                ) VALUES ('topic', ?, ?, ?, ?, ?)
                """,
                (
                    f"{article_url}|{topic_id}",
                    decision,
                    reviewer.strip(),
                    summary.strip(),
                    json.dumps({"taxonomy_version": taxonomy_version}, sort_keys=True),
                ),
            )
            return

        if decision == "reclassify":
            connection.execute(
                """
                UPDATE topic_candidates
                SET review_status = 'rejected', review_summary = ?, reviewed_by = ?,
                    reviewed_at = ?, reviewed_hash = ?, is_current = 0
                WHERE article_url = ? AND topic_id = ?
                """,
                (f"Reclassified as {new_topic_id}: {summary.strip()}",
                 reviewer.strip(), reviewed_at, reviewed_hash, article_url, topic_id),
            )
            save_assessment(
                topic_id,
                "rejected",
                f"Reclassified as {new_topic_id}: {summary.strip()}",
            )

        chosen_topic_id = new_topic_id if decision == "reclassify" else topic_id
        chosen_topic = topic_by_id[chosen_topic_id]
        prior_target = connection.execute(
            """
            SELECT review_status FROM topic_candidates
            WHERE article_url = ? AND topic_id = ?
            """,
            (article_url, chosen_topic_id),
        ).fetchone()
        if prior_target and prior_target[0] != "candidate":
            raise ValueError(
                f"Topic {chosen_topic_id} already has a {prior_target[0]} decision."
            )
        connection.execute(
            """
            INSERT INTO topic_candidates (
                article_url, topic_id, category, pillar, match_count, excerpt,
                taxonomy_version, review_status, review_summary, reviewed_by,
                reviewed_at, reviewed_hash, is_current
            ) VALUES (?, ?, ?, ?, 0, ?, ?, 'accepted', ?, ?, ?, ?, 1)
            ON CONFLICT(article_url, topic_id) DO UPDATE SET
                category = excluded.category,
                pillar = excluded.pillar,
                excerpt = excluded.excerpt,
                taxonomy_version = excluded.taxonomy_version,
                review_status = 'accepted',
                review_summary = excluded.review_summary,
                reviewed_by = excluded.reviewed_by,
                reviewed_at = excluded.reviewed_at,
                is_current = 1
            """,
            (
                article_url,
                chosen_topic_id,
                chosen_topic["category"],
                chosen_topic["pillar"],
                excerpt,
                taxonomy_version,
                summary.strip(),
                reviewer.strip(),
                reviewed_at,
                reviewed_hash,
            ),
        )
        save_assessment(
            chosen_topic_id,
            "accepted",
            summary.strip(),
            evidence_statement_id,
        )
        connection.execute(
            """
            INSERT INTO review_events (
                subject_type, subject_key, action, reviewer, rationale, details_json
            ) VALUES ('topic', ?, ?, ?, ?, ?)
            """,
            (
                f"{article_url}|{topic_id}",
                decision,
                reviewer.strip(),
                summary.strip(),
                json.dumps(
                    {
                        "taxonomy_version": taxonomy_version,
                        "new_topic_id": new_topic_id,
                    },
                    sort_keys=True,
                ),
            ),
        )
