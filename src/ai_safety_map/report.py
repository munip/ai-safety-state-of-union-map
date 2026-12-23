from __future__ import annotations

import sqlite3
from pathlib import Path


def render_report(connection: sqlite3.Connection) -> str:
    articles = connection.execute(
        """
        SELECT url, canonical_url, publisher, document_type, evidence_stream, title,
               model_version, published_at, updated_at, summary
        FROM articles
        ORDER BY COALESCE(published_at, retrieved_at) DESC, title
        """
    ).fetchall()
    totals = connection.execute(
        """
        SELECT evidence_stream, COUNT(*) FROM articles GROUP BY evidence_stream
        """
    ).fetchall()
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
        WHERE tc.review_status = 'accepted'
        ORDER BY COALESCE(a.published_at, a.retrieved_at) DESC, a.title, tc.topic_id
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
    lines.extend(["", "## Rejected candidates", ""])
    lines.append(f"- {rejected_count} candidate tags rejected; excluded from findings.")
    lines.extend(["", "## Indexed articles", ""])
    if not articles:
        lines.append("- No articles indexed yet.")
    stream_names = {
        "frontier_claim": "Frontier-lab claim",
        "independent_observation": "Independent observation",
    }
    for url, canonical, publisher, document_type, stream, title, model_version, published, updated, summary in articles:
        published_date = (published or "date unknown")[:10]
        lines.extend(
            [
                f"### [{title}]({canonical or url})",
                f"- Publisher: {publisher} ({stream_names.get(stream, stream)})",
                f"- Document type: {document_type}",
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
