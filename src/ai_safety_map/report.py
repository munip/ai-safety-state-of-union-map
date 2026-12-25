from __future__ import annotations

from datetime import date
from html import escape
import json
import sqlite3
from pathlib import Path
from typing import Callable

from ai_safety_map.analysis import (
    ReportFilters,
    URGENCY_RUBRIC,
    article_filter_sql,
    list_urgency_assessments,
    list_urgency_evidence,
    publication_analysis,
    temporal_topic_analysis,
)
from ai_safety_map.storage import list_source_health
from ai_safety_map.coverage import CoverageManifest, calculate_coverage


def render_report(
    connection: sqlite3.Connection,
    filters: ReportFilters | None = None,
    chart_name: str | None = None,
    timeline_name: str | None = None,
    map_names: dict[str, str] | None = None,
    temporal_analysis: dict[str, object] | None = None,
    coverage_manifest: CoverageManifest | None = None,
    provisional_baseline: bool = False,
) -> str:
    filters = filters or ReportFilters()
    article_where, article_parameters = article_filter_sql(filters)
    articles = connection.execute(
        """
        SELECT url, canonical_url, publisher, document_type, evidence_stream, title,
               model_version, model_version_source, published_at, date_source, date_quality,
               updated_at, is_current, last_change, listing_text,
               listing_date_text
        FROM articles AS a
        WHERE """ + article_where + """
        ORDER BY published_at DESC, title
        """,
        article_parameters,
    ).fetchall()
    checkpoints = connection.execute(
        """
        SELECT source_id, completed_at, article_count, last_seen_url
        FROM source_checkpoints ORDER BY source_id
        """
    ).fetchall()
    recent_changes = connection.execute(
        """
        SELECT source_id, completed_at, new_count, changed_count, removed_count,
               status, error
        FROM scan_runs ORDER BY id DESC LIMIT 20
        """
    ).fetchall()
    totals = connection.execute(
        f"""
        SELECT a.evidence_stream, COUNT(*) FROM articles AS a
        WHERE is_current = 1 AND {article_where} GROUP BY evidence_stream
        """,
        article_parameters,
    ).fetchall()
    removed_total = connection.execute(
        f"SELECT COUNT(*) FROM articles AS a WHERE a.is_current = 0 AND {article_where}",
        article_parameters,
    ).fetchone()[0]
    candidate_topics = connection.execute(
        f"""
        SELECT tc.category, COUNT(DISTINCT tc.article_url)
        FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        WHERE tc.review_status = 'candidate' AND tc.is_current = 1
          AND {article_where}
        GROUP BY tc.category
        ORDER BY COUNT(DISTINCT tc.article_url) DESC, tc.category
        """,
        article_parameters,
    ).fetchall()
    accepted = connection.execute(
        f"""
        SELECT tc.article_url, a.canonical_url, a.title, tc.topic_id, tc.category,
               tc.pillar, tc.review_summary, tc.excerpt, tc.reviewed_by, tc.reviewed_at
        FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        WHERE tc.review_status = 'accepted' AND tc.is_current = 1
          AND {article_where}
        ORDER BY a.published_at DESC, a.title, tc.topic_id
        """,
        article_parameters,
    ).fetchall()
    accepted_statements = connection.execute(
        f"""
        SELECT es.id, es.statement_type, es.statement_text, es.source_locator,
               es.review_summary, es.reviewer, es.reviewed_at, a.canonical_url, a.url,
               a.title, es.model_version, es.method, es.result, es.limitations
        FROM evidence_statements AS es
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.review_status = 'accepted' AND es.is_current = 1
          AND {article_where}
        ORDER BY a.published_at DESC, es.id
        """,
        article_parameters,
    ).fetchall()
    source_where, source_parameters = article_filter_sql(filters, "sa")
    target_where, target_parameters = article_filter_sql(filters, "ta")
    accepted_relationships = connection.execute(
        f"""
        SELECT r.relationship_type, r.source_span, r.explanation, r.confidence,
               r.review_summary,
               ss.statement_text, sa.canonical_url, sa.url,
               ts.statement_text, ta.canonical_url, ta.url, r.reviewer
        FROM evidence_relationships AS r
        JOIN evidence_statements AS ss ON ss.id = r.source_statement_id
        JOIN evidence_statements AS ts ON ts.id = r.target_statement_id
        JOIN articles AS sa ON sa.url = ss.article_url
        JOIN articles AS ta ON ta.url = ts.article_url
        WHERE r.review_status = 'accepted'
          AND ss.is_current = 1 AND ts.is_current = 1
          AND {source_where} AND {target_where}
        ORDER BY r.created_at, r.id
        """,
        source_parameters + target_parameters,
    ).fetchall()
    accepted_lineage = connection.execute(
        f"""
        SELECT ml.relation_type, ml.rationale, ml.confidence, ml.review_summary,
               p.organization, p.model_name, p.version_label, p.release_date,
               s.organization, s.model_name, s.version_label, s.release_date,
               es.statement_text, a.canonical_url, a.url, ml.reviewer
        FROM model_lineage AS ml
        JOIN model_releases AS p ON p.id = ml.predecessor_release_id
        JOIN model_releases AS s ON s.id = ml.successor_release_id
        JOIN evidence_statements AS es ON es.id = ml.source_statement_id
        JOIN articles AS a ON a.url = es.article_url
        WHERE ml.review_status = 'accepted' AND es.is_current = 1
          AND {article_where}
        ORDER BY p.release_date, s.release_date
        """,
        article_parameters,
    ).fetchall()
    rejected_count = connection.execute(
        f"""
        SELECT COUNT(*) FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        WHERE tc.review_status = 'rejected' AND {article_where}
        """,
        article_parameters,
    ).fetchone()[0]
    unresolved_evidence_count = connection.execute(
        f"""
        SELECT COUNT(*) FROM evidence_statements AS es
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.review_status = 'candidate' AND es.is_current = 1
          AND {article_where}
        """,
        article_parameters,
    ).fetchone()[0]
    analysis = publication_analysis(connection, filters)
    temporal_analysis = temporal_analysis or temporal_topic_analysis(connection, filters)
    urgency_assessments = list_urgency_assessments(connection, filters)
    source_health = list_source_health(connection)
    last_run = connection.execute(
        """
        SELECT completed_at, article_count FROM scan_runs
        WHERE status = 'success' ORDER BY id DESC LIMIT 1
        """
    ).fetchone()

    latest_taxonomy = connection.execute(
        "SELECT version FROM taxonomy_versions ORDER BY created_at DESC, version DESC LIMIT 1"
    ).fetchone()
    score_where, score_parameters = article_filter_sql(filters, "a")
    taxonomy_score_filter = " AND o.taxonomy_version = ?" if latest_taxonomy else ""
    scoped_score_parameters = (
        (*score_parameters, latest_taxonomy[0])
        if latest_taxonomy
        else score_parameters
    )
    score_rows = connection.execute(
        f"""
        SELECT o.sub_area_id, o.stream, o.published_at, o.challenge_level,
               o.mean_challenge_level, o.review_status, o.needs_audit,
               es.review_status, a.title,
               a.canonical_url, a.url, o.summary
        FROM observations AS o
        JOIN evidence_statements AS es ON es.id = o.evidence_statement_id
        JOIN articles AS a ON a.url = o.article_url
        WHERE es.is_current = 1 AND a.is_current = 1
          AND es.source_hash = a.content_hash
          AND o.source_hash = a.content_hash
          AND o.review_status != 'rejected' AND es.review_status != 'rejected'
          AND {score_where}{taxonomy_score_filter}
        ORDER BY o.sub_area_id, o.stream, o.published_at, o.id
        """,
        scoped_score_parameters,
    ).fetchall()
    historical_observation_count = 0
    if latest_taxonomy:
        historical_observation_count = connection.execute(
            f"""
            SELECT COUNT(*)
            FROM observations AS o
            JOIN evidence_statements AS es ON es.id = o.evidence_statement_id
            JOIN articles AS a ON a.url = o.article_url
            WHERE es.is_current = 1 AND a.is_current = 1
              AND es.source_hash = a.content_hash
              AND o.source_hash = a.content_hash
              AND o.review_status != 'rejected' AND es.review_status != 'rejected'
              AND {score_where} AND o.taxonomy_version != ?
            """,
            (*score_parameters, latest_taxonomy[0]),
        ).fetchone()[0]
    provisional_scores = sum(1 for row in score_rows if row[7] == "candidate")
    needs_audit_count = sum(1 for row in score_rows if row[6])
    mean_score_count = sum(
        1
        for row in score_rows
        if row[4] is not None and row[5] != "audited_corrected"
    )
    topic_stream_counts: set[tuple[str, str]] = set()
    movement_rows: dict[tuple[str, str], list[tuple[str, float]]] = {}
    for row in score_rows:
        topic_id, stream, published_at, challenge_level, mean_score, review_status = row[:6]
        display_score = (
            challenge_level
            if review_status == "audited_corrected" and challenge_level is not None
            else mean_score
            if mean_score is not None
            else challenge_level
        )
        if display_score is not None:
            topic_stream_counts.add((topic_id, stream))
        if published_at and display_score is not None:
            movement_rows.setdefault((topic_id, stream), []).append(
                (published_at, float(display_score))
            )
    movers: list[tuple[float, str, str, str, str]] = []
    for (topic_id, stream), dated_scores in movement_rows.items():
        dated_scores.sort()
        if len(dated_scores) >= 2:
            previous, latest = dated_scores[-2], dated_scores[-1]
            movers.append(
                (
                    latest[1] - previous[1],
                    topic_id,
                    stream,
                    previous[0][:10],
                    latest[0][:10],
                )
            )
    increases = sorted((row for row in movers if row[0] > 0), reverse=True)[:5]
    decreases = sorted((row for row in movers if row[0] < 0))[:5]

    classification_counts: list[tuple[str, int]] = []
    novel_suggestions: dict[str, tuple[str, str]] = {}
    if latest_taxonomy:
        classification_counts = connection.execute(
            """
            SELECT pc.status, COUNT(*)
            FROM passage_classifications AS pc
            JOIN evidence_statements AS es ON es.id = pc.evidence_statement_id
            JOIN articles AS a ON a.url = es.article_url
            WHERE pc.taxonomy_version = ? AND es.is_current = 1 AND a.is_current = 1
              AND es.source_hash = a.content_hash AND a.content_hash = pc.source_hash
            GROUP BY pc.status ORDER BY pc.status
            """,
            (latest_taxonomy[0],),
        ).fetchall()
        for title, canonical, url, suggestions in connection.execute(
            """
            SELECT a.title, a.canonical_url, a.url, pc.novel_topics_json
            FROM passage_classifications AS pc
            JOIN evidence_statements AS es ON es.id = pc.evidence_statement_id
            JOIN articles AS a ON a.url = es.article_url
            WHERE pc.taxonomy_version = ? AND pc.status = 'classified'
              AND es.is_current = 1 AND a.is_current = 1
              AND es.source_hash = a.content_hash AND a.content_hash = pc.source_hash
            ORDER BY pc.id
            """,
            (latest_taxonomy[0],),
        ):
            for suggestion in json.loads(suggestions):
                name = str(suggestion["name"]).strip()
                if name and name.casefold() not in novel_suggestions:
                    novel_suggestions[name.casefold()] = (
                        name,
                        f"[{title}]({canonical or url})",
                    )

    evidence_quality = connection.execute(
        """
        SELECT es.review_status, COUNT(*)
        FROM evidence_statements AS es
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.is_current = 1 AND a.is_current = 1
          AND es.source_hash = a.content_hash
        GROUP BY es.review_status ORDER BY es.review_status
        """
    ).fetchall()
    date_quality_counts = connection.execute(
        """
        SELECT date_quality, COUNT(*) FROM articles
        WHERE is_current = 1 GROUP BY date_quality ORDER BY date_quality
        """
    ).fetchall()
    score_queue_counts = connection.execute(
        """
        SELECT status, COUNT(*) FROM observation_score_queue
        WHERE taxonomy_version = ? GROUP BY status ORDER BY status
        """,
        (latest_taxonomy[0],) if latest_taxonomy else ("",),
    ).fetchall()
    historical_score_queue_counts = connection.execute(
        """
        SELECT taxonomy_version, status, COUNT(*)
        FROM observation_score_queue
        WHERE taxonomy_version != ?
        GROUP BY taxonomy_version, status ORDER BY taxonomy_version, status
        """,
        (latest_taxonomy[0],) if latest_taxonomy else ("",),
    ).fetchall()
    relationship_queue_counts = connection.execute(
        """
        SELECT status, COUNT(*) FROM relationship_extraction_results
        WHERE taxonomy_version = ? GROUP BY status ORDER BY status
        """,
        (latest_taxonomy[0],) if latest_taxonomy else ("",),
    ).fetchall()
    coverage_results = (
        calculate_coverage(connection, coverage_manifest)
        if coverage_manifest is not None
        else []
    )

    new_documents: list[tuple[str, str, str, str, str]] = []
    new_document_filter, new_document_filter_parameters = article_filter_sql(
        filters,
        "a",
    )
    for source_id, latest_at, previous_at, new_count, changed_count, status in connection.execute(
        """
        SELECT current.source_id, current.completed_at, previous.completed_at,
               current.new_count, current.changed_count, current.status
        FROM scan_runs AS current
        JOIN (
            SELECT source_id, MAX(id) AS latest_id
            FROM scan_runs WHERE source_id IS NOT NULL
            GROUP BY source_id
        ) AS latest ON latest.latest_id = current.id
        LEFT JOIN scan_runs AS previous
          ON previous.id = (
              SELECT MAX(prior.id) FROM scan_runs AS prior
              WHERE prior.source_id = current.source_id
                AND prior.status = 'success' AND prior.id < current.id
          )
        ORDER BY current.source_id
        """
    ):
        if status != "success" or not (new_count or changed_count):
            continue
        interval = "observed_at <= ?"
        parameters: tuple[object, ...] = (latest_at,)
        if previous_at:
            interval = "observed_at > ? AND observed_at <= ?"
            parameters = (previous_at, latest_at)
        rows = connection.execute(
            f"""
            SELECT dv.change_type, dv.title, dv.article_url, a.canonical_url,
                   a.summary
            FROM document_versions AS dv
            JOIN articles AS a ON a.url = dv.article_url
            WHERE a.source_id = ? AND {interval} AND {new_document_filter}
            ORDER BY dv.observed_at, dv.article_url
            """,
            (source_id, *parameters, *new_document_filter_parameters),
        ).fetchall()
        new_documents.extend(
            (
                source_id,
                change_type,
                title,
                canonical or url,
                summary,
            )
            for change_type, title, url, canonical, summary in rows
        )

    lines = [
        "# AI Safety State-of-the-Union Map",
        "",
        f"Generated: {date.today().isoformat()}",
        "",
        "> Topic matches below are automated candidates, not verified claims. Counts measure indexed articles, not challenge severity.",
        "> Publication attention is shown separately from reviewer-assessed urgency; neither is inferred from article counts.",
        "",
    ]
    if provisional_baseline:
        lines.extend(
            [
                "> **Provisional machine baseline:** machine-generated classifications and scores are included for analysis, not as accepted evidence. Human evidence review and score review remain separate gates.",
                "",
            ]
        )
    lines.extend(["## Key findings, movers, and gaps", ""])
    if score_rows:
        lines.append(
            f"- {len(score_rows)} current-taxonomy, non-rejected observations have judge records; "
            f"{mean_score_count} have a two-judge mean CL, "
            f"{provisional_scores} are linked to candidate evidence, and "
            f"{needs_audit_count} need audit."
        )
    else:
        lines.append("- No current-taxonomy, non-rejected machine observations are available in this report scope.")
    if historical_observation_count:
        lines.append(
            f"- {historical_observation_count} current-source observations use older taxonomy versions; "
            "they are excluded from current score coverage and the current-version explorer."
        )
    total_cells = connection.execute(
        """
        SELECT COUNT(*) * 2 FROM taxonomy_topics
        WHERE version = (SELECT version FROM taxonomy_versions
                         ORDER BY created_at DESC, version DESC LIMIT 1)
        """
    ).fetchone()[0]
    populated_cells = len(topic_stream_counts)
    if total_cells:
        lines.append(
            f"- Topic/stream score coverage: {populated_cells}/{total_cells} cells have observations; "
            "missing cells mean no scored observation is available, not that the challenge is absent."
        )
    if increases:
        for delta, topic_id, stream, previous_at, latest_at in increases:
            lines.append(
                f"- Recent increase: `{topic_id}` / {stream.replace('_', ' ')} "
                f"+{delta:g} CL ({previous_at} to {latest_at}); based on the two latest dated observations."
            )
    if decreases:
        for delta, topic_id, stream, previous_at, latest_at in decreases:
            lines.append(
                f"- Recent decrease: `{topic_id}` / {stream.replace('_', ' ')} "
                f"{delta:g} CL ({previous_at} to {latest_at}); based on the two latest dated observations."
            )
    if not movers:
        lines.append("- No topic/stream has two dated scores yet, so score movers are not inferred.")
    contradictions = connection.execute(
        """
        SELECT COUNT(*) FROM evidence_relationships AS r
        JOIN evidence_statements AS s ON s.id = r.source_statement_id
        JOIN evidence_statements AS t ON t.id = r.target_statement_id
        JOIN articles AS sa ON sa.url = s.article_url
        JOIN articles AS ta ON ta.url = t.article_url
        WHERE r.relationship_type = 'contradicts'
          AND r.review_status != 'rejected'
          AND s.is_current = 1 AND t.is_current = 1
          AND sa.is_current = 1 AND ta.is_current = 1
          AND s.source_hash = sa.content_hash AND t.source_hash = ta.content_hash
        """
    ).fetchone()[0]
    provisional_contradictions = connection.execute(
        """
        SELECT COUNT(*) FROM relationship_extraction_results AS rr
        JOIN evidence_statements AS s ON s.id = rr.source_statement_id
        JOIN evidence_statements AS t ON t.id = rr.target_statement_id
        WHERE rr.relationship_type = 'contradicts' AND rr.status = 'provisional'
          AND s.is_current = 1 AND t.is_current = 1
          AND s.source_hash = rr.source_hash AND t.source_hash = rr.target_hash
        """
    ).fetchone()[0]
    lines.append(
        f"- {contradictions} sourced contradiction candidates/links are recorded; "
        f"{provisional_contradictions} are provisional machine extractions; "
        "no recorded contradiction is not evidence of agreement."
    )
    lines.extend(["", "## New documents and takeaways", ""])
    if new_documents:
        for source_id, change_type, title, citation, summary in new_documents[:20]:
            takeaway = " ".join(summary.split())[:260]
            lines.append(
                f"- **{change_type.title()} — [{title}]({citation})** (`{source_id}`): "
                f"{takeaway or 'No short summary was stored.'}"
            )
        if len(new_documents) > 20:
            lines.append(f"- {len(new_documents) - 20} additional changed documents omitted.")
    else:
        latest_success = connection.execute(
            "SELECT MAX(id) FROM scan_runs WHERE status = 'success'"
        ).fetchone()[0]
        if latest_success:
            lines.append("- No new or changed documents in the latest successful source scans.")
        else:
            lines.append("- No successful source scan has completed.")
    lines.extend(["", "## Coverage, extraction, and audit quality", ""])
    if coverage_results:
        for result in coverage_results:
            lines.append(
                f"- `{result.source_id}` expected-document baseline: "
                f"{result.found}/{result.expected} ({result.coverage:.1%}; "
                f"{'PASS' if result.passed else 'FAIL'}; "
                f"minimum {coverage_manifest.minimum_coverage:.0%})."
            )
    else:
        lines.append("- No expected-document coverage manifest was supplied to report generation.")
    if evidence_quality:
        lines.append(
            "- Current evidence statement review states: "
            + ", ".join(f"{status} {count}" for status, count in evidence_quality)
            + "."
        )
    if date_quality_counts:
        lines.append(
            "- Current publication-date quality: "
            + ", ".join(f"{quality} {count}" for quality, count in date_quality_counts)
            + "; retrieval dates are not used as publication dates."
        )
    if score_queue_counts:
        lines.append(
            f"- Score queue states for taxonomy `{latest_taxonomy[0] if latest_taxonomy else 'unknown'}`: "
            + ", ".join(f"{status} {count}" for status, count in score_queue_counts)
            + "."
        )
    if historical_score_queue_counts:
        historical_states = ", ".join(
            f"{version} {status} {count}"
            for version, status, count in historical_score_queue_counts
        )
        lines.append(f"- Historical score queues by taxonomy/status: {historical_states}.")
    if classification_counts:
        lines.append(
            f"- Passage classification (`{latest_taxonomy[0]}`): "
            + ", ".join(f"{status} {count}" for status, count in classification_counts)
            + "."
        )
    if relationship_queue_counts:
        lines.append(
            "- Provisional relationship extraction states: "
            + ", ".join(
                f"{status} {count}" for status, count in relationship_queue_counts
            )
            + "."
        )
    if novel_suggestions:
        lines.append(
            "- Novel-topic suggestions are provisional and require taxonomy review: "
            + "; ".join(
                f"`{name}` in {citation}"
                for name, citation in list(novel_suggestions.values())[:10]
            )
            + "."
        )
    lines.append(
        "- Machine scores and passage labels do not change the evidence acceptance or observation audit status."
    )
    lines.extend(["", "## Source health", ""])
    if source_health:
        lines.extend(
            f"- {name} (`{source_id}`): {status or 'not scanned'}"
            for source_id, name, status, attempted, succeeded, failures, error in source_health
        )
    else:
        lines.append("- No source health records are available.")
    lines.append("")
    active_filters = [
        ("topic", filters.topic),
        ("evidence stream", filters.evidence_stream),
        ("source", filters.source),
        ("model/version", filters.model),
        ("since", filters.since),
        ("until", filters.until),
    ]
    selected_filters = [f"- {label}: `{value}`" for label, value in active_filters if value]
    lines.extend(["## Report scope", ""])
    lines.extend(selected_filters or ["- All indexed sources and topics"])
    lines.extend(["", "## Safety-topic map over time", ""])
    lines.append(
        "The heatmap includes every topic in the current taxonomy and separates frontier-lab claims from independent observations. Cell values count publications tagged for a topic; they show research attention, not challenge severity or whether a problem is solved."
    )
    if timeline_name:
        lines.extend(
            [
                "",
                f"![Annual topic attention by evidence stream]({timeline_name})",
                "",
            ]
        )
    map_names = map_names or {}
    years = temporal_analysis["years"]
    latest_year = years[-1] if years else None
    if latest_year and latest_year in map_names:
        lines.extend(
            [
                "Each yearly network places all taxonomy topics in alignment, cross-cutting, and control lanes. Dashed edges are same-publication topic co-mentions (association candidates only); solid arrows require an accepted, source-linked evidence relationship. Node size reflects an explicit urgency assessment only; unassessed topics use the same small baseline node.",
                "",
                f"![Safety topic relationships in {latest_year}]({map_names[latest_year]})",
                "",
            ]
        )
    if map_names:
        lines.append("Year-by-year topic networks:")
        lines.extend(
            f"- [{year}]({filename})"
            for year, filename in sorted(map_names.items())
        )
        lines.append("")
    topic_by_id = {str(row[0]): row for row in temporal_analysis["topics"]}
    cross_pillar_edges = [
        (year, source, target, count, source_urls)
        for year, source, target, count, source_urls in temporal_analysis["co_mentions"]
        if source in topic_by_id
        and target in topic_by_id
        and topic_by_id[source][2] != topic_by_id[target][2]
    ]
    lines.extend(
        [
            "### Alignment/control cross-pillar candidate links",
            "",
            "These are topic tags found in the same publication, not claims that one problem causes the other. Source links are provided for review.",
            "",
        ]
    )
    if cross_pillar_edges:
        lines.extend(
            [
                "| Year | Candidate link | Publications | Sources |",
                "|---:|---|---:|---|",
            ]
        )
        for year, source, target, count, source_urls in cross_pillar_edges:
            sources = ", ".join(
                f"[{index + 1}](<{url}>)"
                for index, url in enumerate(json.loads(source_urls))
            )
            lines.append(
                f"| {year} | `{source}` — `{target}` | {count} | {sources} |"
            )
    else:
        lines.append("- No cross-pillar candidate links in this report scope.")
    lines.append("")
    candidate_edge_count = len(temporal_analysis["co_mentions"])
    accepted_edge_count = len(temporal_analysis["accepted_links"])
    lines.append(
        f"- Relationship coverage in this map: {candidate_edge_count} year-specific co-mention edges and {accepted_edge_count} accepted, reviewed topic links."
    )
    if not temporal_analysis["assessments"]:
        lines.append(
            "- No urgency or progress assessments have been recorded yet. Topic-size changes and solved/partially-resolved states therefore remain unassessed; article volume is not substituted for them."
        )
    lines.extend(
        [
            "- Urgency assessments retain their assessor identity. Human scores and separately attributed LLM judge scores are not silently combined; this report does not call external LLM providers.",
            "- Accepted relationship edges are dated by their review record. Candidate co-mentions are dated by the cited publication year and never imply causation.",
            "",
        ]
    )
    lines.extend(["", "## Publication attention", ""])
    lines.append(
        "Current indexed publication counts describe source activity only; they are not a measure of risk, severity, or urgency."
    )
    if chart_name:
        lines.extend(["", f"![Publication attention by month, topic, source, and model/version]({chart_name})", ""])
    lines.extend(["| Group | Publications |", "|---|---:|"])
    for topic_id, category, count in analysis["topics"]:
        lines.append(f"| Topic: {category} (`{topic_id}`) | {count} |")
    for source_id, source_name, count in analysis["sources"]:
        lines.append(f"| Source: {source_name} (`{source_id}`) | {count} |")
    for model, count in analysis["models"]:
        lines.append(f"| Model/version: {model} | {count} |")
    if not analysis["sources"]:
        lines.append("| No matching current publications | 0 |")
    lines.extend(["", "### Trend caveats", ""])
    lines.append(
        "- Source coverage, publication cadence, and document types differ; observed counts are not normalized across sources and do not establish risk trends."
    )
    lines.append(
        "- Topic attention counts current candidate and accepted tags; rejected tags are excluded, and these counts are not a measure of challenge severity."
    )
    if last_run:
        lines.extend(
            [
                f"Last successful source scan: {last_run[0]} "
                f"({last_run[1]} article records processed)",
                "",
            ]
        )
    lines.extend(["## Evidence streams", ""])
    if totals:
        lines.extend(f"- {stream.replace('_', ' ').title()}: {count} articles" for stream, count in totals)
    else:
        lines.append("- No articles stored yet.")
    lines.extend(["", "## Source checkpoints (collection-wide)", ""])
    lines.append("These crawl checkpoints are global and are not restricted by report filters.")
    if checkpoints:
        lines.extend(
            f"- {source_id}: completed {completed_at}; {count} documents; last URL {url}"
            for source_id, completed_at, count, url in checkpoints
        )
    else:
        lines.append("- No completed source scans.")
    lines.extend(["", "## Source health (collection-wide)", ""])
    if source_health:
        for source_id, name, status, attempted, succeeded, failures, error in source_health:
            lines.append(f"- {name} (`{source_id}`): {status or 'not scanned'}")
            if attempted:
                lines.append(f"  - Last attempt: {attempted}")
            if succeeded:
                lines.append(f"  - Last success: {succeeded}")
            if failures:
                lines.append(f"  - Consecutive failures: {failures}")
            if error:
                lines.append(f"  - Last error: {error.replace(chr(10), ' ').replace(chr(13), ' ')}")
    else:
        lines.append("- No source health records.")
    lines.extend(["", "## Recent source changes (collection-wide)", ""])
    lines.append("These scan summaries are global and are not restricted by report filters.")
    if recent_changes:
        for source_id, completed_at, new, changed, removed, status, error in recent_changes:
            if status == "failed":
                summary = (error or "No error details recorded.").replace("\r", " ").replace("\n", " ")
                lines.append(f"- {source_id} at {completed_at}: FAILED - {summary}")
            else:
                lines.append(
                    f"- {source_id} at {completed_at}: "
                    f"{new} new, {changed} changed, {removed} removed"
                )
    else:
        lines.append("- No completed source scans.")
    lines.extend(["", "## Unreviewed topic candidates", ""])
    if candidate_topics:
        lines.extend(
            f"- {category}: {count} candidate articles"
            for category, count in candidate_topics
        )
    else:
        lines.append("- No current taxonomy candidates found.")
    lines.extend(
        [
            "",
            "## Unreviewed evidence statements",
            "",
            f"- {unresolved_evidence_count} current evidence statements remain unreviewed.",
        ]
    )
    lines.extend(["", "## Reviewed assessments", ""])
    if accepted:
        for url, canonical, title, topic_id, category, pillar, summary, excerpt, reviewer, reviewed_at in accepted:
            lines.extend(
                [
                    f"### [{category}: {title}]({canonical or url})",
                    f"- Topic: `{topic_id}` ({pillar})",
                    f"- Reviewed by: {reviewer} on {reviewed_at}",
                    f"- Summary: {summary}",
                    f'- Supporting excerpt: "{excerpt}"',
                    "",
                ]
            )
    else:
        lines.append("- No accepted assessments yet.")
    lines.extend(["", "## Reviewed evidence statements", ""])
    if accepted_statements:
        for (
            statement_id, statement_type, text, locator, summary, reviewer,
            reviewed_at, canonical, url, title, model_version, method, result,
            limitations,
        ) in accepted_statements:
            citation = canonical or url
            if locator and locator.startswith("page:"):
                citation += f"#page={locator.split(':', 1)[1]}"
            lines.extend(
                [
                    f"### [{statement_type}: {title}]({citation})",
                    f"- Evidence statement: #{statement_id}",
                    f"- Reviewed by: {reviewer} on {reviewed_at}",
                    f'- Source text: "{text}"',
                    f"- Review summary: {summary}",
                ]
            )
            if model_version:
                lines.append(f"- Model/system version: {model_version}")
            if method:
                lines.append(f"- Method: {method}")
            if result:
                lines.append(f"- Result: {result}")
            if limitations:
                lines.append(f"- Limitations: {limitations}")
            lines.append("")
    else:
        lines.append("- No accepted evidence statements yet.")
    lines.extend(["", "## Attributable urgency and progress assessments", ""])
    lines.append(
        "Scores are time-bounded and cited. Human and LLM judge assessments are attributed separately; neither is computed from publication counts."
    )
    if urgency_assessments:
        for row in urgency_assessments:
            (
                assessment_id, topic_id, category, version, period_start, period_end,
                score, confidence, rationale, uncertainty, reviewer, reviewed_at,
                progress_status, assessor_type, judge_provider, judge_model,
            ) = row
            assessor = (
                f"LLM judge {judge_provider}/{judge_model}"
                if assessor_type == "llm"
                else f"Human reviewer {reviewer}"
            )
            lines.extend(
                [
                    f"### {category} (`{topic_id}`): urgency {score}/5 "
                    f"({URGENCY_RUBRIC[score].split(':', 1)[0]})",
                    f"- Assessment period: {period_start} to {period_end}",
                    f"- Rubric: {URGENCY_RUBRIC[score]}",
                    f"- Progress status: {progress_status.replace('_', ' ')}",
                    f"- Taxonomy version: {version}",
                    f"- Assessor: {assessor}",
                    f"- Assessor confidence: {confidence:.2f}",
                    f"- Rationale: {rationale}",
                    f"- Uncertainty: {uncertainty}",
                    f"- Recorded on: {reviewed_at}",
                    "- Cited evidence:",
                ]
            )
            for evidence in list_urgency_evidence(connection, assessment_id):
                evidence_id, text, locator, title, canonical, url = evidence
                citation = canonical or url
                if locator and locator.startswith("page:"):
                    citation += f"#page={locator.split(':', 1)[1]}"
                lines.append(
                    f'  - [{title}]({citation}) (statement #{evidence_id}): "{text}"'
                )
            lines.append("")
    else:
        lines.append("- No current reviewer-assessed urgency for this report scope.")
    lines.extend(["", "## Reviewed relationships", ""])
    if accepted_relationships:
        for (
            relation_type, span, explanation, confidence, review_summary, source_text,
            source_canonical, source_url, target_text, target_canonical,
            target_url, reviewer,
        ) in accepted_relationships:
            lines.extend(
                [
                    f"### {relation_type.title()}",
                    f"- From: [{source_text}]({source_canonical or source_url})",
                    f"- To: [{target_text}]({target_canonical or target_url})",
                    f"- Supporting span: {span}",
                    f"- Explanation: {explanation}",
                    f"- Review summary: {review_summary}",
                    f"- Reviewed by: {reviewer}",
                ]
            )
            if confidence is not None:
                lines.append(f"- Reviewer confidence: {confidence:.2f}")
            lines.append("")
    else:
        lines.append("- No accepted relationships yet.")
    lines.extend(["", "## Reviewed model lineage", ""])
    if accepted_lineage:
        for row in accepted_lineage:
            (
                relation_type, rationale, confidence, review_summary, predecessor_org,
                predecessor_name, predecessor_version, predecessor_date,
                successor_org, successor_name, successor_version,
                successor_date, statement, canonical, url, reviewer,
            ) = row
            lines.extend(
                [
                    f"### {predecessor_org} {predecessor_name} {predecessor_version} "
                    f"({predecessor_date}) {relation_type.replace('_', ' ')} "
                    f"{successor_org} {successor_name} {successor_version} ({successor_date})",
                    f"- Evidence: [{statement}]({canonical or url})",
                    f"- Rationale: {rationale}",
                    f"- Review summary: {review_summary}",
                    f"- Reviewed by: {reviewer}",
                ]
            )
            if confidence is not None:
                lines.append(f"- Reviewer confidence: {confidence:.2f}")
            lines.append("")
    else:
        lines.append("- No accepted model lineage links yet.")
    lines.extend(["", "## Rejected candidates", ""])
    lines.append(f"- {rejected_count} candidate tags rejected; excluded from findings.")
    lines.extend(["", "## Indexed articles", ""])
    if not articles:
        lines.append("- No articles indexed yet.")
    if removed_total:
        lines.append(
            f"- {removed_total} previously indexed documents are absent from their complete source indexes."
        )
    stream_names = {
        "frontier_claim": "Frontier-lab claim",
        "independent_observation": "Independent observation",
    }
    for (
        url, canonical, publisher, document_type, stream, title, model_version,
        model_version_source,
        published, date_source, date_quality, updated, is_current, last_change,
        listing_text, listing_date_text
    ) in articles:
        published_date = published[:10] if published else "date unknown"
        lines.extend(
            [
                f"### [{title}]({canonical or url})",
                f"- Publisher: {publisher} ({stream_names.get(stream, stream)})",
                f"- Document type: {document_type}",
                f"- Index status: {'current' if is_current else 'removed'}",
                f"- Last scan status: {last_change}",
                f"- Published: {published_date}",
                f"- Date provenance: {date_source} ({date_quality} quality)",
            ]
        )
        if updated:
            lines.append(f"- Updated: {updated[:10]}")
        if model_version:
            lines.append(f"- Model/system version: {model_version}")
            source_labels = {
                "source_config": "source configuration",
                "card_title": "system-card title",
                "card_url_alias": "curated card URL mapping",
            }
            identity_source = source_labels.get(model_version_source)
            if identity_source:
                lines.append(f"- Model identity provenance: {identity_source}")
        if listing_date_text and not published:
            lines.append(
                f"- Listing date text: {listing_date_text} (no exact publication day)"
            )
        if listing_text:
            blurb = listing_text[:300].strip()
            if len(listing_text) > 300:
                blurb += "..."
            lines.append(f"- Listing text: {blurb}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_topic_timeline_svg(analysis: dict[str, object]) -> str:
    topics = analysis["topics"]
    years = analysis["years"]
    activity = {
        (str(year), str(topic_id), str(stream)): int(count)
        for year, topic_id, stream, count in analysis["activity"]
    }
    streams = (
        ("frontier_claim", "Frontier-lab claims", "#2563eb"),
        ("independent_observation", "Independent observations", "#dc2626"),
    )
    row_height = 22
    left = 275
    cell_width = 62
    year_width = cell_width * len(streams)
    width = left + year_width * len(years) + 28
    height = 104 + row_height * len(topics)
    maximum = max(activity.values(), default=0)
    output = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<title>Annual publication attention for every safety topic, separated by evidence stream</title>",
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="18" y="25" font-size="17" font-weight="bold" fill="#0f172a">Annual publication attention by safety topic</text>',
        '<text x="18" y="44" font-size="11" fill="#475569">Cell counts are tagged publications, not severity. Topics with no matches remain visible.</text>',
    ]
    for year_index, year in enumerate(years):
        year_x = left + year_index * year_width
        output.append(
            f'<text x="{year_x + year_width / 2}" y="66" text-anchor="middle" font-size="13" font-weight="bold" fill="#0f172a">{escape(str(year))}</text>'
        )
        for stream_index, (stream, label, color) in enumerate(streams):
            x = year_x + stream_index * cell_width
            short_label = "Claim" if stream == "frontier_claim" else "Independent"
            output.append(
                f'<text x="{x + cell_width / 2}" y="83" text-anchor="middle" font-size="9" fill="{color}">{short_label}</text>'
            )
    for row_index, (topic_id, category, pillar, description) in enumerate(topics):
        y = 96 + row_index * row_height
        label = f"{topic_id}  ·  {category} / {pillar}"
        output.append(
            f'<text x="14" y="{y + 14}" font-size="10" fill="#1e293b">{escape(label[:42])}'
            f'<title>{escape(str(description))}</title></text>'
        )
        for year_index, year in enumerate(years):
            for stream_index, (stream, stream_label, color) in enumerate(streams):
                count = activity.get((str(year), str(topic_id), stream), 0)
                x = left + year_index * year_width + stream_index * cell_width
                opacity = 0.06 if not count or not maximum else 0.15 + 0.78 * (count / maximum) ** 0.5
                output.append(
                    f'<rect x="{x + 2}" y="{y}" width="{cell_width - 4}" height="{row_height - 2}" rx="2" fill="{color}" fill-opacity="{opacity:.2f}">'
                    f'<title>{escape(str(year))} — {escape(str(topic_id))} — {stream_label}: {count} publications</title></rect>'
                )
                if count:
                    output.append(
                        f'<text x="{x + cell_width / 2}" y="{y + 14}" text-anchor="middle" font-size="10" fill="#0f172a">{count}</text>'
                    )
    output.extend(
        [
            "</svg>",
            "",
        ]
    )
    return "\n".join(output)


def render_topic_network_svg(
    analysis: dict[str, object],
    year: str,
) -> str:
    topics = analysis["topics"]
    pillars = ("alignment", "both", "control")
    pillar_labels = {
        "alignment": "AI alignment",
        "both": "Cross-cutting",
        "control": "AI control",
    }
    pillar_colors = {
        "alignment": "#2563eb",
        "both": "#7c3aed",
        "control": "#08916b",
    }
    lane_lefts = {"alignment": 20, "both": 410, "control": 800}
    lane_width = 380
    top = 108
    row_height = 58
    pillar_topics = {
        pillar: [row for row in topics if row[2] == pillar]
        for pillar in pillars
    }
    maximum_rows = max((len(rows) + 1) // 2 for rows in pillar_topics.values()) or 1
    height = max(820, top + maximum_rows * row_height + 140)
    width = 1200
    positions: dict[str, tuple[float, float]] = {}
    topic_labels: dict[str, str] = {}
    topic_info = {str(row[0]): row for row in topics}
    for pillar in pillars:
        rows = pillar_topics[pillar]
        lane_left = lane_lefts[pillar]
        for index, row in enumerate(rows):
            topic_id = str(row[0])
            column = index % 2
            row_index = index // 2
            y = top + row_index * row_height + row_height / 2
            positions[topic_id] = (lane_left + 14 + column * 184, y)
            topic_labels[topic_id] = topic_id.replace("-", " ")

    counts_by_topic: dict[str, dict[str, int]] = {}
    for item_year, topic_id, stream, count in analysis["activity"]:
        if str(item_year) == year:
            counts_by_topic.setdefault(str(topic_id), {})[str(stream)] = int(count)
    assessment_by_topic: dict[str, list[tuple[object, ...]]] = {}
    for assessment in analysis["assessments"]:
        if assessment[5][:4] == year:
            assessment_by_topic.setdefault(str(assessment[1]), []).append(assessment)
    score_colors = {
        1: "#bbf7d0",
        2: "#86efac",
        3: "#fde68a",
        4: "#fdba74",
        5: "#fca5a5",
    }
    edges: list[tuple[float, str]] = []
    for edge_year, source, target, count, source_urls in analysis["co_mentions"]:
        if str(edge_year) == year and source in positions and target in positions:
            cross_pillar = topic_info[str(source)][2] != topic_info[str(target)][2]
            if count < (2 if cross_pillar else 3):
                continue
            start_x, start_y = positions[str(source)]
            end_x, end_y = positions[str(target)]
            curve_x = (start_x + end_x) / 2
            bend = 10 if (str(source) + str(target)) < (str(target) + str(source)) else -10
            source_links = ", ".join(json.loads(source_urls))
            edges.append(
                (
                    0,
                    f'<path d="M {start_x + 9:.1f} {start_y:.1f} Q {curve_x:.1f} {(start_y + end_y) / 2 + bend:.1f} {end_x - 9:.1f} {end_y:.1f}" fill="none" stroke="#64748b" stroke-width="{min(3.2, 0.8 + float(count) ** 0.5):.1f}" stroke-dasharray="5 4" stroke-opacity="0.52"><title>Candidate co-mention in {count} publication(s); association only, not a reviewed or causal relationship. Sources: {escape(source_links)}</title></path>',
                )
            )
    for edge in analysis["accepted_links"]:
        (
            edge_year, source, target, relation_type, source_span, explanation,
            confidence, review_summary, reviewer, source_url, target_url,
        ) = edge
        if str(edge_year) != year or source not in positions or target not in positions:
            continue
        start_x, start_y = positions[str(source)]
        end_x, end_y = positions[str(target)]
        curve_x = (start_x + end_x) / 2
        relation_color = "#b91c1c" if relation_type == "causal" else "#334155"
        edges.append(
            (
                1,
                f'<path d="M {start_x + 9:.1f} {start_y:.1f} Q {curve_x:.1f} {(start_y + end_y) / 2:.1f} {end_x - 9:.1f} {end_y:.1f}" fill="none" stroke="{relation_color}" stroke-width="2" marker-end="url(#arrow)"><title>Accepted {escape(str(relation_type))} relationship; reviewed by {escape(str(reviewer))}; confidence: {confidence}; review: {escape(str(review_summary))}. {escape(str(explanation))} Supporting span: {escape(str(source_span))} [{escape(str(source_url))}] → [{escape(str(target_url))}]</title></path>',
            )
        )
    output = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f"<title>AI safety topic network for {escape(year)}. Node size encodes assessed urgency only; candidate publication co-mentions are dashed.</title>",
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="#334155"/></marker></defs>',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="24" y="28" font-size="18" font-weight="bold" fill="#0f172a">AI safety problem map — {escape(year)}</text>',
        '<text x="24" y="49" font-size="11" fill="#475569">All current taxonomy topics are shown. Node size is explicit assessed urgency (1–5), not publication volume.</text>',
        '<text x="24" y="66" font-size="11" fill="#475569">Dashed candidates: cross-pillar links in 2+ publications; within-pillar links in 3+. Hover for sources.</text>',
        '<text x="24" y="81" font-size="11" fill="#475569">Solid arrows are accepted source-linked relationships, dated by review year. Neither edge implies causation by itself.</text>',
    ]
    for pillar in pillars:
        lane_left = lane_lefts[pillar]
        lane_rows = pillar_topics[pillar]
        output.append(
            f'<rect x="{lane_left}" y="92" width="{lane_width}" height="{height - 118}" rx="8" fill="{pillar_colors[pillar]}" fill-opacity="0.035" stroke="{pillar_colors[pillar]}" stroke-opacity="0.15"/>'
        )
        output.append(
            f'<text x="{lane_left + 14}" y="111" font-size="12" font-weight="bold" fill="{pillar_colors[pillar]}">{pillar_labels[pillar]} ({len(lane_rows)} topics)</text>'
        )
    output.extend(item[1] for item in sorted(edges, key=lambda item: item[0]))
    for topic_id, row in topic_info.items():
        x, y = positions[topic_id]
        _, category, pillar, description = row
        counts = counts_by_topic.get(topic_id, {})
        topic_assessments = assessment_by_topic.get(topic_id, [])
        human = [item for item in topic_assessments if item[13] == "human"]
        llm = [item for item in topic_assessments if item[13] == "llm"]
        latest_human = max(human, key=lambda item: str(item[11])) if human else None
        latest_llm_by_judge: dict[tuple[str, str], tuple[object, ...]] = {}
        for item in llm:
            key = (str(item[14]), str(item[15]))
            if key not in latest_llm_by_judge or str(item[11]) > str(latest_llm_by_judge[key][11]):
                latest_llm_by_judge[key] = item
        human_score = int(latest_human[6]) if latest_human else None
        radius = 5 + human_score * 2.5 if human_score is not None else 6
        fill = score_colors.get(human_score, "#cbd5e1")
        tooltip_lines = [
            f"{topic_id} ({category}; {pillar})",
            str(description),
            f"Frontier-lab publication mentions: {counts.get('frontier_claim', 0)}",
            f"Independent-observation publication mentions: {counts.get('independent_observation', 0)}",
        ]
        if latest_human:
            tooltip_lines.append(
                f"Human urgency: {latest_human[6]}/5; progress: {latest_human[12]}; reviewer: {latest_human[10]}; confidence: {latest_human[7]:.2f}"
            )
        else:
            tooltip_lines.append("Human urgency/progress: unassessed")
        for item in latest_llm_by_judge.values():
            tooltip_lines.append(
                f"LLM urgency: {item[6]}/5; progress: {item[12]}; judge: {item[14]}/{item[15]}; confidence: {item[7]:.2f}"
            )
        output.append(
            f'<circle cx="{x}" cy="{y:.1f}" r="{radius:.1f}" fill="{fill}" stroke="{pillar_colors[pillar]}" stroke-width="2"><title>{escape(" — ".join(tooltip_lines))}</title></circle>'
        )
        for ring_index, item in enumerate(latest_llm_by_judge.values()):
            ring_radius = 10 + int(item[6]) * 2.5 + ring_index * 3
            output.append(
                f'<circle cx="{x}" cy="{y:.1f}" r="{ring_radius:.1f}" fill="none" stroke="#7c3aed" stroke-width="1.5" stroke-dasharray="3 2"><title>Separate LLM judge score {item[6]}/5 from {escape(str(item[14]))}/{escape(str(item[15]))}; progress {escape(str(item[12]))}</title></circle>'
            )
        label = topic_labels[topic_id]
        status_label = "unassessed"
        if latest_human:
            status_label = (
                f"Human {human_score}/5 · {str(latest_human[12]).replace('_', ' ')}"
            )
        llm_labels = [f"LLM {item[6]}/5" for item in latest_llm_by_judge.values()]
        if llm_labels:
            status_label += " · " + ", ".join(llm_labels)
        output.append(
            f'<text x="{x + 17}" y="{y - 2:.1f}" font-size="10" fill="#1e293b">{escape(label[:28])}'
            f'<title>{escape(" | ".join(tooltip_lines))}</title></text>'
        )
        output.append(
            f'<text x="{x + 17}" y="{y + 12:.1f}" font-size="9" fill="#475569">{escape(status_label[:32])}'
            f'<title>{escape(" | ".join(tooltip_lines))}</title></text>'
        )
    output.extend(
        [
            f'<circle cx="34" cy="{height - 37}" r="6" fill="#fde68a" stroke="#475569"/><text x="46" y="{height - 33}" font-size="10" fill="#334155">Human-assessed urgency scales node size (1–5); gray small node = unassessed</text>',
            f'<circle cx="34" cy="{height - 17}" r="9" fill="none" stroke="#7c3aed" stroke-width="1.5" stroke-dasharray="3 2"/><text x="50" y="{height - 13}" font-size="10" fill="#334155">LLM judge urgency shown by separate dashed ring; not averaged into human score</text>',
            "</svg>",
            "",
        ]
    )
    return "\n".join(output)


def render_analysis_svg(analysis: dict[str, list[tuple[object, ...]]]) -> str:
    monthly = analysis["monthly"]
    months = sorted({str(row[0]) for row in monthly})
    streams = {
        "frontier_claim": ("Frontier-lab claims", "#2563eb"),
        "independent_observation": ("Independent observations", "#dc2626"),
    }
    counts = {
        (str(month), str(stream)): int(count)
        for month, stream, count in monthly
    }
    width, height = 900, 760
    left, right, top = 64, 30, 42
    plot_width = width - left - right
    maximum = max(counts.values(), default=0)
    maximum = max(maximum, 1)
    output = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<title>Publication attention by time, topic, source, and model version</title>",
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="24" y="24" font-size="16" font-weight="bold" fill="#0f172a">Monthly publications by evidence stream</text>',
        f'<line x1="{left}" y1="{top + 190}" x2="{width - right}" y2="{top + 190}" stroke="#64748b"/>',
    ]
    for tick in range(5):
        value = maximum * tick / 4
        y = top + 190 - 190 * tick / 4
        output.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" stroke="#e2e8f0"/>'
        )
        output.append(
            f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#334155">{value:.0f}</text>'
        )
    if months:
        x_positions = {
            month: left + (plot_width / max(len(months) - 1, 1)) * index
            for index, month in enumerate(months)
        }
        for month in months:
            x = x_positions[month]
            output.append(
                f'<text x="{x:.1f}" y="{top + 212}" text-anchor="middle" font-size="10" fill="#334155">{escape(month)}</text>'
            )
        for stream, (label, color) in streams.items():
            points = []
            for month in months:
                count = counts.get((month, stream), 0)
                x = x_positions[month]
                y = top + 190 - (count / maximum) * 190
                points.append(f"{x:.1f},{y:.1f}")
            output.append(
                f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2"/>'
            )
            for month, point in zip(months, points):
                x, y = (float(value) for value in point.split(","))
                output.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{color}">'
                    f'<title>{label}, {month}: {counts.get((month, stream), 0)}</title></circle>'
                )
    else:
        output.append(
            '<text x="400" y="160" text-anchor="middle" font-size="14" fill="#475569">No matching publication data</text>'
        )
    for index, (label, color) in enumerate(streams.values()):
        x = left + index * 250
        output.append(f'<line x1="{x}" y1="{top + 232}" x2="{x + 18}" y2="{top + 232}" stroke="{color}" stroke-width="3"/>')
        output.append(f'<text x="{x + 24}" y="{top + 236}" font-size="11" fill="#334155">{label}</text>')

    def add_bar_section(
        title: str,
        rows: list[tuple[object, ...]],
        label_factory: Callable[[tuple[object, ...]], str],
        y_start: int,
    ) -> None:
        output.append(
            f'<text x="24" y="{y_start}" font-size="15" font-weight="bold" fill="#0f172a">{title}</text>'
        )
        entries = rows[:5]
        if not entries:
            output.append(
                f'<text x="32" y="{y_start + 24}" font-size="12" fill="#475569">No matching publications</text>'
            )
            return
        bar_max = max(int(row[-1]) for row in entries) or 1
        for index, row in enumerate(entries):
            y = y_start + 16 + index * 22
            label = str(label_factory(row))[:42]
            value = int(row[-1])
            bar_width = 460 * value / bar_max
            output.append(
                f'<text x="32" y="{y + 12}" font-size="11" fill="#334155">{escape(label)}</text>'
            )
            output.append(
                f'<rect x="360" y="{y}" width="{bar_width:.1f}" height="15" fill="#475569"/>'
            )
            output.append(
                f'<text x="{368 + bar_width:.1f}" y="{y + 12}" font-size="11" fill="#334155">{value}</text>'
            )

    add_bar_section(
        "Publications by topic",
        analysis["topics"],
        lambda row: f"{row[1]} ({row[0]})",
        300,
    )
    add_bar_section(
        "Publications by source",
        analysis["sources"],
        lambda row: f"{row[1]} ({row[0]})",
        425,
    )
    add_bar_section(
        "Publications by model/version",
        analysis["models"],
        lambda row: row[0],
        550,
    )
    output.append("</svg>")
    return "\n".join(output) + "\n"


def write_report(
    connection: sqlite3.Connection,
    output: Path,
    filters: ReportFilters | None = None,
    coverage_manifest: CoverageManifest | None = None,
    *,
    provisional_baseline: bool = False,
) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    chart = output.with_suffix(".svg")
    analysis = publication_analysis(connection, filters)
    temporal = temporal_topic_analysis(connection, filters)
    timeline = output.with_name(f"{output.stem}-topics.svg")
    map_paths = {
        str(year): output.with_name(f"{output.stem}-map-{year}.svg")
        for year in temporal["years"]
    }
    chart.write_text(render_analysis_svg(analysis), encoding="utf-8")
    timeline.write_text(render_topic_timeline_svg(temporal), encoding="utf-8")
    for year, map_path in map_paths.items():
        map_path.write_text(render_topic_network_svg(temporal, year), encoding="utf-8")
    output.write_text(
        render_report(
            connection,
            filters,
            chart.name,
            timeline.name,
            {year: map_path.name for year, map_path in map_paths.items()},
            temporal,
            coverage_manifest,
            provisional_baseline,
        ),
        encoding="utf-8",
    )
