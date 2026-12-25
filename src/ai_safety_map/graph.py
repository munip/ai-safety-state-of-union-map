from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import date
from typing import Any


def _attributes(value: dict[str, Any]) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def create_graph_snapshot(
    connection: sqlite3.Connection,
    *,
    taxonomy_version: str,
    window_start: str | None = None,
    window_end: str | None = None,
) -> dict[str, Any]:
    for label, value in (("start", window_start), ("end", window_end)):
        if value is not None:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                raise ValueError(f"Graph window {label} must use YYYY-MM-DD.")
            try:
                date.fromisoformat(value)
            except ValueError as error:
                raise ValueError(
                    f"Graph window {label} must use YYYY-MM-DD."
                ) from error
    if window_start and window_end and window_start > window_end:
        raise ValueError("Graph window start must not be after its end.")

    date_filter = ""
    parameters: list[Any] = []
    if window_start:
        date_filter += (
            " AND a.published_at IS NOT NULL "
            "AND substr(a.published_at, 1, 10) >= ?"
        )
        parameters.append(window_start)
    if window_end:
        date_filter += (
            " AND a.published_at IS NOT NULL "
            "AND substr(a.published_at, 1, 10) <= ?"
        )
        parameters.append(window_end)

    nodes: dict[str, tuple[str, str, str]] = {}
    edges: dict[tuple[str, str, str], str] = {}

    def add_node(key: str, node_type: str, label: str, attributes: dict[str, Any]) -> None:
        nodes[key] = (node_type, label, _attributes(attributes))

    def add_edge(
        source: str,
        target: str,
        edge_type: str,
        attributes: dict[str, Any],
    ) -> None:
        edges[(source, target, edge_type)] = _attributes(attributes)

    for topic_id, category, pillar, description, reference_ids_json in connection.execute(
        """
        SELECT topic_id, category, pillar, description, reference_ids_json
        FROM taxonomy_topics
        WHERE version = ? ORDER BY topic_id
        """,
        (taxonomy_version,),
    ):
        add_node(
            f"topic:{topic_id}",
            "topic",
            category,
            {
                "topic_id": topic_id,
                "pillar": pillar,
                "description": description,
                "reference_ids": json.loads(reference_ids_json),
            },
        )

    articles = connection.execute(
        """
        SELECT a.url, a.canonical_url, a.title, a.source_id, a.evidence_stream,
               a.published_at, a.date_quality, a.model_version, a.model_version_source,
               a.content_hash
        FROM articles AS a
        WHERE a.is_current = 1 """ + date_filter + """
        ORDER BY a.url
        """,
        parameters,
    ).fetchall()
    article_urls = {row[0] for row in articles}
    for (
        url, canonical_url, title, source_id, stream, published_at, date_quality,
        model_version, model_version_source, content_hash,
    ) in articles:
        add_node(
            f"article:{url}",
            "article",
            title,
            {
                "url": canonical_url or url,
                "source_id": source_id,
                "stream": stream,
                "published_at": published_at,
                "date_quality": date_quality,
                "model_version": model_version,
                "model_version_source": model_version_source,
                "content_hash": content_hash,
            },
        )

    for row in connection.execute(
        """
        SELECT es.id, es.article_url, es.statement_type, es.statement_text,
               es.source_locator, es.review_status, es.evidence_stream
        FROM evidence_statements AS es
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.is_current = 1 AND a.is_current = 1
          AND es.source_hash = a.content_hash
          AND es.review_status != 'rejected'
        ORDER BY es.id
        """
    ):
        evidence_id, article_url, statement_type, text, locator, status, stream = row
        if article_url not in article_urls:
            continue
        key = f"evidence:{evidence_id}"
        add_node(
            key,
            "evidence",
            text[:180],
            {
                "evidence_id": evidence_id,
                "statement_type": statement_type,
                "source_locator": locator,
                "review_status": status,
                "stream": stream,
            },
        )
        add_edge(
            f"article:{article_url}",
            key,
            "contains_evidence",
            {"review_status": status},
        )

    for article_url, topic_id, category, status in connection.execute(
        """
        SELECT tc.article_url, tc.topic_id, tc.category, tc.review_status
        FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        WHERE tc.is_current = 1 AND a.is_current = 1
          AND tc.review_status != 'rejected'
          AND (tc.review_status = 'candidate' OR tc.reviewed_hash = a.content_hash)
        ORDER BY tc.article_url, tc.topic_id
        """
    ):
        article_key = f"article:{article_url}"
        topic_key = f"topic:{topic_id}"
        if article_key in nodes and topic_key in nodes:
            add_edge(
                article_key,
                topic_key,
                "topic_tag",
                {"category": category, "review_status": status},
            )

    for evidence_id, topics_json, source_hash, evidence_status in connection.execute(
        """
        SELECT pc.evidence_statement_id, pc.topics_json, pc.source_hash,
               es.review_status
        FROM passage_classifications AS pc
        JOIN evidence_statements AS es ON es.id = pc.evidence_statement_id
        JOIN articles AS a ON a.url = es.article_url
        WHERE pc.taxonomy_version = ? AND pc.status = 'classified'
          AND es.is_current = 1 AND a.is_current = 1
          AND es.review_status IN ('candidate', 'accepted')
          AND es.source_hash = a.content_hash AND pc.source_hash = a.content_hash
        ORDER BY pc.id
        """,
        (taxonomy_version,),
    ):
        evidence_key = f"evidence:{evidence_id}"
        if evidence_key not in nodes:
            continue
        for label in json.loads(topics_json):
            topic_key = f"topic:{label['id']}"
            if topic_key in nodes:
                add_edge(
                    evidence_key,
                    topic_key,
                    "provisional_classification",
                    {
                        "reason": label["reason"],
                        "evidence_review_status": evidence_status,
                    },
                )

    for row in connection.execute(
        """
        SELECT o.id, o.evidence_statement_id, o.sub_area_id, o.stream,
               o.challenge_level, o.mean_challenge_level, o.direction,
               o.review_status, o.contested,
               o.needs_audit, o.source_hash, o.article_url
        FROM observations AS o
        JOIN evidence_statements AS es ON es.id = o.evidence_statement_id
        JOIN articles AS a ON a.url = o.article_url
        WHERE es.is_current = 1 AND a.is_current = 1
          AND es.review_status != 'rejected'
          AND o.source_hash = a.content_hash AND es.source_hash = a.content_hash
        ORDER BY o.id
        """
    ):
        (
            observation_id, evidence_id, topic_id, stream, challenge_level,
            mean_challenge_level, direction,
            status, contested, needs_audit, source_hash, article_url,
        ) = row
        if article_url not in article_urls:
            continue
        key = f"observation:{observation_id}"
        display_score = (
            challenge_level
            if status == "audited_corrected" and challenge_level is not None
            else mean_challenge_level
            if mean_challenge_level is not None
            else challenge_level
        )
        score_label = (
            f"Mean CL {display_score}"
            if mean_challenge_level is not None and status != "audited_corrected"
            else f"CL {display_score}"
            if display_score is not None
            else "CL unknown"
        )
        add_node(
            key,
            "observation",
            f"{topic_id}: {score_label}",
            {
                "observation_id": observation_id,
                "topic_id": topic_id,
                "stream": stream,
                "challenge_level": challenge_level,
                "mean_challenge_level": mean_challenge_level,
                "direction": direction,
                "review_status": status,
                "contested": bool(contested),
                "needs_audit": bool(needs_audit),
                "source_hash": source_hash,
            },
        )
        add_edge(key, f"evidence:{evidence_id}", "scores_evidence", {})
        topic_key = f"topic:{topic_id}"
        if topic_key in nodes:
            add_edge(key, topic_key, "scores_topic", {})

    for row in connection.execute(
        """
        SELECT r.id, r.source_statement_id, r.target_statement_id,
               r.relationship_type, r.source_span, r.explanation,
               r.review_status, r.confidence
        FROM evidence_relationships AS r
        JOIN evidence_statements AS s ON s.id = r.source_statement_id
        JOIN evidence_statements AS t ON t.id = r.target_statement_id
        JOIN articles AS sa ON sa.url = s.article_url
        JOIN articles AS ta ON ta.url = t.article_url
        WHERE s.is_current = 1 AND t.is_current = 1
          AND r.review_status != 'rejected'
          AND s.review_status != 'rejected' AND t.review_status != 'rejected'
          AND sa.is_current = 1 AND ta.is_current = 1
          AND s.source_hash = sa.content_hash AND t.source_hash = ta.content_hash
        ORDER BY r.id
        """
    ):
        relation_id, source_id, target_id, relation_type, span, explanation, status, confidence = row
        source_key, target_key = f"evidence:{source_id}", f"evidence:{target_id}"
        if source_key in nodes and target_key in nodes:
            add_edge(
                source_key,
                target_key,
                relation_type,
                {
                    "relationship_id": relation_id,
                    "source_span": span,
                    "explanation": explanation,
                    "review_status": status,
                    "confidence": confidence,
                },
            )

    for row in connection.execute(
        """
        SELECT mr.id, mr.organization, mr.model_name, mr.version_label,
               mr.release_date, mr.source_statement_id
        FROM model_releases AS mr
        JOIN evidence_statements AS es ON es.id = mr.source_statement_id
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.review_status = 'accepted' AND es.is_current = 1
          AND a.is_current = 1 AND es.source_hash = a.content_hash
        ORDER BY mr.id
        """
    ):
        release_id, organization, model_name, version_label, release_date, evidence_id = row
        evidence_key = f"evidence:{evidence_id}"
        if evidence_key not in nodes:
            continue
        key = f"model-release:{release_id}"
        add_node(
            key,
            "model_release",
            f"{organization} {model_name} {version_label}",
            {"release_date": release_date, "organization": organization},
        )
        add_edge(key, evidence_key, "release_evidence", {})

    for row in connection.execute(
        """
        SELECT ml.id, ml.predecessor_release_id, ml.successor_release_id,
               ml.source_statement_id, ml.relation_type, ml.rationale,
               ml.review_status, ml.confidence
        FROM model_lineage AS ml
        JOIN evidence_statements AS es ON es.id = ml.source_statement_id
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.is_current = 1 AND a.is_current = 1
          AND es.review_status = 'accepted' AND ml.review_status != 'rejected'
          AND es.source_hash = a.content_hash
        ORDER BY ml.id
        """
    ):
        (
            lineage_id, predecessor_id, successor_id, evidence_id, relation_type,
            rationale, status, confidence,
        ) = row
        source_key, target_key = f"model-release:{predecessor_id}", f"model-release:{successor_id}"
        if source_key in nodes and target_key in nodes and f"evidence:{evidence_id}" in nodes:
            add_edge(
                source_key,
                target_key,
                relation_type,
                {
                    "lineage_id": lineage_id,
                    "rationale": rationale,
                    "review_status": status,
                    "confidence": confidence,
                },
            )

    for row in connection.execute(
        """
        SELECT rr.id, rr.source_statement_id, rr.target_statement_id,
               rr.shared_topic_id, rr.relationship_type, rr.direction,
               rr.sign, rr.mechanism, rr.source_span, rr.confidence,
               rr.provider_model, rr.returned_model,
               source_article.published_at, target_article.published_at
        FROM relationship_extraction_results AS rr
        JOIN evidence_statements AS source ON source.id = rr.source_statement_id
        JOIN evidence_statements AS target ON target.id = rr.target_statement_id
        JOIN articles AS source_article ON source_article.url = source.article_url
        JOIN articles AS target_article ON target_article.url = target.article_url
        WHERE rr.status = 'provisional' AND rr.taxonomy_version = ?
          AND source.review_status != 'rejected'
          AND target.review_status != 'rejected'
          AND source.is_current = 1 AND target.is_current = 1
          AND source_article.is_current = 1 AND target_article.is_current = 1
          AND source.source_hash = rr.source_hash
          AND target.source_hash = rr.target_hash
          AND source_article.content_hash = rr.source_hash
          AND target_article.content_hash = rr.target_hash
        ORDER BY rr.id
        """,
        (taxonomy_version,),
    ):
        (
            extraction_id, source_id, target_id, topic_id, relation_type,
            direction, sign, mechanism, span, confidence, provider_model,
            returned_model, source_date, target_date,
        ) = row
        source_key, target_key = f"evidence:{source_id}", f"evidence:{target_id}"
        if source_key in nodes and target_key in nodes:
            add_edge(
                source_key,
                target_key,
                f"provisional:{relation_type}",
                {
                    "extraction_id": extraction_id,
                    "topic_id": topic_id,
                    "direction": direction,
                    "sign": sign,
                    "mechanism": mechanism,
                    "source_span": span,
                    "confidence": confidence,
                    "confidence_calibrated": False,
                    "source_published_at": source_date,
                    "target_published_at": target_date,
                    "provider_model": provider_model,
                    "returned_model": returned_model,
                    "review_status": "provisional",
                },
            )

    node_rows = [
        (key, node_type, label, attributes)
        for key, (node_type, label, attributes) in sorted(nodes.items())
    ]
    edge_rows = [
        (source, target, edge_type, attributes)
        for (source, target, edge_type), attributes in sorted(edges.items())
    ]
    projection = json.dumps(
        {"nodes": node_rows, "edges": edge_rows},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    content_hash = hashlib.sha256(projection.encode("utf-8")).hexdigest()

    with connection:
        cursor = connection.execute(
            """
            INSERT INTO graph_snapshots (
                window_start, window_end, taxonomy_version,
                node_count, edge_count, content_hash
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                window_start,
                window_end,
                taxonomy_version,
                len(node_rows),
                len(edge_rows),
                content_hash,
            ),
        )
        snapshot_id = cursor.lastrowid
        connection.executemany(
            """
            INSERT INTO graph_snapshot_nodes (
                snapshot_id, node_key, node_type, label, attributes_json
            ) VALUES (?, ?, ?, ?, ?)
            """,
            [(snapshot_id, *row) for row in node_rows],
        )
        connection.executemany(
            """
            INSERT INTO graph_snapshot_edges (
                snapshot_id, source_key, target_key, edge_type, attributes_json
            ) VALUES (?, ?, ?, ?, ?)
            """,
            [(snapshot_id, *row) for row in edge_rows],
        )
    return {
        "snapshot_id": snapshot_id,
        "taxonomy_version": taxonomy_version,
        "window_start": window_start,
        "window_end": window_end,
        "node_count": len(node_rows),
        "edge_count": len(edge_rows),
        "content_hash": content_hash,
    }


def list_graph_snapshots(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    return [
        {
            "snapshot_id": row[0],
            "created_at": row[1],
            "window_start": row[2],
            "window_end": row[3],
            "taxonomy_version": row[4],
            "node_count": row[5],
            "edge_count": row[6],
            "content_hash": row[7],
        }
        for row in connection.execute(
            """
            SELECT id, created_at, window_start, window_end, taxonomy_version,
                   node_count, edge_count, content_hash
            FROM graph_snapshots ORDER BY id
            """
        )
    ]


def get_graph_snapshot(
    connection: sqlite3.Connection,
    snapshot_id: int,
) -> dict[str, Any]:
    metadata = connection.execute(
        """
        SELECT id, created_at, window_start, window_end, taxonomy_version,
               node_count, edge_count, content_hash
        FROM graph_snapshots WHERE id = ?
        """,
        (snapshot_id,),
    ).fetchone()
    if metadata is None:
        raise ValueError(f"Graph snapshot does not exist: {snapshot_id}")
    return {
        "snapshot_id": metadata[0],
        "created_at": metadata[1],
        "window_start": metadata[2],
        "window_end": metadata[3],
        "taxonomy_version": metadata[4],
        "node_count": metadata[5],
        "edge_count": metadata[6],
        "content_hash": metadata[7],
        "nodes": [
            {
                "key": row[0],
                "type": row[1],
                "label": row[2],
                "attributes": json.loads(row[3]),
            }
            for row in connection.execute(
                """
                SELECT node_key, node_type, label, attributes_json
                FROM graph_snapshot_nodes WHERE snapshot_id = ?
                ORDER BY node_key
                """,
                (snapshot_id,),
            )
        ],
        "edges": [
            {
                "source": row[0],
                "target": row[1],
                "type": row[2],
                "attributes": json.loads(row[3]),
            }
            for row in connection.execute(
                """
                SELECT source_key, target_key, edge_type, attributes_json
                FROM graph_snapshot_edges WHERE snapshot_id = ?
                ORDER BY source_key, target_key, edge_type
                """,
                (snapshot_id,),
            )
        ],
    }
