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
PROGRESS_STATUSES = {
    "emerging",
    "active",
    "mitigation_underway",
    "partially_resolved",
    "resolved",
    "unassessed",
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
    date_expression = f"substr({alias}.published_at, 1, 10)"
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
        SELECT CASE WHEN a.published_at IS NULL THEN 'undated'
                    ELSE substr(a.published_at, 1, 7) END AS month,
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


def temporal_topic_analysis(
    connection: sqlite3.Connection,
    filters: ReportFilters | None = None,
) -> dict[str, Any]:
    """Return annual topic activity and dated topic relationships without treating counts as severity."""
    filters = filters or ReportFilters()
    where, parameters = article_filter_sql(filters)
    topic_rows = connection.execute(
        """
        SELECT tt.topic_id, tt.category, tt.pillar, tt.description
        FROM taxonomy_topics AS tt
        WHERE tt.version = (
            SELECT version FROM taxonomy_versions
            ORDER BY COALESCE(effective_date, '') DESC, created_at DESC
            LIMIT 1
        )
        ORDER BY CASE tt.pillar
                     WHEN 'alignment' THEN 0 WHEN 'both' THEN 1 ELSE 2 END,
                 tt.category, tt.topic_id
        """
    ).fetchall()
    years = sorted(
        {
            row[0]
            for row in connection.execute(
                f"""
                SELECT DISTINCT substr(a.published_at, 1, 4)
                FROM articles AS a
                WHERE a.is_current = 1 AND {where}
                  AND a.published_at IS NOT NULL
                ORDER BY 1
                """,
                parameters,
            ).fetchall()
            if row[0]
        }
    )
    undated = connection.execute(
        f"""
        SELECT 1 FROM articles AS a
        WHERE a.is_current = 1 AND a.published_at IS NULL AND {where}
        LIMIT 1
        """,
        parameters,
    ).fetchone()
    if undated:
        years.append("undated")
    activity = connection.execute(
        f"""
        SELECT CASE WHEN a.published_at IS NULL THEN 'undated'
                    ELSE substr(a.published_at, 1, 4) END AS year,
               tc.topic_id, a.evidence_stream, COUNT(DISTINCT a.url)
        FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        JOIN taxonomy_topics AS tt
          ON tt.topic_id = tc.topic_id
         AND tt.version = (
             SELECT version FROM taxonomy_versions
             ORDER BY COALESCE(effective_date, '') DESC, created_at DESC
             LIMIT 1
         )
        WHERE a.is_current = 1 AND tc.is_current = 1
          AND tc.review_status != 'rejected' AND {where}
        GROUP BY year, tc.topic_id, a.evidence_stream
        ORDER BY year, tc.topic_id, a.evidence_stream
        """,
        parameters,
    ).fetchall()
    co_mentions = connection.execute(
        f"""
        SELECT CASE WHEN a.published_at IS NULL THEN 'undated'
                    ELSE substr(a.published_at, 1, 4) END AS year,
               left_topic.topic_id, right_topic.topic_id,
               COUNT(DISTINCT a.url),
               json_group_array(DISTINCT a.canonical_url)
        FROM topic_candidates AS left_topic
        JOIN topic_candidates AS right_topic
          ON right_topic.article_url = left_topic.article_url
         AND right_topic.topic_id > left_topic.topic_id
         AND right_topic.is_current = 1
         AND right_topic.review_status != 'rejected'
        JOIN articles AS a ON a.url = left_topic.article_url
        JOIN taxonomy_topics AS left_taxonomy
          ON left_taxonomy.topic_id = left_topic.topic_id
         AND left_taxonomy.version = (
             SELECT version FROM taxonomy_versions
             ORDER BY COALESCE(effective_date, '') DESC, created_at DESC
             LIMIT 1
         )
        JOIN taxonomy_topics AS right_taxonomy
          ON right_taxonomy.topic_id = right_topic.topic_id
         AND right_taxonomy.version = left_taxonomy.version
        WHERE a.is_current = 1 AND left_topic.is_current = 1
          AND left_topic.review_status != 'rejected' AND {where}
        GROUP BY year, left_topic.topic_id, right_topic.topic_id
        ORDER BY year, left_topic.topic_id, right_topic.topic_id
        """,
        parameters,
    ).fetchall()
    accepted_links = connection.execute(
        f"""
        SELECT substr(r.created_at, 1, 4) AS year,
               source_topic.topic_id, target_topic.topic_id,
               r.relationship_type, r.source_span, r.explanation,
               r.confidence, r.review_summary, r.reviewer,
               sa.canonical_url, ta.canonical_url
        FROM evidence_relationships AS r
        JOIN evidence_statements AS source_statement
          ON source_statement.id = r.source_statement_id
         AND source_statement.is_current = 1
         AND source_statement.review_status = 'accepted'
        JOIN evidence_statements AS target_statement
          ON target_statement.id = r.target_statement_id
         AND target_statement.is_current = 1
         AND target_statement.review_status = 'accepted'
        JOIN topic_assessments AS source_topic
          ON source_topic.evidence_statement_id = source_statement.id
         AND source_topic.review_status = 'accepted'
        JOIN topic_assessments AS target_topic
          ON target_topic.evidence_statement_id = target_statement.id
         AND target_topic.review_status = 'accepted'
         AND target_topic.topic_id != source_topic.topic_id
        JOIN taxonomy_topics AS source_definition
          ON source_definition.topic_id = source_topic.topic_id
         AND source_definition.version = (
             SELECT version FROM taxonomy_versions
             ORDER BY COALESCE(effective_date, '') DESC, created_at DESC
             LIMIT 1
         )
        JOIN taxonomy_topics AS target_definition
          ON target_definition.topic_id = target_topic.topic_id
         AND target_definition.version = source_definition.version
        JOIN articles AS sa ON sa.url = source_statement.article_url
        JOIN articles AS ta ON ta.url = target_statement.article_url
        WHERE r.review_status = 'accepted'
          AND sa.is_current = 1 AND ta.is_current = 1
          AND {article_filter_sql(filters, 'sa')[0]}
          AND {article_filter_sql(filters, 'ta')[0]}
        ORDER BY year, source_topic.topic_id, target_topic.topic_id
        """,
        article_filter_sql(filters, "sa")[1] + article_filter_sql(filters, "ta")[1],
    ).fetchall()
    for accepted_link in accepted_links:
        link_year = accepted_link[0]
        if link_year and link_year not in years:
            years.append(link_year)
    assessments = list_urgency_assessments(connection, filters)
    for assessment in assessments:
        assessment_year = assessment[5][:4]
        if assessment_year and assessment_year not in years:
            years.append(assessment_year)
    years.sort(key=lambda year: (year == "undated", year))
    return {
        "years": years,
        "topics": topic_rows,
        "activity": activity,
        "co_mentions": co_mentions,
        "accepted_links": accepted_links,
        "assessments": assessments,
    }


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
    progress_status: str = "unassessed",
    assessor_type: str = "human",
    judge_provider: str | None = None,
    judge_model: str | None = None,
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
    if progress_status not in PROGRESS_STATUSES:
        raise ValueError(f"Unknown progress status: {progress_status}")
    if assessor_type not in {"human", "llm"}:
        raise ValueError(f"Unknown assessor type: {assessor_type}")
    if assessor_type == "llm" and not all(
        value and value.strip() for value in (judge_provider, judge_model)
    ):
        raise ValueError("LLM assessments require a provider and model identifier.")
    if assessor_type == "human" and (judge_provider or judge_model):
        raise ValueError("Provider and model identifiers are only valid for LLM assessments.")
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
              AND period_start = ? AND period_end = ?
              AND assessor_type = ?
              AND (
                  assessor_type = 'human'
                  OR (
                      reviewer = ?
                      AND COALESCE(judge_provider, '') = COALESCE(?, '')
                      AND COALESCE(judge_model, '') = COALESCE(?, '')
                  )
              )
              AND is_current = 1
            """,
            (
                topic_id,
                taxonomy_version,
                period_start,
                period_end,
                assessor_type,
                reviewer.strip(),
                judge_provider.strip() if judge_provider else None,
                judge_model.strip() if judge_model else None,
            ),
        )
        cursor = connection.execute(
            """
            INSERT INTO topic_urgency_assessments (
                topic_id, taxonomy_version, period_start, period_end,
                urgency_score, confidence, rationale, uncertainty, reviewer,
                progress_status, assessor_type, judge_provider, judge_model
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                progress_status,
                assessor_type,
                judge_provider.strip() if judge_provider else None,
                judge_model.strip() if judge_model else None,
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
               ua.rationale, ua.uncertainty, ua.reviewer, ua.reviewed_at,
               ua.progress_status, ua.assessor_type, ua.judge_provider, ua.judge_model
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
