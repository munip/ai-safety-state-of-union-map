from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from ai_safety_map.cli import load_taxonomy
from ai_safety_map.evidence import (
    apply_evidence_review,
    evaluate_dataset,
    extract_statements,
    list_evidence,
    save_statement_candidates,
)
from ai_safety_map.ingest import (
    discover_article_urls,
    find_topic_candidates,
    load_json,
    parse_article,
    parse_pdf_article,
    robots_allows,
    canonicalize,
    scan_source,
    scan_sources,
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


def make_pdf(text: str) -> bytes:
    stream = f"BT /F1 12 Tf 50 250 Td ({text}) Tj ET".encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 300] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n"
        + stream + b"\nendstream",
    ]
    document = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(document))
        document.extend(f"{index} 0 obj\n".encode("ascii") + obj + b"\nendobj\n")
    xref_offset = len(document)
    document.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    document.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        document.extend(f"{offset:010} 00000 n \n".encode("ascii"))
    document.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    return bytes(document)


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

    def test_discovery_accepts_only_configured_external_hosts_and_paths(self) -> None:
        source = {
            "listing_url": "https://example.org/cards",
            "host": "example.org",
            "allowed_hosts": ["example.org", "assets.example.org"],
            "path_patterns": [r"^/[a-f0-9]+\.pdf$"],
        }
        html = """
        <a href="https://assets.example.org/abc123.pdf">System card</a>
        <a href="https://untrusted.example/abc123.pdf">External</a>
        <a href="https://assets.example.org/notes.html">HTML</a>
        """
        self.assertEqual(
            discover_article_urls(source, html),
            ["https://assets.example.org/abc123.pdf"],
        )

    def test_discovery_filters_system_cards_by_nested_link_text(self) -> None:
        source = {
            "listing_url": "https://example.org/publications/",
            "host": "example.org",
            "allowed_hosts": ["example.org", "cards.example.org"],
            "path_patterns": [r"^/[^/]+/?$"],
            "link_text_pattern": "system card",
        }
        html = """
        <a href="https://cards.example.org/gpt-5">
          <div><h3>GPT-5 System Card</h3></div>
        </a>
        <a href="/index/another/">Ordinary research</a>
        """
        self.assertEqual(
            discover_article_urls(source, html),
            ["https://cards.example.org/gpt-5"],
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
        self.assertEqual(len(article.content_hash), 64)
        self.assertEqual(candidates[0]["topic_id"], "oversight")
        self.assertEqual(candidates[0]["match_count"], 2)

    def test_pdf_extraction_preserves_page_locator(self) -> None:
        article = parse_pdf_article(
            SOURCE,
            "https://assets.example.org/report.pdf",
            make_pdf("Human oversight is evaluated."),
        )
        self.assertEqual(article.document_type, "research_blog_post")
        self.assertIn("[Page 1]", article.text)
        self.assertIn("Human oversight", article.text)
        self.assertEqual(len(article.content_hash), 64)

    def test_scanner_extracts_linked_pdf_pages_with_injected_fetchers(self) -> None:
        source = {
            **SOURCE,
            "id": "example-cards",
            "name": "Example System Cards",
            "document_type": "model_system_card",
            "allowed_hosts": ["example.org", "assets.example.org"],
            "path_patterns": [r"^/[a-f0-9]+\.pdf$"],
        }
        listing = '<a href="https://assets.example.org/abc123.pdf">System card</a>'

        def fake_html_fetch(url: str, host: str) -> str:
            self.assertEqual(url, source["listing_url"])
            self.assertEqual(host, source["host"])
            return listing

        def fake_pdf_fetch(url: str, host: str) -> bytes:
            self.assertEqual(url, "https://assets.example.org/abc123.pdf")
            self.assertEqual(host, "assets.example.org")
            return make_pdf("Human oversight is evaluated.")

        records = scan_sources(
            [source],
            TAXONOMY,
            fetcher=fake_html_fetch,
            pdf_fetcher=fake_pdf_fetch,
        )
        article, candidates = records[0]
        self.assertEqual(article.document_type, "model_system_card")
        self.assertEqual(article.url, "https://assets.example.org/abc123.pdf")
        self.assertIn("[Page 1]", candidates[0]["excerpt"])

    def test_scanner_follows_pagination_and_marks_truncated_indexes_incomplete(self) -> None:
        source = {
            **SOURCE,
            "max_articles": 20,
            "max_index_pages": 2,
        }
        first_page = (
            '<a href="/blog/2026/first/">First</a>'
            '<a rel="next" href="?page=2">Next</a>'
        )
        second_page = '<a href="/blog/2026/second/">Second</a>'
        pages = {
            "https://example.org/blog/": first_page,
            "https://example.org/blog/?page=2": second_page,
            "https://example.org/blog/2026/first/": "<h1>First</h1><p>Human oversight.</p>",
            "https://example.org/blog/2026/second/": "<h1>Second</h1><p>Monitoring.</p>",
        }

        def fake_fetch(url: str, host: str) -> str:
            self.assertEqual(host, "example.org")
            return pages[url]

        scan = scan_source(source, TAXONOMY, fetcher=fake_fetch)
        self.assertEqual(len(scan.records), 2)
        self.assertTrue(scan.complete_index)

        truncated = scan_source(
            {**source, "max_index_pages": 1},
            TAXONOMY,
            fetcher=fake_fetch,
        )
        self.assertEqual(len(truncated.records), 1)
        self.assertFalse(truncated.complete_index)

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
                change_status = connection.execute(
                    "SELECT last_change FROM articles WHERE url = ?",
                    (article.url,),
                ).fetchone()
                version_count = connection.execute(
                    "SELECT COUNT(*) FROM document_versions WHERE article_url = ?",
                    (article.url,),
                ).fetchone()[0]
                report = render_report(connection)
            self.assertEqual(count, 1)
            self.assertEqual(change_status, ("unchanged",))
            self.assertEqual(version_count, 1)
            self.assertIn(article.url, report)
            self.assertIn("automated candidates", report)
            self.assertIn("Source checkpoints", report)

    def test_content_changes_and_complete_indexes_mark_removed_documents(self) -> None:
        original = parse_article(
            SOURCE,
            "https://example.org/blog/2026/monitoring/",
            "<h1>Monitoring</h1><p>Human oversight.</p>",
        )
        second = parse_article(
            SOURCE,
            "https://example.org/blog/2026/second/",
            "<h1>Second article</h1><p>Human oversight.</p>",
        )
        changed = parse_article(
            SOURCE,
            original.url,
            "<h1>Monitoring update</h1><p>Human oversight and new methods.</p>",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(
                    connection,
                    [(original, []), (second, [])],
                    taxonomy_version="1.0.0",
                    index_complete=True,
                )
                save_records(
                    connection,
                    [(changed, [])],
                    taxonomy_version="1.0.0",
                    index_complete=True,
                )
                states = dict(
                    connection.execute("SELECT url, last_change FROM articles").fetchall()
                )
                current = dict(
                    connection.execute("SELECT url, is_current FROM articles").fetchall()
                )
                scan = connection.execute(
                    """
                    SELECT new_count, changed_count, removed_count
                    FROM scan_runs ORDER BY id DESC LIMIT 1
                    """
                ).fetchone()
            self.assertEqual(states[original.url], "changed")
            self.assertEqual(states[second.url], "removed")
            self.assertEqual(current[original.url], 1)
            self.assertEqual(current[second.url], 0)
            self.assertEqual(scan, (0, 1, 1))

    def test_incomplete_index_never_marks_unseen_documents_removed(self) -> None:
        first = parse_article(
            SOURCE,
            "https://example.org/blog/2026/first/",
            "<h1>First</h1><p>Human oversight.</p>",
        )
        second = parse_article(
            SOURCE,
            "https://example.org/blog/2026/second/",
            "<h1>Second</h1><p>Human oversight.</p>",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(connection, [(first, []), (second, [])], index_complete=True)
                save_records(connection, [(first, [])], index_complete=False)
                states = dict(
                    connection.execute("SELECT url, is_current FROM articles").fetchall()
                )
            self.assertEqual(states[first.url], 1)
            self.assertEqual(states[second.url], 1)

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
                    SELECT canonical_url, publisher, document_type, content_hash, last_change
                    FROM articles WHERE url = 'https://example.org/a'
                    """
                ).fetchone()
                candidate = connection.execute(
                    """
                    SELECT taxonomy_version, review_summary, is_current
                    FROM topic_candidates WHERE topic_id = 'oversight'
                    """
                ).fetchone()
            self.assertEqual(
                article,
                ("https://example.org/a", "Example", "article", "", "unknown"),
            )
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

    def test_source_indexes_cover_cards_policies_and_independent_research(self) -> None:
        sources = load_json(Path("data/sources.json"))
        source_ids = {source["id"] for source in sources}
        self.assertTrue(
            {
                "anthropic-system-cards",
                "anthropic-responsible-scaling-policy",
                "openai-safety-alignment",
                "openai-model-system-cards",
                "metr-blog",
                "redwood-research",
            }.issubset(source_ids)
        )
        for source in sources:
            self.assertTrue(source["listing_url"].startswith("https://"))
            self.assertIn(source["host"], source.get("allowed_hosts", [source["host"]]))
            self.assertTrue(source.get("path_patterns") or source.get("path_pattern"))

    def test_statement_candidates_keep_exact_page_spans_and_review_state(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/evaluation/",
            """
            <h1>Evaluation results</h1>
            <p>[Page 3] In our evaluation, the model completed 4 of 10 tasks.
            We will publish a safety update each quarter.</p>
            """,
        )
        candidates = extract_statements(article, "1.0.0")
        self.assertEqual(
            [candidate["statement_type"] for candidate in candidates],
            ["observed_measurement", "policy_commitment"],
        )
        self.assertEqual(candidates[0]["source_locator"], "page:3")
        self.assertEqual(
            article.text[candidates[0]["char_start"]:candidates[0]["char_end"]],
            candidates[0]["statement_text"],
        )
        self.assertEqual(candidates[0]["taxonomy_version"], "1.0.0")

        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(connection, [(article, [])], taxonomy_version="1.0.0")
                save_statement_candidates(connection, article, candidates)
                statement_id = connection.execute(
                    """
                    SELECT id FROM evidence_statements
                    WHERE statement_type = 'observed_measurement'
                    """
                ).fetchone()[0]
                apply_evidence_review(
                    connection,
                    statement_id=statement_id,
                    decision="accept",
                    reviewer="reviewer-3",
                    summary="The source reports a measured benchmark result.",
                    method="Task evaluation",
                    result="4 of 10 tasks completed",
                    limitations="Small test set",
                )
                save_statement_candidates(connection, article, candidates)
                accepted = list_evidence(connection, status="accepted")
                report = render_report(connection)
                changed_article = parse_article(
                    SOURCE,
                    article.url,
                    "<h1>Evaluation results</h1><p>In our evaluation, the model completed 5 of 10 tasks.</p>",
                )
                changed_candidates = extract_statements(changed_article, "1.0.0")
                save_records(connection, [(changed_article, [])], taxonomy_version="1.0.0")
                save_statement_candidates(connection, changed_article, changed_candidates)
                old_state = connection.execute(
                    "SELECT review_status, is_current FROM evidence_statements WHERE id = ?",
                    (statement_id,),
                ).fetchone()
                current_candidates = list_evidence(connection)
            self.assertEqual(accepted[0][0], statement_id)
            self.assertIn("#page=3", report)
            self.assertIn("The source reports a measured benchmark result.", report)
            self.assertEqual(old_state, ("accepted", 0))
            self.assertTrue(current_candidates)

    def test_rule_extractor_precision_and_recall_on_labeled_set(self) -> None:
        evaluation_set = load_json(Path("data/evidence-evaluation.json"))
        metrics = evaluate_dataset(evaluation_set)
        self.assertEqual(metrics, {"precision": 1.0, "recall": 1.0, "f1": 1.0})


if __name__ == "__main__":
    unittest.main()
