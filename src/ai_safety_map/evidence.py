from __future__ import annotations

import json
import re
import sqlite3
from typing import Any

from ai_safety_map.ingest import Article


STATEMENT_TYPES = {
    "publisher_claim",
    "observed_measurement",
    "external_critique",
    "policy_commitment",
}
EXTRACTION_METHOD = "rules-v1"

_CRITIQUE = re.compile(
    r"\b(?:independent replication|independent review|external critique|critique|"
    r"failed to reproduce|did not replicate|contradicts?)\b",
    re.IGNORECASE,
)
_COMMITMENT = re.compile(
    r"\b(?:we will|we plan to|we intend to|we are committed to|we commit to|"
    r"policy requires|we require)\b",
    re.IGNORECASE,
)
_MEASUREMENT = re.compile(
    r"\b(?:evaluation|evaluated|measured|measurement|benchmark|tested|testing|"
    r"experiment|observed)\b",
    re.IGNORECASE,
)
_MEASUREMENT_RESULT = re.compile(
    r"\b(?:found|showed|demonstrated|completed|achieved|scored|reduced|increased|"
    r"results?|percent)\b|%|\b\d+(?:\.\d+)?\b",
    re.IGNORECASE,
)
_PUBLISHER_CLAIM = re.compile(
    r"\b(?:we believe|we assess|we estimate|we conclude|our findings show|"
    r"we report|we think|we expect|we assert)\b",
    re.IGNORECASE,
)
_PAGE_MARKER = re.compile(r"\[Page (\d+)\]\s*")
_SENTENCE_END = re.compile(r"[.!?](?=[\"')\]]*(?:\s|$))")
_CLOSING_QUOTES = "\"')]} "


def classify_statement(text: str) -> str | None:
    if _CRITIQUE.search(text):
        return "external_critique"
    if _COMMITMENT.search(text):
        return "policy_commitment"
    if _MEASUREMENT.search(text) and _MEASUREMENT_RESULT.search(text):
        return "observed_measurement"
    if _PUBLISHER_CLAIM.search(text):
        return "publisher_claim"
    return None


def _sentence_ranges(text: str, offset: int) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    start = 0
    for boundary in _SENTENCE_END.finditer(text):
        end = boundary.end()
        while end < len(text) and text[end] in _CLOSING_QUOTES:
            end += 1
        left = start
        right = end
        while left < right and text[left].isspace():
            left += 1
        while right > left and text[right - 1].isspace():
            right -= 1
        if left < right:
            ranges.append((offset + left, offset + right))
        start = end
    left = start
    right = len(text)
    while left < right and text[left].isspace():
        left += 1
    while right > left and text[right - 1].isspace():
        right -= 1
    if left < right:
        ranges.append((offset + left, offset + right))
    return ranges


def _source_segments(text: str) -> list[tuple[int, int, int | None]]:
    markers = list(_PAGE_MARKER.finditer(text))
    if not markers:
        return [(0, len(text), None)]
    return [
        (
            marker.end(),
            markers[index + 1].start() if index + 1 < len(markers) else len(text),
            int(marker.group(1)),
        )
        for index, marker in enumerate(markers)
    ]


def extract_statements(
    article: Article,
    taxonomy_version: str,
) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for segment_start, segment_end, page_number in _source_segments(article.text):
        segment = article.text[segment_start:segment_end]
        for start, end in _sentence_ranges(segment, segment_start):
            statement_text = article.text[start:end]
            if len(statement_text) < 30 or len(statement_text) > 2000:
                continue
            statement_type = classify_statement(statement_text)
            if statement_type is None:
                continue
            candidates.append(
                {
                    "statement_type": statement_type,
                    "statement_text": statement_text,
                    "char_start": start,
                    "char_end": end,
                    "source_locator": f"page:{page_number}" if page_number else None,
                    "subject": None,
                    "model_version": article.model_version,
                    "statement_date": article.published_at,
                    "method": None,
                    "result": None,
                    "limitations": None,
                    "evidence_stream": article.evidence_stream,
                    "taxonomy_version": taxonomy_version,
                    "extraction_method": EXTRACTION_METHOD,
                    "confidence": None,
                }
            )
    return candidates


def save_statement_candidates(
    connection: sqlite3.Connection,
    article: Article,
    candidates: list[dict[str, Any]],
) -> None:
    with connection:
        connection.execute(
            "UPDATE evidence_statements SET is_current = 0 WHERE article_url = ?",
            (article.url,),
        )
        for candidate in candidates:
            connection.execute(
                """
                INSERT INTO evidence_statements (
                    article_url, source_hash, statement_type, statement_text,
                    char_start, char_end, source_locator, subject, model_version,
                    statement_date, method, result, limitations, evidence_stream,
                    taxonomy_version, extraction_method, confidence, is_current
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                ON CONFLICT(article_url, source_hash, char_start, char_end, statement_type)
                DO UPDATE SET
                    taxonomy_version = excluded.taxonomy_version,
                    extraction_method = excluded.extraction_method,
                    is_current = 1
                """,
                (
                    article.url,
                    article.content_hash,
                    candidate["statement_type"],
                    candidate["statement_text"],
                    candidate["char_start"],
                    candidate["char_end"],
                    candidate["source_locator"],
                    candidate["subject"],
                    candidate["model_version"],
                    candidate["statement_date"],
                    candidate["method"],
                    candidate["result"],
                    candidate["limitations"],
                    candidate["evidence_stream"],
                    candidate["taxonomy_version"],
                    candidate["extraction_method"],
                    candidate["confidence"],
                ),
            )


def list_evidence(
    connection: sqlite3.Connection,
    status: str = "candidate",
    limit: int = 50,
    include_stale: bool = False,
) -> list[tuple[Any, ...]]:
    if status not in {"candidate", "accepted", "rejected"}:
        raise ValueError(f"Unknown evidence review status: {status}")
    if not 1 <= limit <= 500:
        raise ValueError("Evidence queue limit must be between 1 and 500.")
    stale_filter = "" if include_stale else "AND es.is_current = 1"
    return connection.execute(
        f"""
        SELECT es.id, es.statement_type, es.statement_text, es.source_locator,
               es.review_status, es.review_summary, es.reviewer, es.reviewed_at,
               es.is_current, a.title, a.canonical_url, a.url, es.evidence_stream,
               es.model_version, es.method, es.result, es.limitations
        FROM evidence_statements AS es
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.review_status = ? {stale_filter}
        ORDER BY COALESCE(a.published_at, a.retrieved_at) DESC, es.id
        LIMIT ?
        """,
        (status, limit),
    ).fetchall()


def apply_evidence_review(
    connection: sqlite3.Connection,
    *,
    statement_id: int,
    decision: str,
    reviewer: str,
    summary: str,
    statement_type: str | None = None,
    subject: str | None = None,
    method: str | None = None,
    result: str | None = None,
    limitations: str | None = None,
) -> None:
    if decision not in {"accept", "reject"}:
        raise ValueError(f"Unknown evidence review decision: {decision}")
    if not reviewer.strip():
        raise ValueError("Reviewer name is required.")
    if not summary.strip():
        raise ValueError("A concise review summary or rejection rationale is required.")
    if statement_type is not None and statement_type not in STATEMENT_TYPES:
        raise ValueError(f"Unknown evidence statement type: {statement_type}")
    existing = connection.execute(
        """
        SELECT review_status, is_current, statement_type
        FROM evidence_statements WHERE id = ?
        """,
        (statement_id,),
    ).fetchone()
    if existing is None:
        raise ValueError(f"Evidence statement does not exist: {statement_id}")
    if existing[0] != "candidate":
        raise ValueError(f"Evidence statement already has a {existing[0]} decision.")
    if decision == "accept" and not existing[1]:
        raise ValueError("Stale evidence candidates cannot be accepted.")
    reviewed_type = statement_type or existing[2]
    with connection:
        connection.execute(
            """
            UPDATE evidence_statements
            SET statement_type = ?, subject = COALESCE(?, subject),
                method = COALESCE(?, method), result = COALESCE(?, result),
                limitations = COALESCE(?, limitations), review_status = ?,
                review_summary = ?, reviewer = ?, reviewed_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                reviewed_type,
                subject,
                method,
                result,
                limitations,
                "accepted" if decision == "accept" else "rejected",
                summary.strip(),
                reviewer.strip(),
                statement_id,
            ),
        )
        connection.execute(
            """
            INSERT INTO review_events (
                subject_type, subject_key, action, reviewer, rationale, details_json
            ) VALUES ('evidence', ?, ?, ?, ?, ?)
            """,
            (
                str(statement_id),
                decision,
                reviewer.strip(),
                summary.strip(),
                json.dumps(
                    {
                        "statement_type": reviewed_type,
                        "subject": subject,
                        "method": method,
                        "result": result,
                        "limitations": limitations,
                    },
                    sort_keys=True,
                ),
            ),
        )


def evaluate_dataset(dataset: list[dict[str, Any]]) -> dict[str, float]:
    correct = 0
    predicted_count = 0
    expected_count = 0
    for index, example in enumerate(dataset):
        text = example.get("text")
        expected = example.get("expected_type")
        if not isinstance(text, str) or (
            expected is not None
            and (not isinstance(expected, str) or expected not in STATEMENT_TYPES)
        ):
            raise ValueError(f"Invalid evidence evaluation example at index {index}.")
        predicted = classify_statement(text)
        if predicted is not None:
            predicted_count += 1
        if expected is not None:
            expected_count += 1
            if predicted == expected:
                correct += 1
    precision = correct / predicted_count if predicted_count else 0.0
    recall = correct / expected_count if expected_count else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )
    return {"precision": precision, "recall": recall, "f1": f1}
