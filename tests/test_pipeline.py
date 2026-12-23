from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from ai_safety_map.cli import load_taxonomy
from ai_safety_map.ingest import (
    discover_article_urls,
    find_topic_candidates,
    parse_article,
    robots_allows,
    canonicalize,
)
from ai_safety_map.report import render_report
from ai_safety_map.review import apply_review, list_reviews
from ai_safety_map.storage import connect, save_records


SOURCE = {
    "id": "example",
    "name": "Example Lab",
    "organization": "Example",
    "evidence_stream": "frontier_claim",
    "document_type": "research_blog_post",
    "listing_url": "https://example.org/blog/",
    "host": "example.org",
    "path_pattern": r"^/blog/\d{4}/[^/]+/?$",
}

TAXONOMY = [
    {
        "id": "oversight",
        "category": "Oversight",
        "pillar": "control",
        "keywords": ["human oversight", "monitoring"],
    },
    {
        "id": "interpretability",
        "category": "Interpretability",
        "pillar": "alignment",
        "keywords": ["mechanistic interpretability"],
    },
]


class PipelineTests(unittest.TestCase):
    def test_discovery_keeps_unique_matching_https_links_on_configured_host(self) -> None:
        html = """
        <a href="/blog/2026/monitoring/">One</a>
        <a href="https://example.org/blog/2026/monitoring/#top">Duplicate</a>
        <a href="https://elsewhere.org/blog/2026/other/">Other host</a>
        <a href="/about/">Not an article</a>
        <a href="http://example.org/blog/2026/insecure/">Insecure</a>
        """
        self.assertEqual(
            discover_article_urls(SOURCE, html),
            ["https://example.org/blog/2026/monitoring/"],
        )

    def test_article_metadata_and_topic_matches_are_candidates(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/monitoring/",
            """
            <html><head>
            <link rel="canonical" href="https://example.org/blog/2026/monitoring-canonical/">
            <meta property="article:published_time" content="2026-03-04T10:00:00Z">
            <meta property="article:modified_time" content="2026-03-05T10:00:00Z">
            <meta name="description" content="A study of human oversight."></head>
            <body><h1>Human oversight</h1><p>We evaluate monitoring in agent settings.</p></body></html>
            """,
        )
        candidates = find_topic_candidates(
            f"{article.title} {article.summary} {article.text}", TAXONOMY
        )
        self.assertEqual(article.title, "Human oversight")
        self.assertEqual(article.published_at, "2026-03-04T10:00:00+00:00")
        self.assertEqual(article.updated_at, "2026-03-05T10:00:00+00:00")
        self.assertEqual(
            article.canonical_url,
            "https://example.org/blog/2026/monitoring-canonical/",
        )
        self.assertEqual(article.document_type, "research_blog_post")
        self.assertEqual(candidates[0]["topic_id"], "oversight")
        self.assertEqual(candidates[0]["match_count"], 2)

    def test_robots_policy_is_respected(self) -> None:
        policy = "User-agent: AI-Safety-State-Map\nDisallow: /private/"
        self.assertFalse(robots_allows(policy, "https://example.org/private/report"))
        self.assertTrue(robots_allows(policy, "https://example.org/blog/report"))

    def test_canonicalize_rejects_credentials_and_nonstandard_ports(self) -> None:
        for url in (
            "https://user:password@example.org/blog/report",
            "https://example.org:8443/blog/report",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                canonicalize(url)

    def test_storage_is_idempotent_and_report_cites_source(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/monitoring/",
            "<h1>Monitoring</h1><p>Human oversight.</p>",
        )
        candidates = find_topic_candidates(article.text, TAXONOMY)
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "state.db"
            with connect(database) as connection:
                save_records(connection, [(article, candidates)])
                save_records(connection, [(article, candidates)])
                count = connection.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
                report = render_report(connection)
            self.assertEqual(count, 1)
            self.assertIn(article.url, report)
            self.assertIn("automated candidates", report)

    def test_review_decision_survives_rescan_and_appears_in_report(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/monitoring/",
            "<h1>Monitoring</h1><p>Human oversight.</p>",
        )
        candidates = find_topic_candidates(article.text, TAXONOMY)
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(connection, [(article, candidates)], taxonomy_version="1.0.0")
                apply_review(
                    connection,
                    article_url=article.url,
                    topic_id="oversight",
                    decision="accept",
                    reviewer="reviewer-1",
                    summary="The article evaluates human oversight.",
                    excerpt=None,
                    taxonomy=TAXONOMY,
                    taxonomy_version="1.0.0",
                )
                save_records(connection, [(article, candidates)], taxonomy_version="1.0.1")
                review = connection.execute(
                    """
                    SELECT review_status, taxonomy_version, review_summary, reviewed_by
                    FROM topic_candidates WHERE article_url = ? AND topic_id = 'oversight'
                    """,
                    (article.url,),
                ).fetchone()
                report = render_report(connection)
                queue = list_reviews(connection)
            self.assertEqual(review, ("accepted", "1.0.1", "The article evaluates human oversight.", "reviewer-1"))
            self.assertIn("The article evaluates human oversight.", report)
            self.assertEqual(queue, [])

    def test_reclassification_rejects_old_topic_and_accepts_new_topic(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/monitoring/",
            "<h1>Monitoring</h1><p>Human oversight.</p>",
        )
        candidates = find_topic_candidates(article.text, TAXONOMY)
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(connection, [(article, candidates)], taxonomy_version="1.0.0")
                apply_review(
                    connection,
                    article_url=article.url,
                    topic_id="oversight",
                    decision="reclassify",
                    reviewer="reviewer-2",
                    summary="The passage is about interpretability, not oversight.",
                    excerpt="Human oversight is studied through mechanistic interpretability.",
                    taxonomy=TAXONOMY,
                    taxonomy_version="1.0.0",
                    new_topic_id="interpretability",
                )
                states = dict(
                    connection.execute(
                        "SELECT topic_id, review_status FROM topic_candidates WHERE article_url = ?",
                        (article.url,),
                    ).fetchall()
                )
            self.assertEqual(states["oversight"], "rejected")
            self.assertEqual(states["interpretability"], "accepted")

    def test_old_database_migrates_metadata_and_review_columns(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "legacy.db"
            legacy = sqlite3.connect(database)
            legacy.executescript(
                """
                CREATE TABLE articles (
                    url TEXT PRIMARY KEY, source_id TEXT NOT NULL, source_name TEXT NOT NULL,
                    organization TEXT NOT NULL, evidence_stream TEXT NOT NULL, title TEXT NOT NULL,
                    published_at TEXT, summary TEXT NOT NULL, first_seen_at TEXT NOT NULL,
                    retrieved_at TEXT NOT NULL
                );
                CREATE TABLE topic_candidates (
                    article_url TEXT NOT NULL, topic_id TEXT NOT NULL, category TEXT NOT NULL,
                    pillar TEXT NOT NULL, match_count INTEGER NOT NULL, excerpt TEXT NOT NULL,
                    review_status TEXT NOT NULL DEFAULT 'candidate',
                    PRIMARY KEY (article_url, topic_id)
                );
                CREATE TABLE scan_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, completed_at TEXT NOT NULL,
                    article_count INTEGER NOT NULL
                );
                INSERT INTO articles VALUES (
                    'https://example.org/a', 'example', 'Example Lab', 'Example',
                    'frontier_claim', 'Title', NULL, 'Summary', '2026-01-01', '2026-01-01'
                );
                INSERT INTO topic_candidates VALUES (
                    'https://example.org/a', 'oversight', 'Oversight', 'control', 1,
                    'Excerpt', 'candidate'
                );
                """
            )
            legacy.close()
            with connect(database) as connection:
                article = connection.execute(
                    """
                    SELECT canonical_url, publisher, document_type
                    FROM articles WHERE url = 'https://example.org/a'
                    """
                ).fetchone()
                candidate = connection.execute(
                    """
                    SELECT taxonomy_version, review_summary, is_current
                    FROM topic_candidates WHERE topic_id = 'oversight'
                    """
                ).fetchone()
            self.assertEqual(article, ("https://example.org/a", "Example", "article"))
            self.assertEqual(candidate, ("0.1.0", None, 1))

    def test_versioned_taxonomy_and_reference_links_are_valid(self) -> None:
        version, topics = load_taxonomy(Path("data/taxonomy.json"))
        references = json.loads(Path("data/references.json").read_text(encoding="utf-8"))["references"]
        reference_ids = {reference["id"] for reference in references}
        self.assertEqual(version, "1.0.0")
        self.assertGreaterEqual(len(topics), 40)
        self.assertTrue(
            all(reference_id in reference_ids for topic in topics for reference_id in topic["reference_ids"])
        )


if __name__ == "__main__":
    unittest.main()
