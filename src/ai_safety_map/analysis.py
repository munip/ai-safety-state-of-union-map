from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
import re
import sqlite3
from typing import Any


URGENCY_RUBRIC = {
    1: "Monitor: no near-term mitigation change is indicated by the reviewed evidence.",
    2: "Low: targeted monitoring or further investigation is appropriate.",
    3: "Moderate: documented mitigation work is warranted during the assessment period.",
    4: "High: mitigation, testing, or oversight should be prioritized during the period.",
    5: "Critical: the reviewer recommends immediate mitigation or governance action.",
}


@dataclass(frozen=True)
class ReportFilters:
    topic: str | None = None
    evidence_stream: str | None = None
    source: str | None = None
    model: str | None = None
    since: str | None = None
    until: str | None = None

    def validate(self) -> None:
        if self.evidence_stream not in {
            None,
            "frontier_claim",
            "independent_observation",
        }:
            raise ValueError(f"Unknown evidence stream: {self.evidence_stream}")
        for label, value in (("since", self.since), ("until", self.until)):
            if value is not None:
                _validate_date(value, label)
        if self.since and self.until and self.since > self.until:
            raise ValueError("--since must not be later than --until.")


def _validate_date(value: str, label: str) -> date:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"{label} date must use YYYY-MM-DD.")
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"Invalid {label} date: {value}") from error


def article_filter_sql(
    filters: ReportFilters,
    alias: str = "a",
) -> tuple[str, list[Any]]:
    if alias not in {"a", "sa", "ta"}:
        raise ValueError(f"Unsupported article query alias: {alias}")
    filters.validate()
    predicates: list[str] = []
    parameters: list[Any] = []
    if filters.topic:
        predicates.append(
            f"""
            EXISTS (
                SELECT 1 FROM topic_candidates AS filter_topic
                WHERE filter_topic.article_url = {alias}.url
                  AND filter_topic.topic_id = ?
                  AND filter_topic.is_current = 1
                  AND filter_topic.review_status != 'rejected'
            )
            """
        )
        parameters.append(filters.topic)
    if filters.evidence_stream:
        predicates.append(f"{alias}.evidence_stream = ?")
        parameters.append(filters.evidence_stream)
    if filters.source:
        predicates.append(f"{alias}.source_id = ?")
        parameters.append(filters.source)
    if filters.model:
        predicates.append(f"{alias}.model_version = ?")
        parameters.append(filters.model)
    date_expression = (
        f"COALESCE(substr({alias}.published_at, 1, 10), "
        f"substr({alias}.retrieved_at, 1, 10))"
    )
    if filters.since:
        predicates.append(f"{date_expression} >= ?")
        parameters.append(filters.since)
    if filters.until:
        predicates.append(f"{date_expression} <= ?")
        parameters.append(filters.until)
    return (" AND ".join(predicates) if predicates else "1 = 1", parameters)


def publication_analysis(
    connection: sqlite3.Connection,
    filters: ReportFilters | None = None,
) -> dict[str, list[tuple[Any, ...]]]:
    filters = filters or ReportFilters()
    where, parameters = article_filter_sql(filters)
    monthly = connection.execute(
        f"""
        SELECT substr(COALESCE(a.published_at, a.retrieved_at), 1, 7) AS month,
               a.evidence_stream, COUNT(*)
        FROM articles AS a
        WHERE a.is_current = 1 AND {where}
        GROUP BY month, a.evidence_stream
        ORDER BY month, a.evidence_stream
        """,
        parameters,
    ).fetchall()
    topics = connection.execute(
        f"""
        SELECT tc.topic_id, tc.category, COUNT(DISTINCT a.url)
        FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        WHERE tc.is_current = 1
          AND tc.review_status != 'rejected' AND {where}
        GROUP BY tc.topic_id, tc.category
        ORDER BY COUNT(DISTINCT a.url) DESC, tc.category
        """,
        parameters,
    ).fetchall()
    sources = connection.execute(
        f"""
        SELECT a.source_id, COALESCE(s.name, a.publisher), COUNT(*)
        FROM articles AS a
        LEFT JOIN sources AS s ON s.id = a.source_id
        WHERE a.is_current = 1 AND {where}
        GROUP BY a.source_id, COALESCE(s.name, a.publisher)
        ORDER BY COUNT(*) DESC, a.source_id
        """,
        parameters,
    ).fetchall()
    models = connection.execute(
        f"""
        SELECT COALESCE(a.model_version, 'Unspecified'), COUNT(*)
        FROM articles AS a
        WHERE a.is_current = 1 AND {where}
        GROUP BY COALESCE(a.model_version, 'Unspecified')
        ORDER BY COUNT(*) DESC, 1
        """,
        parameters,
    ).fetchall()
    return {"monthly": monthly, "topics": topics, "sources": sources, "models": models}


def create_urgency_assessment(
    connection: sqlite3.Connection,
    *,
    topic_id: str,
    taxonomy_version: str,
    period_start: str,
    period_end: str,
    urgency_score: int,
    confidence: float,
    rationale: str,
    uncertainty: str,
    reviewer: str,
    evidence_statement_ids: list[int],
) -> int:
    start = _validate_date(period_start, "period start")
    end = _validate_date(period_end, "period end")
    if start > end:
        raise ValueError("Assessment period start must not be later than its end.")
    if (
        isinstance(urgency_score, bool)
        or not isinstance(urgency_score, int)
        or not 1 <= urgency_score <= 5
    ):
        raise ValueError("Urgency score must be an integer from 1 to 5.")
    if not 0 <= confidence <= 1:
        raise ValueError("Assessment confidence must be between 0 and 1.")
    if not all(value.strip() for value in (topic_id, taxonomy_version, rationale, uncertainty, reviewer)):
        raise ValueError(
            "Topic, taxonomy version, rationale, uncertainty, and reviewer are required."
        )
    if not evidence_statement_ids:
        raise ValueError("At least one accepted, current evidence statement is required.")
    if len(set(evidence_statement_ids)) != len(evidence_statement_ids):
        raise ValueError("Evidence statement IDs must be unique.")
    topic = connection.execute(
        """
        SELECT 1 FROM taxonomy_topics
        WHERE version = ? AND topic_id = ?
        """,
        (taxonomy_version, topic_id),
    ).fetchone()
    if topic is None:
        raise ValueError(
            f"Unknown topic {topic_id!r} in taxonomy version {taxonomy_version!r}."
        )
    placeholders = ", ".join("?" for _ in evidence_statement_ids)
    evidence_count = connection.execute(
        f"""
        SELECT COUNT(*) FROM evidence_statements
        WHERE id IN ({placeholders})
          AND review_status = 'accepted' AND is_current = 1
        """,
        evidence_statement_ids,
    ).fetchone()[0]
    if evidence_count != len(evidence_statement_ids):
        raise ValueError("Every assessment citation must be an accepted, current evidence statement.")
    with connection:
        connection.execute(
            """
            UPDATE topic_urgency_assessments
            SET is_current = 0
            WHERE topic_id = ? AND taxonomy_version = ?
              AND period_start = ? AND period_end = ? AND is_current = 1
            """,
            (topic_id, taxonomy_version, period_start, period_end),
        )
        cursor = connection.execute(
            """
            INSERT INTO topic_urgency_assessments (
                topic_id, taxonomy_version, period_start, period_end,
                urgency_score, confidence, rationale, uncertainty, reviewer
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                topic_id,
                taxonomy_version,
                period_start,
                period_end,
                urgency_score,
                confidence,
                rationale.strip(),
                uncertainty.strip(),
                reviewer.strip(),
            ),
        )
        assessment_id = cursor.lastrowid
        connection.executemany(
            """
            INSERT INTO urgency_assessment_evidence (
                assessment_id, evidence_statement_id
            ) VALUES (?, ?)
            """,
            [(assessment_id, statement_id) for statement_id in evidence_statement_ids],
        )
    return assessment_id


def list_urgency_assessments(
    connection: sqlite3.Connection,
    filters: ReportFilters | None = None,
) -> list[tuple[Any, ...]]:
    filters = filters or ReportFilters()
    filters.validate()
    predicates = ["ua.is_current = 1"]
    parameters: list[Any] = []
    if filters.topic:
        predicates.append("ua.topic_id = ?")
        parameters.append(filters.topic)
    if filters.since:
        predicates.append("ua.period_end >= ?")
        parameters.append(filters.since)
    if filters.until:
        predicates.append("ua.period_start <= ?")
        parameters.append(filters.until)
    article_filters = replace(filters, topic=None, since=None, until=None)
    article_where, article_parameters = article_filter_sql(article_filters)
    predicates.append(
        f"""
        EXISTS (
            SELECT 1 FROM urgency_assessment_evidence AS uae
            JOIN evidence_statements AS es ON es.id = uae.evidence_statement_id
            JOIN articles AS a ON a.url = es.article_url
            WHERE uae.assessment_id = ua.id
              AND es.review_status = 'accepted' AND es.is_current = 1
              AND {article_where}
        )
        """
    )
    parameters.extend(article_parameters)
    return connection.execute(
        f"""
        SELECT ua.id, ua.topic_id, tt.category, ua.taxonomy_version,
               ua.period_start, ua.period_end, ua.urgency_score, ua.confidence,
               ua.rationale, ua.uncertainty, ua.reviewer, ua.reviewed_at
        FROM topic_urgency_assessments AS ua
        JOIN taxonomy_topics AS tt
          ON tt.version = ua.taxonomy_version AND tt.topic_id = ua.topic_id
        WHERE {' AND '.join(predicates)}
        ORDER BY ua.period_start, tt.category, ua.id
        """,
        parameters,
    ).fetchall()


def list_urgency_evidence(
    connection: sqlite3.Connection,
    assessment_id: int,
) -> list[tuple[Any, ...]]:
    return connection.execute(
        """
        SELECT es.id, es.statement_text, es.source_locator,
               a.title, a.canonical_url, a.url
        FROM urgency_assessment_evidence AS uae
        JOIN evidence_statements AS es ON es.id = uae.evidence_statement_id
        JOIN articles AS a ON a.url = es.article_url
        WHERE uae.assessment_id = ?
          AND es.review_status = 'accepted' AND es.is_current = 1
        ORDER BY es.id
        """,
        (assessment_id,),
    ).fetchall()
