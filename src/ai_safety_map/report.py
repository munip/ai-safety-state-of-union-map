from __future__ import annotations

import sqlite3
from pathlib import Path


def render_report(connection: sqlite3.Connection) -> str:
    articles = connection.execute(
        """
        SELECT url, canonical_url, publisher, document_type, evidence_stream, title,
               model_version, published_at, updated_at, summary, is_current, last_change
        FROM articles
        ORDER BY COALESCE(published_at, retrieved_at) DESC, title
        """
    ).fetchall()
    checkpoints = connection.execute(
        """
        SELECT source_id, completed_at, article_count, last_seen_url
        FROM source_checkpoints ORDER BY source_id
        """
    ).fetchall()
    recent_changes = connection.execute(
        """
        SELECT source_id, completed_at, new_count, changed_count, removed_count
        FROM scan_runs ORDER BY id DESC LIMIT 20
        """
    ).fetchall()
    totals = connection.execute(
        """
        SELECT evidence_stream, COUNT(*) FROM articles
        WHERE is_current = 1 GROUP BY evidence_stream
        """
    ).fetchall()
    removed_total = connection.execute(
        "SELECT COUNT(*) FROM articles WHERE is_current = 0"
    ).fetchone()[0]
    candidate_topics = connection.execute(
        """
        SELECT tc.category, COUNT(DISTINCT tc.article_url)
        FROM topic_candidates AS tc
        WHERE tc.review_status = 'candidate' AND tc.is_current = 1
        GROUP BY tc.category
        ORDER BY COUNT(DISTINCT tc.article_url) DESC, tc.category
        """
    ).fetchall()
    accepted = connection.execute(
        """
        SELECT tc.article_url, a.canonical_url, a.title, tc.topic_id, tc.category,
               tc.pillar, tc.review_summary, tc.excerpt, tc.reviewed_by, tc.reviewed_at
        FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        WHERE tc.review_status = 'accepted' AND tc.is_current = 1
        ORDER BY COALESCE(a.published_at, a.retrieved_at) DESC, a.title, tc.topic_id
        """
    ).fetchall()
    accepted_statements = connection.execute(
        """
        SELECT es.id, es.statement_type, es.statement_text, es.source_locator,
               es.review_summary, es.reviewer, es.reviewed_at, a.canonical_url, a.url,
               a.title, es.model_version, es.method, es.result, es.limitations
        FROM evidence_statements AS es
        JOIN articles AS a ON a.url = es.article_url
        WHERE es.review_status = 'accepted' AND es.is_current = 1
        ORDER BY COALESCE(a.published_at, a.retrieved_at) DESC, es.id
        """
    ).fetchall()
    accepted_relationships = connection.execute(
        """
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
        ORDER BY r.created_at, r.id
        """
    ).fetchall()
    accepted_lineage = connection.execute(
        """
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
        ORDER BY p.release_date, s.release_date
        """
    ).fetchall()
    rejected_count = connection.execute(
        "SELECT COUNT(*) FROM topic_candidates WHERE review_status = 'rejected'"
    ).fetchone()[0]
    last_run = connection.execute(
        "SELECT completed_at, article_count FROM scan_runs ORDER BY id DESC LIMIT 1"
    ).fetchone()

    lines = [
        "# AI Safety State-of-the-Union Map",
        "",
        "> Topic matches below are automated candidates, not verified claims. Counts measure indexed articles, not challenge severity.",
        "",
    ]
    if last_run:
        lines.extend([f"Last scan: {last_run[0]} ({last_run[1]} article records processed)", ""])
    lines.extend(["## Evidence streams", ""])
    if totals:
        lines.extend(f"- {stream.replace('_', ' ').title()}: {count} articles" for stream, count in totals)
    else:
        lines.append("- No articles stored yet.")
    lines.extend(["", "## Source checkpoints", ""])
    if checkpoints:
        lines.extend(
            f"- {source_id}: completed {completed_at}; {count} documents; last URL {url}"
            for source_id, completed_at, count, url in checkpoints
        )
    else:
        lines.append("- No completed source scans.")
    lines.extend(["", "## Recent source changes", ""])
    if recent_changes:
        lines.extend(
            f"- {source_id} at {completed_at}: {new} new, {changed} changed, {removed} removed"
            for source_id, completed_at, new, changed, removed in recent_changes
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
        published, updated, summary, is_current, last_change
    ) in articles:
        published_date = (published or "date unknown")[:10]
        lines.extend(
            [
                f"### [{title}]({canonical or url})",
                f"- Publisher: {publisher} ({stream_names.get(stream, stream)})",
                f"- Document type: {document_type}",
                f"- Index status: {'current' if is_current else 'removed'}",
                f"- Last scan status: {last_change}",
                f"- Published: {published_date}",
            ]
        )
        if updated:
            lines.append(f"- Updated: {updated[:10]}")
        if model_version:
            lines.append(f"- Model/system version: {model_version}")
        if summary:
            lines.append(f"- Summary: {summary}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_report(connection: sqlite3.Connection, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_report(connection), encoding="utf-8")
