from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from ai_safety_map.ingest import (
    discover_article_urls,
    find_topic_candidates,
    parse_article,
    robots_allows,
    canonicalize,
)
from ai_safety_map.report import render_report
from ai_safety_map.storage import connect, save_records


SOURCE = {
    "id": "example",
    "name": "Example Lab",
    "organization": "Example",
    "evidence_stream": "frontier_claim",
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
    }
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
            <html><head><meta property="article:published_time" content="2026-03-04T10:00:00Z">
            <meta name="description" content="A study of human oversight."></head>
            <body><h1>Human oversight</h1><p>We evaluate monitoring in agent settings.</p></body></html>
            """,
        )
        candidates = find_topic_candidates(
            f"{article.title} {article.summary} {article.text}", TAXONOMY
        )
        self.assertEqual(article.title, "Human oversight")
        self.assertEqual(article.published_at, "2026-03-04T10:00:00+00:00")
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


if __name__ == "__main__":
    unittest.main()
