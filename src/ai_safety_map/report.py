from __future__ import annotations

import sqlite3
from pathlib import Path


def render_report(connection: sqlite3.Connection) -> str:
    articles = connection.execute(
        """
        SELECT url, source_name, evidence_stream, title, published_at, summary
        FROM articles
        ORDER BY COALESCE(published_at, retrieved_at) DESC, title
        """
    ).fetchall()
    totals = connection.execute(
        """
        SELECT evidence_stream, COUNT(*) FROM articles GROUP BY evidence_stream
        """
    ).fetchall()
    by_topic = connection.execute(
        """
        SELECT tc.category, COUNT(DISTINCT a.url)
        FROM topic_candidates AS tc
        JOIN articles AS a ON a.url = tc.article_url
        GROUP BY tc.topic_id, tc.category
        ORDER BY COUNT(DISTINCT a.url) DESC, tc.category
        """
    ).fetchall()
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
    lines.extend(["", "## Topics mentioned", ""])
    if by_topic:
        lines.extend(f"- {category}: {count} candidate articles" for category, count in by_topic)
    else:
        lines.append("- No taxonomy candidates found.")
    lines.extend(["", "## Indexed articles", ""])
    if not articles:
        lines.append("- No articles indexed yet.")
    for url, source_name, stream, title, published, summary in articles:
        date = (published or "date unknown")[:10]
        lines.extend(
            [
                f"### [{title}]({url})",
                f"- Source: {source_name} ({stream.replace('_', ' ')})",
                f"- Published: {date}",
            ]
        )
        if summary:
            lines.append(f"- Summary: {summary}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_report(connection: sqlite3.Connection, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_report(connection), encoding="utf-8")
