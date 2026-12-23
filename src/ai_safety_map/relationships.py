from __future__ import annotations

import json
import re
import sqlite3
from datetime import date
from typing import Any


RELATIONSHIP_TYPES = {
    "supports",
    "contradicts",
    "compares",
    "extends",
    "associated_with",
    "causal",
}
LINEAGE_TYPES = {"succeeds", "fine_tuned_from", "compared_with"}


def _require_accepted_statement(connection: sqlite3.Connection, statement_id: int) -> None:
    statement = connection.execute(
        """
        SELECT review_status, is_current FROM evidence_statements WHERE id = ?
        """,
        (statement_id,),
    ).fetchone()
    if statement is None or statement[0] != "accepted" or not statement[1]:
        raise ValueError(
            f"Evidence statement {statement_id} must be accepted and current."
        )


def create_relationship(
    connection: sqlite3.Connection,
    *,
    source_statement_id: int,
    target_statement_id: int,
    relationship_type: str,
    source_span: str,
    explanation: str,
    submitted_by: str,
) -> int:
    if relationship_type not in RELATIONSHIP_TYPES:
        raise ValueError(f"Unknown relationship type: {relationship_type}")
    if source_statement_id == target_statement_id:
        raise ValueError("A relationship must connect two different statements.")
    if not source_span.strip() or len(source_span) > 500:
        raise ValueError("A relationship requires a source span of 1 to 500 characters.")
    if not explanation.strip():
        raise ValueError("A relationship explanation is required.")
    if not submitted_by.strip():
        raise ValueError("The relationship submitter is required.")
    _require_accepted_statement(connection, source_statement_id)
    _require_accepted_statement(connection, target_statement_id)
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO evidence_relationships (
                source_statement_id, target_statement_id, relationship_type,
                source_span, explanation, submitted_by
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                source_statement_id,
                target_statement_id,
                relationship_type,
                source_span.strip(),
                explanation.strip(),
                submitted_by.strip(),
            ),
        )
        relationship_id = cursor.lastrowid
        connection.execute(
            """
            INSERT INTO review_events (
                subject_type, subject_key, action, reviewer, rationale
            ) VALUES ('relationship', ?, 'created', ?, ?)
            """,
            (str(relationship_id), submitted_by.strip(), explanation.strip()),
        )
    return relationship_id


def list_relationships(
    connection: sqlite3.Connection,
    status: str = "candidate",
    limit: int = 50,
    include_stale: bool = False,
) -> list[tuple[Any, ...]]:
    if status not in {"candidate", "accepted", "rejected"}:
        raise ValueError(f"Unknown relationship review status: {status}")
    if not 1 <= limit <= 500:
        raise ValueError("Relationship queue limit must be between 1 and 500.")
    current_filter = "" if include_stale else "AND s.is_current = 1 AND t.is_current = 1"
    return connection.execute(
        f"""
        SELECT r.id, r.relationship_type, r.source_span, r.explanation,
               r.review_status, r.confidence, r.reviewer, r.reviewed_at,
               r.review_summary,
               s.statement_text, sa.title, sa.canonical_url, sa.url,
               t.statement_text, ta.title, ta.canonical_url, ta.url
        FROM evidence_relationships AS r
        JOIN evidence_statements AS s ON s.id = r.source_statement_id
        JOIN evidence_statements AS t ON t.id = r.target_statement_id
        JOIN articles AS sa ON sa.url = s.article_url
        JOIN articles AS ta ON ta.url = t.article_url
        WHERE r.review_status = ? {current_filter}
        ORDER BY r.created_at DESC, r.id DESC
        LIMIT ?
        """,
        (status, limit),
    ).fetchall()


def review_relationship(
    connection: sqlite3.Connection,
    *,
    relationship_id: int,
    decision: str,
    reviewer: str,
    summary: str,
    confidence: float | None = None,
) -> None:
    if decision not in {"accept", "reject"}:
        raise ValueError(f"Unknown relationship review decision: {decision}")
    if not reviewer.strip() or not summary.strip():
        raise ValueError("Reviewer and review summary are required.")
    if confidence is not None and not 0 <= confidence <= 1:
        raise ValueError("Review confidence must be between 0 and 1.")
    row = connection.execute(
        "SELECT review_status, source_statement_id, target_statement_id FROM evidence_relationships WHERE id = ?",
        (relationship_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Relationship does not exist: {relationship_id}")
    if row[0] != "candidate":
        raise ValueError(f"Relationship already has a {row[0]} decision.")
    if decision == "accept":
        _require_accepted_statement(connection, row[1])
        _require_accepted_statement(connection, row[2])
    with connection:
        connection.execute(
            """
            UPDATE evidence_relationships
            SET review_status = ?, reviewer = ?, reviewed_at = CURRENT_TIMESTAMP,
                confidence = ?, review_summary = ?
            WHERE id = ?
            """,
            (
                "accepted" if decision == "accept" else "rejected",
                reviewer.strip(),
                confidence,
                summary.strip(),
                relationship_id,
            ),
        )
        connection.execute(
            """
            INSERT INTO review_events (
                subject_type, subject_key, action, reviewer, rationale,
                details_json
            ) VALUES ('relationship', ?, ?, ?, ?, ?)
            """,
            (
                str(relationship_id),
                decision,
                reviewer.strip(),
                summary.strip(),
                json.dumps({"confidence": confidence}, sort_keys=True),
            ),
        )


def create_model_release(
    connection: sqlite3.Connection,
    *,
    organization: str,
    model_name: str,
    version_label: str,
    release_date: str,
    source_statement_id: int,
    submitted_by: str,
) -> int:
    if not all(value.strip() for value in (organization, model_name, version_label, submitted_by)):
        raise ValueError("Organization, model, version, and submitter are required.")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", release_date):
        raise ValueError("Release date must use YYYY-MM-DD.")
    try:
        date.fromisoformat(release_date)
    except ValueError as error:
        raise ValueError(f"Invalid model release date: {release_date}") from error
    _require_accepted_statement(connection, source_statement_id)
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO model_releases (
                organization, model_name, version_label, release_date, source_statement_id
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                organization.strip(),
                model_name.strip(),
                version_label.strip(),
                release_date,
                source_statement_id,
            ),
        )
        release_id = cursor.lastrowid
        connection.execute(
            """
            INSERT INTO review_events (
                subject_type, subject_key, action, reviewer, rationale
            ) VALUES ('model_release', ?, 'created', ?, ?)
            """,
            (
                str(release_id),
                submitted_by.strip(),
                f"Release recorded from accepted statement {source_statement_id}.",
            ),
        )
    return release_id


def create_model_lineage(
    connection: sqlite3.Connection,
    *,
    predecessor_release_id: int,
    successor_release_id: int,
    source_statement_id: int,
    relation_type: str,
    rationale: str,
    submitted_by: str,
) -> int:
    if relation_type not in LINEAGE_TYPES:
        raise ValueError(f"Unknown model lineage type: {relation_type}")
    if predecessor_release_id == successor_release_id:
        raise ValueError("Model lineage requires two different releases.")
    if not rationale.strip() or not submitted_by.strip():
        raise ValueError("Lineage rationale and submitter are required.")
    dates = connection.execute(
        """
        SELECT
            (SELECT release_date FROM model_releases WHERE id = ?),
            (SELECT release_date FROM model_releases WHERE id = ?)
        """,
        (predecessor_release_id, successor_release_id),
    ).fetchone()
    if dates is None or dates[0] is None or dates[1] is None:
        raise ValueError("Both model releases must exist.")
    if relation_type == "succeeds" and dates[0] > dates[1]:
        raise ValueError("A successor release cannot predate its predecessor.")
    _require_accepted_statement(connection, source_statement_id)
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO model_lineage (
                predecessor_release_id, successor_release_id,
                source_statement_id, relation_type, rationale
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                predecessor_release_id,
                successor_release_id,
                source_statement_id,
                relation_type,
                rationale.strip(),
            ),
        )
        lineage_id = cursor.lastrowid
        connection.execute(
            """
            INSERT INTO review_events (
                subject_type, subject_key, action, reviewer, rationale
            ) VALUES ('model_lineage', ?, 'created', ?, ?)
            """,
            (str(lineage_id), submitted_by.strip(), rationale.strip()),
        )
    return lineage_id


def list_model_releases(connection: sqlite3.Connection) -> list[tuple[Any, ...]]:
    return connection.execute(
        """
        SELECT mr.id, mr.organization, mr.model_name, mr.version_label,
               mr.release_date, es.statement_text, a.canonical_url, a.url
        FROM model_releases AS mr
        JOIN evidence_statements AS es ON es.id = mr.source_statement_id
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.review_status = 'accepted' AND es.is_current = 1
        ORDER BY mr.release_date, mr.organization, mr.model_name
        """
    ).fetchall()


def list_model_lineage(
    connection: sqlite3.Connection,
    status: str = "candidate",
) -> list[tuple[Any, ...]]:
    if status not in {"candidate", "accepted", "rejected"}:
        raise ValueError(f"Unknown model lineage status: {status}")
    return connection.execute(
        """
        SELECT ml.id, ml.relation_type, ml.rationale, ml.review_status,
               ml.confidence, ml.review_summary, p.organization, p.model_name, p.version_label,
               p.release_date, s.organization, s.model_name, s.version_label,
               s.release_date, es.statement_text, a.canonical_url, a.url
        FROM model_lineage AS ml
        JOIN model_releases AS p ON p.id = ml.predecessor_release_id
        JOIN model_releases AS s ON s.id = ml.successor_release_id
        JOIN evidence_statements AS es ON es.id = ml.source_statement_id
        JOIN articles AS a ON a.url = es.article_url
        WHERE ml.review_status = ? AND es.is_current = 1
        ORDER BY p.release_date, s.release_date, ml.id
        """,
        (status,),
    ).fetchall()


def review_model_lineage(
    connection: sqlite3.Connection,
    *,
    lineage_id: int,
    decision: str,
    reviewer: str,
    summary: str,
    confidence: float | None = None,
) -> None:
    if decision not in {"accept", "reject"}:
        raise ValueError(f"Unknown model lineage review decision: {decision}")
    if not reviewer.strip() or not summary.strip():
        raise ValueError("Reviewer and review summary are required.")
    if confidence is not None and not 0 <= confidence <= 1:
        raise ValueError("Review confidence must be between 0 and 1.")
    row = connection.execute(
        "SELECT review_status, source_statement_id FROM model_lineage WHERE id = ?",
        (lineage_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Model lineage does not exist: {lineage_id}")
    if row[0] != "candidate":
        raise ValueError(f"Model lineage already has a {row[0]} decision.")
    if decision == "accept":
        _require_accepted_statement(connection, row[1])
    with connection:
        connection.execute(
            """
            UPDATE model_lineage
            SET review_status = ?, reviewer = ?, reviewed_at = CURRENT_TIMESTAMP,
                confidence = ?, review_summary = ?
            WHERE id = ?
            """,
            (
                "accepted" if decision == "accept" else "rejected",
                reviewer.strip(),
                confidence,
                summary.strip(),
                lineage_id,
            ),
        )
        connection.execute(
            """
            INSERT INTO review_events (
                subject_type, subject_key, action, reviewer, rationale,
                details_json
            ) VALUES ('model_lineage', ?, ?, ?, ?, ?)
            """,
            (
                str(lineage_id),
                decision,
                reviewer.strip(),
                summary.strip(),
                json.dumps({"confidence": confidence}, sort_keys=True),
            ),
        )
