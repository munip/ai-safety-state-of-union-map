from __future__ import annotations

from datetime import date
from html import escape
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
)
from ai_safety_map.storage import list_source_health


def render_report(
    connection: sqlite3.Connection,
    filters: ReportFilters | None = None,
    chart_name: str | None = None,
) -> str:
    filters = filters or ReportFilters()
    article_where, article_parameters = article_filter_sql(filters)
    articles = connection.execute(
        """
        SELECT url, canonical_url, publisher, document_type, evidence_stream, title,
               model_version, published_at, updated_at, summary, is_current, last_change
        FROM articles AS a
        WHERE """ + article_where + """
        ORDER BY COALESCE(published_at, retrieved_at) DESC, title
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
        ORDER BY COALESCE(a.published_at, a.retrieved_at) DESC, a.title, tc.topic_id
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
        ORDER BY COALESCE(a.published_at, a.retrieved_at) DESC, es.id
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
    urgency_assessments = list_urgency_assessments(connection, filters)
    source_health = list_source_health(connection)
    last_run = connection.execute(
        """
        SELECT completed_at, article_count FROM scan_runs
        WHERE status = 'success' ORDER BY id DESC LIMIT 1
        """
    ).fetchone()

    lines = [
        "# AI Safety State-of-the-Union Map",
        "",
        f"Generated: {date.today().isoformat()}",
        "",
        "> Topic matches below are automated candidates, not verified claims. Counts measure indexed articles, not challenge severity.",
        "> Publication attention is shown separately from reviewer-assessed urgency; neither is inferred from article counts.",
        "",
    ]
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
                f"Last collection-wide scan: {last_run[0]} "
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
    lines.extend(["", "## Reviewer-assessed urgency", ""])
    lines.append(
        "Urgency scores are explicit, time-bounded human assessments with cited evidence; they are not computed from publication counts."
    )
    if urgency_assessments:
        for row in urgency_assessments:
            (
                assessment_id, topic_id, category, version, period_start, period_end,
                score, confidence, rationale, uncertainty, reviewer, reviewed_at,
            ) = row
            lines.extend(
                [
                    f"### {category} (`{topic_id}`): urgency {score}/5 "
                    f"({URGENCY_RUBRIC[score].split(':', 1)[0]})",
                    f"- Assessment period: {period_start} to {period_end}",
                    f"- Rubric: {URGENCY_RUBRIC[score]}",
                    f"- Taxonomy version: {version}",
                    f"- Reviewer confidence: {confidence:.2f}",
                    f"- Rationale: {rationale}",
                    f"- Uncertainty: {uncertainty}",
                    f"- Reviewed by: {reviewer} on {reviewed_at}",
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
) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    chart = output.with_suffix(".svg")
    analysis = publication_analysis(connection, filters)
    chart.write_text(render_analysis_svg(analysis), encoding="utf-8")
    output.write_text(
        render_report(connection, filters, chart.name),
        encoding="utf-8",
    )
