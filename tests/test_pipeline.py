from __future__ import annotations

from contextlib import nullcontext
from datetime import date
from email.message import Message
from io import BytesIO
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.request import Request

from ai_safety_map.cli import load_taxonomy, main
from ai_safety_map.coverage import CoverageManifest, DocumentExpectation
from ai_safety_map.analysis import (
    ReportFilters,
    create_urgency_assessment,
    list_urgency_assessments,
    publication_analysis,
    temporal_topic_analysis,
)
from ai_safety_map.evidence import (
    apply_evidence_review,
    evaluate_dataset,
    extract_statements,
    list_evidence,
    save_statement_candidates,
)
from ai_safety_map.ingest import (
    MAX_PAGE_BYTES,
    _SourceRedirectHandler,
    _open_with_retries,
    discover_article_links,
    discover_article_urls,
    fetch_html,
    find_topic_candidates,
    load_json,
    parse_article,
    parse_pdf_article,
    robots_allows,
    canonicalize,
    scan_source,
    scan_sources,
    SourceScan,
    validate_sources,
)
from ai_safety_map.report import (
    render_report,
    render_topic_network_svg,
    render_topic_timeline_svg,
    write_report,
)
from ai_safety_map.review import apply_review, list_reviews
from ai_safety_map.relationships import (
    create_model_lineage,
    create_model_release,
    create_relationship,
    review_model_lineage,
    review_relationship,
)
from ai_safety_map.storage import (
    connect,
    save_records,
    list_source_health,
    record_source_attempt,
    record_source_failure,
    record_source_success,
    save_source_metadata,
    save_taxonomy,
)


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

    def test_discovery_can_upgrade_configured_http_links_without_fetching_over_http(self) -> None:
        source = {**SOURCE, "upgrade_http_links": True}
        self.assertEqual(
            discover_article_urls(
                source,
                '<a href="http://example.org/blog/2026/sonnet-card/">Card</a>',
            ),
            ["https://example.org/blog/2026/sonnet-card/"],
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

    def test_discovery_includes_linked_research_and_index_html_articles(self) -> None:
        source = {
            "listing_url": "https://alignment.anthropic.com/",
            "host": "alignment.anthropic.com",
            "allowed_hosts": [
                "alignment.anthropic.com",
                "www.anthropic.com",
            ],
            "path_patterns": [
                r"^/\d{4}/[^/]+(?:/index\.html)?/?$",
                r"^/research/[^/]+/?$",
            ],
        }
        html = """
        <a href="/2025/research/index.html">Indexed post</a>
        <a href="https://www.anthropic.com/research/alignment-faking">Linked study</a>
        <a href="https://untrusted.example/research/ignored">Untrusted</a>
        """
        self.assertEqual(
            discover_article_urls(source, html),
            [
                "https://alignment.anthropic.com/2025/research/index.html",
                "https://www.anthropic.com/research/alignment-faking",
            ],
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

    def test_discovery_excludes_system_cards_from_responsible_scaling_policy_pdfs(self) -> None:
        source = {
            "listing_url": "https://www.anthropic.com/responsible-scaling-policy",
            "host": "www.anthropic.com",
            "allowed_hosts": ["www.anthropic.com", "assets.claude.com"],
            "path_patterns": [r"^/[^/]+\.pdf$"],
            "link_text_exclude_pattern": r"^Claude\b",
        }
        html = """
        <a href="https://assets.claude.com/card.pdf">Claude 3.5 Sonnet</a>
        <a href="https://assets.claude.com/rsp.pdf">Version 3.2</a>
        <a href="https://assets.claude.com/other.pdf">See the PDF</a>
        """
        self.assertEqual(
            discover_article_urls(source, html),
            [
                "https://assets.claude.com/rsp.pdf",
                "https://assets.claude.com/other.pdf",
            ],
        )

    def test_scan_fetches_configured_supplemental_document_urls(self) -> None:
        source = {
            **SOURCE,
            "supplemental_urls": [
                "https://example.org/blog/2026/supplemental-card/"
            ],
        }
        pages = {
            "https://example.org/blog/": "<h1>Index</h1>",
            "https://example.org/blog/2026/supplemental-card/": (
                "<h1>GPT-4 System Card</h1><p>Safety evaluation.</p>"
            ),
        }

        def fetch_page(url: str, host: str) -> str:
            self.assertEqual(host, "example.org")
            return pages[url]

        scan = scan_source(
            source,
            TAXONOMY,
            fetcher=fetch_page,
        )

        self.assertEqual(len(scan.records), 1)
        article, _ = scan.records[0]
        self.assertEqual(article.title, "GPT-4 System Card")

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

    def test_system_card_title_resolves_multiple_model_identities(self) -> None:
        source = {**SOURCE, "document_type": "model_system_card"}
        article = parse_article(
            source,
            "https://example.org/blog/2026/combined-card/",
            "<h1>Claude Opus 5.6 and Sonnet 5.6 System Card</h1>",
        )

        self.assertEqual(
            article.model_version,
            "Claude Opus 5.6; Claude Sonnet 5.6",
        )
        self.assertEqual(article.model_version_source, "card_title")
        openai_article = parse_article(
            source,
            "https://openai.com/index/openai-o1-system-card/",
            "<h1>OpenAI o1 System Card</h1>",
        )
        self.assertEqual(openai_article.model_version, "OpenAI o1")
        openai_multi_model_article = parse_article(
            source,
            "https://openai.com/index/gpt-5-1-system-card/",
            "<h1>GPT-5.1 Instant and GPT-5.1 Thinking System Card Addendum</h1>",
        )
        self.assertEqual(
            openai_multi_model_article.model_version,
            "GPT-5.1 Instant; GPT-5.1 Thinking",
        )
        sora_article = parse_article(
            source,
            "https://openai.com/index/sora-2-system-card/",
            "<h1>Sora 2 System Card</h1>",
        )
        self.assertEqual(sora_article.model_version, "Sora 2")

    def test_system_card_pdf_identity_alias_is_persisted(self) -> None:
        source = {**SOURCE, "document_type": "model_system_card"}
        article = parse_pdf_article(
            source,
            "https://assets.claude.com/fed9cc193a14b84131812372d8d5857f8f304c52.pdf",
            make_pdf("Model card evidence."),
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(connection, [(article, [])])
                stored = connection.execute(
                    "SELECT model_version, model_version_source FROM articles WHERE url = ?",
                    (article.url,),
                ).fetchone()
                report = render_report(connection)

        self.assertEqual(stored, ("Claude 3.5 Sonnet", "card_url_alias"))
        self.assertIn(
            "- Model identity provenance: curated card URL mapping",
            report,
        )
        archived_card = parse_pdf_article(
            source,
            "https://assets.claude.com/f2986af8d052f26236f6251da62d16172cfabd6e.pdf",
            make_pdf("Archived model card evidence."),
        )
        self.assertEqual(archived_card.model_version, "Claude 3.0 Opus")
        self.assertEqual(archived_card.model_version_source, "card_url_alias")

    def test_date_provenance_prefers_full_date_in_url_and_marks_unknown_dates(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2025-08-14-monitoring/",
            """
            <html><head>
            <meta property="article:published_time" content="2026-02-03T10:00:00Z">
            </head><body><h1>Monitoring</h1><p>Research results.</p></body></html>
            """,
        )
        undated = parse_article(
            SOURCE,
            "https://example.org/blog/monitoring/",
            "<h1>Monitoring</h1><p>Research results.</p>",
        )
        self.assertEqual(article.published_at, "2025-08-14T00:00:00")
        self.assertEqual((article.date_source, article.date_quality), ("url", "medium"))
        self.assertIsNone(undated.published_at)
        self.assertEqual((undated.date_source, undated.date_quality), ("none", "none"))
        json_ld = parse_article(
            SOURCE,
            "https://example.org/blog/json-ld/",
            """
            <html><head><script type="application/ld+json">
            {"@type":"Article","datePublished":"2023-11-12"}
            </script></head><body><h1>Research</h1><p>Research results.</p></body></html>
            """,
        )
        visible_date = parse_article(
            SOURCE,
            "https://example.org/blog/visible-date/",
            "<h1>Research</h1><p>Published December 9th, 2026. Research results.</p>",
        )
        self.assertEqual((json_ld.date_source, json_ld.date_quality), ("jsonld", "high"))
        self.assertEqual(json_ld.published_at, "2023-11-12T00:00:00")
        self.assertEqual((visible_date.date_source, visible_date.date_quality), ("page_text", "medium"))
        self.assertEqual(visible_date.published_at, "2026-12-09T00:00:00")

    def test_listing_metadata_supplies_date_fallback_and_is_persisted(self) -> None:
        listing_html = """
        <article><a href="/blog/2026/listing-date/">
          <h2>Monitor evaluation</h2>
          <p>Researchers evaluate human oversight in agent settings.</p>
          <p>Published December 9th, 2026</p>
        </a></article>
        """
        pages = {
            "https://example.org/blog/": listing_html,
            "https://example.org/blog/2026/listing-date/": (
                "<h1>Monitor evaluation</h1>"
                "<p>Researchers evaluate human oversight in agent settings.</p>"
            ),
        }

        def fetch_page(url: str, host: str) -> str:
            self.assertEqual(host, SOURCE["host"])
            return pages[url]

        scan = scan_source(
            SOURCE,
            TAXONOMY,
            fetcher=fetch_page,
        )
        article, _ = scan.records[0]
        self.assertEqual(article.published_at, "2026-12-09T00:00:00")
        self.assertEqual(
            (article.date_source, article.date_quality),
            ("listing_page", "medium"),
        )
        self.assertEqual(article.listing_date_text, "December 9th, 2026")
        self.assertIn(
            "Researchers evaluate human oversight", article.listing_text or ""
        )

        with tempfile.TemporaryDirectory() as directory:
            with connect(Path(directory) / "state.db") as connection:
                save_records(connection, scan.records, "1.0.0")
                stored = connection.execute(
                    """
                    SELECT published_at, date_source, date_quality, listing_text,
                           listing_date_text, listing_published_at
                    FROM articles WHERE url = ?
                    """,
                    (article.url,),
                ).fetchone()
        self.assertEqual(stored[0:3], ("2026-12-09T00:00:00", "listing_page", "medium"))
        self.assertIn("Researchers evaluate human oversight", stored[3])
        self.assertEqual(stored[4:], ("December 9th, 2026", "2026-12-09T00:00:00"))

    def test_listing_date_parser_keeps_month_precision_without_fabricating_a_day(self) -> None:
        links = discover_article_links(
            SOURCE,
            '<a href="/blog/2026/research/">Aug 2026 Research summary</a>',
        )
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0].listing_date_text, "Aug 2026")
        self.assertIsNone(links[0].published_at)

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

    def test_scanner_detects_pdf_content_after_an_approved_redirect(self) -> None:
        listing = '<a href="/blog/2026/redirected-card/">System card</a>'

        def fake_fetch(url: str, host: str) -> str | bytes:
            self.assertEqual(host, "example.org")
            if url == SOURCE["listing_url"]:
                return listing
            return make_pdf("Human oversight is evaluated.")

        scan = scan_source(SOURCE, TAXONOMY, fetcher=fake_fetch)
        article, candidates = scan.records[0]
        self.assertEqual(article.url, "https://example.org/blog/2026/redirected-card/")
        self.assertIn("[Page 1]", article.text)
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

    def test_html_fetch_accepts_pdf_mime_at_a_non_pdf_url(self) -> None:
        pdf_content = make_pdf("Human oversight is evaluated.")
        response = Mock()
        response.geturl.return_value = "https://example.org/document/system-card"
        response.headers.get_content_type.return_value = "application/pdf"
        response.read.return_value = pdf_content

        with (
            patch("ai_safety_map.ingest._robots_for_host") as robots_for_host,
            patch(
                "ai_safety_map.ingest._open_with_retries",
                return_value=nullcontext(response),
            ),
        ):
            robots_for_host.return_value.can_fetch.return_value = True
            fetched = fetch_html(
                "https://example.org/document/system-card",
                "example.org",
            )

        self.assertEqual(fetched, pdf_content)

    def test_html_fetch_keeps_a_bounded_response_size(self) -> None:
        response = Mock()
        response.geturl.return_value = "https://example.org/document/report"
        response.headers.get_content_type.return_value = "text/html"
        response.read.side_effect = lambda requested: b"x" * requested

        with (
            patch("ai_safety_map.ingest._robots_for_host") as robots_for_host,
            patch(
                "ai_safety_map.ingest._open_with_retries",
                return_value=nullcontext(response),
            ),
        ):
            robots_for_host.return_value.can_fetch.return_value = True
            with self.assertRaisesRegex(ValueError, "Page exceeds"):
                fetch_html(
                    "https://example.org/document/report",
                    "example.org",
                )

        self.assertEqual(response.read.call_args.args[0], MAX_PAGE_BYTES + 1)

    def test_source_configuration_validation_is_strict_and_non_mutating(self) -> None:
        validated = validate_sources([SOURCE])
        self.assertEqual(validated[0]["id"], SOURCE["id"])
        self.assertNotIn("allowed_hosts", SOURCE)
        with self.assertRaisesRegex(ValueError, "Duplicate source id"):
            validate_sources([SOURCE, SOURCE])
        with self.assertRaisesRegex(ValueError, "listing URL host"):
            validate_sources([{**SOURCE, "host": "other.example.org"}])
        with self.assertRaisesRegex(ValueError, "regular expression"):
            validate_sources([{**SOURCE, "path_pattern": "["}])
        with self.assertRaisesRegex(ValueError, "max_articles"):
            validate_sources([{**SOURCE, "max_articles": True}])

    def test_http_fetch_retries_transient_errors_but_not_not_found(self) -> None:
        retry_headers = Message()
        retry_headers["Retry-After"] = "0"
        temporary_error = HTTPError(
            "https://example.org/",
            503,
            "Unavailable",
            retry_headers,
            BytesIO(),
        )
        response = object()
        with (
            patch("ai_safety_map.ingest._wait_for_host"),
            patch("ai_safety_map.ingest.time.sleep") as sleep,
            patch(
                "ai_safety_map.ingest.urlopen",
                side_effect=[temporary_error, response],
            ) as open_url,
        ):
            result = _open_with_retries(
                Request("https://example.org/"),
                timeout=20,
                host="example.org",
            )
        self.assertIs(result, response)
        self.assertEqual(open_url.call_count, 2)
        sleep.assert_called_once_with(0)

        missing_error = HTTPError(
            "https://example.org/missing",
            404,
            "Not Found",
            Message(),
            BytesIO(),
        )
        with (
            patch("ai_safety_map.ingest._wait_for_host"),
            patch("ai_safety_map.ingest.urlopen", side_effect=missing_error) as open_url,
        ):
            with self.assertRaises(HTTPError):
                _open_with_retries(
                    Request("https://example.org/missing"),
                    timeout=20,
                    host="example.org",
                )
        open_url.assert_called_once()

    def test_source_redirects_only_follow_approved_hosts_after_robots_check(self) -> None:
        allowed_hosts = {
            "www.anthropic.com",
            "anthropic.com",
            "assets.claude.com",
        }
        handler = _SourceRedirectHandler(allowed_hosts)
        request = Request("https://www.anthropic.com/system-cards")
        with (
            patch("ai_safety_map.ingest._wait_for_host"),
            patch("ai_safety_map.ingest._robots_for_host") as robots_for_host,
        ):
            robots_for_host.return_value.can_fetch.return_value = True
            asset_redirect = handler.redirect_request(
                request,
                BytesIO(),
                302,
                "Found",
                Message(),
                "https://assets.claude.com/card.pdf",
            )
            site_redirect = handler.redirect_request(
                request,
                BytesIO(),
                302,
                "Found",
                Message(),
                "https://anthropic.com/responsible-scaling-policy",
            )
        self.assertEqual(asset_redirect.full_url, "https://assets.claude.com/card.pdf")
        self.assertEqual(
            site_redirect.full_url,
            "https://anthropic.com/responsible-scaling-policy",
        )
        self.assertEqual(robots_for_host.call_count, 2)

        with (
            patch("ai_safety_map.ingest._wait_for_host"),
            patch("ai_safety_map.ingest._robots_for_host") as robots_for_host,
        ):
            robots_for_host.return_value.can_fetch.return_value = False
            with self.assertRaisesRegex(RuntimeError, "Robots policy disallows"):
                handler.redirect_request(
                    request,
                    BytesIO(),
                    302,
                    "Found",
                    Message(),
                    "https://assets.claude.com/card.pdf",
                )
            with self.assertRaisesRegex(RuntimeError, "outside its configured hosts"):
                handler.redirect_request(
                    request,
                    BytesIO(),
                    302,
                    "Found",
                    Message(),
                    "https://untrusted.example/card.pdf",
                )

    def test_source_health_records_failures_and_recovers(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_source_metadata(connection, SOURCE)
                record_source_attempt(connection, SOURCE["id"])
                record_source_failure(connection, SOURCE["id"], "temporary timeout")
                failed = list_source_health(connection)[0]
                failure_report = render_report(connection)
                record_source_attempt(connection, SOURCE["id"])
                record_source_success(connection, SOURCE["id"])
                recovered = list_source_health(connection)[0]
                failure_run = connection.execute(
                    "SELECT status, error FROM scan_runs WHERE source_id = ?",
                    (SOURCE["id"],),
                ).fetchone()
            self.assertEqual(failed[2], "failed")
            self.assertEqual(failed[5], 1)
            self.assertEqual(failed[6], "temporary timeout")
            self.assertIn("FAILED - temporary timeout", failure_report)
            self.assertEqual(recovered[2], "healthy")
            self.assertEqual(recovered[5], 0)
            self.assertIsNone(recovered[6])
            self.assertEqual(failure_run, ("failed", "temporary timeout"))

    def test_health_fails_when_expected_document_coverage_is_below_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            database = root / "state.db"
            manifest = root / "expected-documents.json"
            manifest.write_text(
                json.dumps(
                    {
                        "minimum_coverage": 0.95,
                        "sources": [
                            {
                                "source_id": SOURCE["id"],
                                "expected_urls": [
                                    "https://example.org/blog/2026/expected/"
                                ],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with connect(database) as connection:
                save_source_metadata(connection, SOURCE)
                record_source_success(connection, SOURCE["id"])
            with patch(
                "sys.argv",
                [
                    "ai-safety-map",
                    "health",
                    "--database",
                    str(database),
                    "--coverage-manifest",
                    str(manifest),
                ],
            ):
                self.assertEqual(main(), 1)

    def test_scan_records_source_failure_and_continues_to_later_sources(self) -> None:
        second_source = {**SOURCE, "id": "second-example", "name": "Second Example"}
        article = parse_article(
            second_source,
            "https://example.org/blog/2026/second/",
            "<h1>Second source</h1><p>Human oversight is measured.</p>",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            sources_path = root / "sources.json"
            taxonomy_path = root / "taxonomy.json"
            database = root / "state.db"
            sources_path.write_text(
                json.dumps([SOURCE, second_source]),
                encoding="utf-8",
            )
            taxonomy_path.write_text(
                json.dumps({"version": "1.0.0", "topics": TAXONOMY}),
                encoding="utf-8",
            )
            with (
                patch(
                    "sys.argv",
                    [
                        "ai-safety-map",
                        "scan",
                        "--database",
                        str(database),
                        "--sources",
                        str(sources_path),
                        "--taxonomy",
                        str(taxonomy_path),
                    ],
                ),
                patch(
                    "ai_safety_map.cli.scan_source",
                    side_effect=[
                        RuntimeError("first source unavailable"),
                        SourceScan([(article, [])], complete_index=True),
                    ],
                ),
            ):
                self.assertEqual(main(), 1)
            with connect(database) as connection:
                health = {row[0]: row[2] for row in list_source_health(connection)}
                checkpoints = {
                    row[0]
                    for row in connection.execute(
                        "SELECT source_id FROM source_checkpoints"
                    )
                }
            self.assertEqual(
                health,
                {"example": "failed", "second-example": "healthy"},
            )
            self.assertEqual(checkpoints, {"second-example"})

    def test_scan_queues_only_new_evidence_above_its_high_water_mark(self) -> None:
        topic = {
            "id": "oversight",
            "category": "Oversight",
            "pillar": "control",
            "description": "Human oversight and monitoring.",
            "keywords": ["human oversight", "monitoring"],
        }
        taxonomy = [topic]
        old_article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/old-evaluation/",
            "<h1>Old evaluation</h1><p>In our evaluation, the model completed 3 of 10 tasks.</p>",
        )
        new_article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/new-evaluation/",
            """
            <h1>Monitoring evaluation</h1>
            <p>Human oversight was assessed. In our evaluation, the model completed 4 of 10 tasks.</p>
            """,
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            sources_path = root / "sources.json"
            taxonomy_path = root / "taxonomy.json"
            database = root / "state.db"
            sources_path.write_text(json.dumps([SOURCE]), encoding="utf-8")
            taxonomy_path.write_text(
                json.dumps({"version": "1.0.0", "topics": taxonomy}),
                encoding="utf-8",
            )
            with connect(database) as connection:
                save_taxonomy(connection, "1.0.0", taxonomy)
                save_records(connection, [(old_article, [])], "1.0.0")
                old_candidates = extract_statements(old_article, "1.0.0")
                self.assertTrue(old_candidates)
                save_statement_candidates(connection, old_article, old_candidates)
                high_water_mark = connection.execute(
                    "SELECT MAX(id) FROM evidence_statements"
                ).fetchone()[0]

            with (
                patch(
                    "sys.argv",
                    [
                        "ai-safety-map",
                        "scan",
                        "--database",
                        str(database),
                        "--sources",
                        str(sources_path),
                        "--taxonomy",
                        str(taxonomy_path),
                    ],
                ),
                patch(
                    "ai_safety_map.cli.scan_source",
                    return_value=SourceScan(
                        [
                            (
                                new_article,
                                find_topic_candidates(new_article.text, taxonomy),
                            )
                        ],
                        complete_index=True,
                    ),
                ),
            ):
                self.assertEqual(main(), 0)

            with connect(database) as connection:
                queued_ids = [
                    row[0]
                    for row in connection.execute(
                        "SELECT evidence_statement_id FROM observation_score_queue"
                    )
                ]
                new_id = connection.execute(
                    "SELECT id FROM evidence_statements WHERE article_url = ?",
                    (new_article.url,),
                ).fetchone()[0]
            self.assertGreater(new_id, high_water_mark)
            self.assertEqual(queued_ids, [new_id])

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

    def test_undated_articles_use_explicit_bucket_not_retrieval_year(self) -> None:
        dated = parse_article(
            SOURCE,
            "https://example.org/blog/2024-05-06-monitoring/",
            "<h1>Monitoring</h1><p>Human oversight.</p>",
        )
        undated = parse_article(
            SOURCE,
            "https://example.org/blog/no-date/",
            "<h1>Monitoring</h1><p>Human oversight.</p>",
        )
        candidates = find_topic_candidates("Human oversight", TAXONOMY)
        with tempfile.TemporaryDirectory() as temporary_directory:
            database = Path(temporary_directory) / "state.db"
            with connect(database) as connection:
                save_taxonomy(connection, "1.0.0", TAXONOMY)
                save_records(
                    connection,
                    [(dated, candidates), (undated, candidates)],
                    "1.0.0",
                )
                analysis = temporal_topic_analysis(connection)
                monthly = publication_analysis(connection)["monthly"]
                dated_filter = publication_analysis(
                    connection,
                    ReportFilters(since="2024-01-01"),
                )["monthly"]
                report = render_report(connection)
            self.assertEqual(analysis["years"], ["2024", "undated"])
            self.assertIn(("undated", "frontier_claim", 1), monthly)
            self.assertEqual(dated_filter, [("2024-05", "frontier_claim", 1)])
            self.assertIn("Published: date unknown", report)
            self.assertIn("Date provenance: none (none quality)", report)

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
                    SELECT review_status, taxonomy_version, review_summary, reviewed_by,
                           reviewed_hash
                    FROM topic_candidates WHERE article_url = ? AND topic_id = 'oversight'
                    """,
                    (article.url,),
                ).fetchone()
                report = render_report(connection)
                queue = list_reviews(connection)
            self.assertEqual(
                review,
                (
                    "accepted",
                    "1.0.0",
                    "The article evaluates human oversight.",
                    "reviewer-1",
                    article.content_hash,
                ),
            )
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

    def test_topic_review_becomes_stale_when_source_content_changes(self) -> None:
        original = parse_article(
            SOURCE,
            "https://example.org/blog/2026/monitoring/",
            "<h1>Monitoring</h1><p>Human oversight is measured.</p>",
        )
        original_candidates = find_topic_candidates(original.text, TAXONOMY)
        changed = parse_article(
            SOURCE,
            original.url,
            "<h1>Monitoring</h1><p>Human oversight is evaluated differently.</p>",
        )
        changed_candidates = find_topic_candidates(changed.text, TAXONOMY)
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(connection, [(original, original_candidates)], "1.0.0")
                apply_review(
                    connection,
                    article_url=original.url,
                    topic_id="oversight",
                    decision="accept",
                    reviewer="reviewer-4",
                    summary="The original version reports a measurement.",
                    excerpt=None,
                    taxonomy=TAXONOMY,
                    taxonomy_version="1.0.0",
                )
                save_records(connection, [(changed, changed_candidates)], "1.0.1")
                stale_reviews = list_reviews(
                    connection,
                    status="accepted",
                    include_stale=True,
                )
                current_reviews = list_reviews(connection, status="accepted")
                report = render_report(connection)
            self.assertEqual(len(stale_reviews), 1)
            self.assertEqual(stale_reviews[0][9], "accepted")
            self.assertFalse(stale_reviews[0][15])
            self.assertEqual(current_reviews, [])
            self.assertNotIn("The original version reports a measurement.", report)

    def test_normalized_source_taxonomy_assessment_and_review_history(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/monitoring/",
            "<h1>Monitoring</h1><p>Human oversight is measured.</p>",
        )
        candidates = find_topic_candidates(article.text, TAXONOMY)
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_source_metadata(connection, SOURCE)
                save_taxonomy(connection, "1.0.0", TAXONOMY, "2026-01-01")
                save_records(connection, [(article, candidates)], "1.0.0")
                apply_review(
                    connection,
                    article_url=article.url,
                    topic_id="oversight",
                    decision="accept",
                    reviewer="reviewer-1",
                    summary="The source evaluates oversight.",
                    excerpt=None,
                    taxonomy=TAXONOMY,
                    taxonomy_version="1.0.0",
                    confidence=0.8,
                )
                normalized = connection.execute(
                    """
                    SELECT s.name, tv.effective_date, ta.review_status, ta.reviewer,
                           ta.confidence, ta.reviewed_hash
                    FROM sources AS s
                    JOIN taxonomy_versions AS tv ON tv.version = '1.0.0'
                    JOIN topic_assessments AS ta ON ta.taxonomy_version = tv.version
                    WHERE s.id = ?
                    """,
                    (SOURCE["id"],),
                ).fetchone()
                event_count = connection.execute(
                    "SELECT COUNT(*) FROM review_events WHERE subject_type = 'topic'"
                ).fetchone()[0]
            self.assertEqual(
                normalized,
                (
                    "Example Lab",
                    "2026-01-01",
                    "accepted",
                    "reviewer-1",
                    0.8,
                    article.content_hash,
                ),
            )
            self.assertEqual(event_count, 1)

    def test_reviewed_relationship_and_lineage_preserve_original_rationale(self) -> None:
        first = parse_article(
            SOURCE,
            "https://example.org/blog/2026/first/",
            "<h1>First</h1><p>In our evaluation, the model completed 4 of 10 tasks under human oversight.</p>",
        )
        second = parse_article(
            SOURCE,
            "https://example.org/blog/2026/second/",
            "<h1>Second</h1><p>In our evaluation, the model completed 5 of 10 tasks using mechanistic interpretability analysis.</p>",
        )
        first_candidates = extract_statements(first, "1.0.0")
        second_candidates = extract_statements(second, "1.0.0")
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(
                    connection,
                    [
                        (first, find_topic_candidates(first.text, TAXONOMY)),
                        (second, find_topic_candidates(second.text, TAXONOMY)),
                    ],
                    "1.0.0",
                )
                save_statement_candidates(connection, first, first_candidates)
                save_statement_candidates(connection, second, second_candidates)
                statement_ids = [
                    row[0]
                    for row in connection.execute(
                        "SELECT id FROM evidence_statements ORDER BY article_url"
                    )
                ]
                for statement_id in statement_ids:
                    apply_evidence_review(
                        connection,
                        statement_id=statement_id,
                        decision="accept",
                        reviewer="reviewer-2",
                        summary="The source reports a measured result.",
                    )
                apply_review(
                    connection,
                    article_url=first.url,
                    topic_id="oversight",
                    decision="accept",
                    reviewer="reviewer-2",
                    summary="The report evaluates human oversight.",
                    excerpt=None,
                    taxonomy=TAXONOMY,
                    taxonomy_version="1.0.0",
                    evidence_statement_id=statement_ids[0],
                )
                apply_review(
                    connection,
                    article_url=second.url,
                    topic_id="interpretability",
                    decision="accept",
                    reviewer="reviewer-2",
                    summary="The report analyzes mechanistic interpretability.",
                    excerpt=None,
                    taxonomy=TAXONOMY,
                    taxonomy_version="1.0.0",
                    evidence_statement_id=statement_ids[1],
                )
                relationship_id = create_relationship(
                    connection,
                    source_statement_id=statement_ids[0],
                    target_statement_id=statement_ids[1],
                    relationship_type="compares",
                    source_span="The two evaluation results.",
                    explanation="These documents report comparable evaluations.",
                    submitted_by="submitter",
                )
                review_relationship(
                    connection,
                    relationship_id=relationship_id,
                    decision="accept",
                    reviewer="reviewer-2",
                    summary="The sources use comparable task counts.",
                    confidence=0.9,
                )
                temporal_map = temporal_topic_analysis(connection)
                self.assertEqual(len(temporal_map["accepted_links"]), 1)
                self.assertEqual(
                    temporal_map["accepted_links"][0][1:4],
                    ("oversight", "interpretability", "compares"),
                )
                relationship_map = render_topic_network_svg(
                    temporal_map,
                    temporal_map["accepted_links"][0][0],
                )
                self.assertIn("Accepted compares relationship", relationship_map)
                self.assertIn('marker-end="url(#arrow)"', relationship_map)
                first_release = create_model_release(
                    connection,
                    organization="Example",
                    model_name="Model",
                    version_label="v1",
                    release_date="2026-01-01",
                    source_statement_id=statement_ids[0],
                    submitted_by="submitter",
                )
                second_release = create_model_release(
                    connection,
                    organization="Example",
                    model_name="Model",
                    version_label="v2",
                    release_date="2026-02-01",
                    source_statement_id=statement_ids[1],
                    submitted_by="submitter",
                )
                lineage_id = create_model_lineage(
                    connection,
                    predecessor_release_id=first_release,
                    successor_release_id=second_release,
                    source_statement_id=statement_ids[1],
                    relation_type="succeeds",
                    rationale="The release notes identify v2 as the successor.",
                    submitted_by="submitter",
                )
                review_model_lineage(
                    connection,
                    lineage_id=lineage_id,
                    decision="accept",
                    reviewer="reviewer-2",
                    summary="The cited release notes support the sequence.",
                    confidence=0.85,
                )
                relationship = connection.execute(
                    """
                    SELECT review_status, explanation, review_summary, confidence
                    FROM evidence_relationships WHERE id = ?
                    """,
                    (relationship_id,),
                ).fetchone()
                lineage = connection.execute(
                    """
                    SELECT review_status, rationale, review_summary, confidence
                    FROM model_lineage WHERE id = ?
                    """,
                    (lineage_id,),
                ).fetchone()
                report = render_report(connection)
            self.assertEqual(
                relationship,
                (
                    "accepted",
                    "These documents report comparable evaluations.",
                    "The sources use comparable task counts.",
                    0.9,
                ),
            )
            self.assertEqual(
                lineage,
                (
                    "accepted",
                    "The release notes identify v2 as the successor.",
                    "The cited release notes support the sequence.",
                    0.85,
                ),
            )
            self.assertIn("Reviewed relationships", report)
            self.assertIn("The sources use comparable task counts.", report)
            self.assertIn("Reviewed model lineage", report)
            self.assertIn("The cited release notes support the sequence.", report)

    def test_model_release_date_and_successor_order_are_validated(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/release/",
            "<h1>Release</h1><p>We report the release evaluation.</p>",
        )
        candidates = extract_statements(article, "1.0.0")
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_records(connection, [(article, [])], "1.0.0")
                save_statement_candidates(connection, article, candidates)
                statement_id = connection.execute(
                    "SELECT id FROM evidence_statements LIMIT 1"
                ).fetchone()[0]
                apply_evidence_review(
                    connection,
                    statement_id=statement_id,
                    decision="accept",
                    reviewer="reviewer-3",
                    summary="The source describes a release.",
                )
                with self.assertRaisesRegex(ValueError, "Invalid model release date"):
                    create_model_release(
                        connection,
                        organization="Example",
                        model_name="Model",
                        version_label="invalid-date",
                        release_date="2026-02-30",
                        source_statement_id=statement_id,
                        submitted_by="submitter",
                    )
                later = create_model_release(
                    connection,
                    organization="Example",
                    model_name="Model",
                    version_label="later",
                    release_date="2026-02-01",
                    source_statement_id=statement_id,
                    submitted_by="submitter",
                )
                earlier = create_model_release(
                    connection,
                    organization="Example",
                    model_name="Model",
                    version_label="earlier",
                    release_date="2026-01-01",
                    source_statement_id=statement_id,
                    submitted_by="submitter",
                )
                with self.assertRaisesRegex(ValueError, "cannot predate"):
                    create_model_lineage(
                        connection,
                        predecessor_release_id=later,
                        successor_release_id=earlier,
                        source_statement_id=statement_id,
                        relation_type="succeeds",
                        rationale="Invalid chronology.",
                        submitted_by="submitter",
                    )

    def test_analysis_filters_attention_and_writes_a_monthly_chart(self) -> None:
        independent_source = {
            **SOURCE,
            "id": "independent-example",
            "name": "Independent Example",
            "organization": "Independent Example",
            "evidence_stream": "independent_observation",
        }
        first = parse_article(
            SOURCE,
            "https://example.org/blog/2026/first/",
            """
            <html><head><meta property="article:published_time"
            content="2026-01-15T00:00:00Z"></head>
            <body><h1>First report</h1><p>Human oversight is measured.</p></body></html>
            """,
        )
        second = parse_article(
            independent_source,
            "https://example.org/blog/2026/second/",
            """
            <html><head><meta property="article:published_time"
            content="2026-02-15T00:00:00Z"></head>
            <body><h1>Second report</h1><p>Mechanistic interpretability study.</p></body></html>
            """,
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "state.db"
            output = Path(temp_dir) / "reports" / "filtered.md"
            filters = ReportFilters(
                topic="oversight",
                evidence_stream="frontier_claim",
                source="example",
                model="Example-v1",
                since="2026-01-01",
                until="2026-01-31",
            )
            with connect(database) as connection:
                save_source_metadata(connection, SOURCE)
                save_source_metadata(connection, independent_source)
                save_taxonomy(connection, "1.0.0", TAXONOMY)
                save_records(
                    connection,
                    [
                        (first, find_topic_candidates(first.text, TAXONOMY)),
                        (second, find_topic_candidates(second.text, TAXONOMY)),
                    ],
                    "1.0.0",
                )
                connection.execute(
                    "UPDATE articles SET model_version = ? WHERE url = ?",
                    ("Example-v1", first.url),
                )
                analysis = publication_analysis(connection, filters)
                report = render_report(connection, filters, "filtered.svg")
                baseline_report = render_report(
                    connection,
                    filters,
                    coverage_manifest=CoverageManifest(
                        0.95,
                        (DocumentExpectation("example", expected_count=1),),
                    ),
                    provisional_baseline=True,
                )
                write_report(connection, output, filters)
            self.assertEqual(analysis["monthly"], [("2026-01", "frontier_claim", 1)])
            self.assertEqual(analysis["sources"], [("example", "Example Lab", 1)])
            self.assertIn("topic: `oversight`", report)
            self.assertIn("First report", report)
            self.assertNotIn("Second report", report)
            self.assertIn("Provisional machine baseline", baseline_report)
            self.assertIn("1/1 (100.0%; PASS; minimum 95%)", baseline_report)
            self.assertNotIn("Second report", baseline_report)
            self.assertLess(
                baseline_report.index("## Key findings"),
                baseline_report.index("## New documents and takeaways"),
            )
            self.assertLess(
                baseline_report.index("## New documents and takeaways"),
                baseline_report.index("## Coverage, extraction, and audit quality"),
            )
            self.assertLess(
                baseline_report.index("## Coverage, extraction, and audit quality"),
                baseline_report.index("## Source health"),
            )
            self.assertIn("not a measure of risk", report)
            self.assertLess(
                report.index("## Safety-topic map over time"),
                report.index("## Publication attention"),
            )
            self.assertTrue(output.with_suffix(".svg").exists())
            self.assertIn("<svg", output.with_suffix(".svg").read_text(encoding="utf-8"))
            self.assertIn("filtered.svg", output.read_text(encoding="utf-8"))
            timeline = output.with_name("filtered-topics.svg")
            yearly_map = output.with_name("filtered-map-2026.svg")
            self.assertTrue(timeline.exists())
            self.assertTrue(yearly_map.exists())
            self.assertIn("AI safety problem map", yearly_map.read_text(encoding="utf-8"))
            self.assertIn("Annual publication attention by safety topic", timeline.read_text(encoding="utf-8"))
            self.assertIn("Safety-topic map over time", output.read_text(encoding="utf-8"))
            with patch(
                "sys.argv",
                [
                    "ai-safety-map",
                    "report",
                    "--database",
                    str(database),
                    "--output",
                    str(output),
                    "--topic",
                    "oversight",
                ],
            ):
                self.assertEqual(main(), 0)
            dated_output = output.with_name(f"{date.today().isoformat()}.md")
            self.assertTrue(dated_output.exists())
            self.assertTrue(dated_output.with_suffix(".svg").exists())

    def test_temporal_topic_analysis_keeps_all_topics_and_separates_streams(self) -> None:
        independent_source = {**SOURCE, "id": "independent", "evidence_stream": "independent_observation"}
        first = parse_article(
            SOURCE,
            "https://example.org/blog/2024/first/",
            '<html><head><meta property="article:published_time" content="2024-06-01"></head>'
            "<body><h1>First</h1><p>Human oversight and mechanistic interpretability.</p></body></html>",
        )
        second = parse_article(
            independent_source,
            "https://example.org/blog/2025/second/",
            '<html><head><meta property="article:published_time" content="2025-06-01"></head>'
            "<body><h1>Second</h1><p>Human oversight and mechanistic interpretability.</p></body></html>",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_taxonomy(connection, "1.0.0", TAXONOMY)
                save_records(
                    connection,
                    [
                        (first, find_topic_candidates(first.text, TAXONOMY)),
                        (second, find_topic_candidates(second.text, TAXONOMY)),
                    ],
                    "1.0.0",
                )
                analysis = temporal_topic_analysis(connection)
                timeline = render_topic_timeline_svg(analysis)
                old_map = render_topic_network_svg(analysis, "2024")
                new_map = render_topic_network_svg(analysis, "2025")
                report = render_report(
                    connection,
                    temporal_analysis=analysis,
                )
            self.assertEqual(analysis["years"], ["2024", "2025"])
            self.assertEqual(len(analysis["topics"]), len(TAXONOMY))
            self.assertIn(("2024", "oversight", "frontier_claim", 1), analysis["activity"])
            self.assertIn(("2025", "oversight", "independent_observation", 1), analysis["activity"])
            edge = next(row for row in analysis["co_mentions"] if row[0] == "2024")
            self.assertEqual(edge[:4], ("2024", "interpretability", "oversight", 1))
            self.assertEqual(
                json.loads(edge[4]),
                ["https://example.org/blog/2024/first/"],
            )
            self.assertIn("dashed", old_map)
            self.assertIn("cross-pillar links in 2+ publications", old_map)
            self.assertIn("interpretability", timeline)
            self.assertIn("2024", old_map)
            self.assertIn("2025", new_map)
            self.assertIn("width=\"1200\"", old_map)
            self.assertNotIn("Candidate co-mention in 1 publication(s)", old_map)
            self.assertIn("Alignment/control cross-pillar candidate links", report)
            self.assertIn(
                "[1](<https://example.org/blog/2024/first/>)",
                report,
            )

            repeated_analysis = dict(analysis)
            repeated_analysis["co_mentions"] = [
                (*edge[:3], 2, edge[4]),
                *[row for row in analysis["co_mentions"] if row[0] != "2024"],
            ]
            repeated_map = render_topic_network_svg(repeated_analysis, "2024")
            self.assertIn(
                "Candidate co-mention in 2 publication(s)",
                repeated_map,
            )
            self.assertIn("https://example.org/blog/2024/first/", repeated_map)

    def test_urgency_assessments_require_current_citations_and_retain_history(self) -> None:
        article = parse_article(
            SOURCE,
            "https://example.org/blog/2026/evaluation/",
            "<h1>Evaluation</h1><p>In our evaluation, the model completed 4 of 10 tasks.</p>",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            with connect(Path(temp_dir) / "state.db") as connection:
                save_taxonomy(connection, "1.0.0", TAXONOMY)
                save_records(connection, [(article, [])], "1.0.0")
                candidates = extract_statements(article, "1.0.0")
                save_statement_candidates(connection, article, candidates)
                statement_id = connection.execute(
                    "SELECT id FROM evidence_statements LIMIT 1"
                ).fetchone()[0]
                with self.assertRaisesRegex(ValueError, "accepted, current"):
                    create_urgency_assessment(
                        connection,
                        topic_id="oversight",
                        taxonomy_version="1.0.0",
                        period_start="2026-01-01",
                        period_end="2026-03-31",
                        urgency_score=4,
                        confidence=0.7,
                        rationale="A review rationale.",
                        uncertainty="The evaluation is small.",
                        reviewer="reviewer-5",
                        evidence_statement_ids=[statement_id],
                    )
                apply_evidence_review(
                    connection,
                    statement_id=statement_id,
                    decision="accept",
                    reviewer="reviewer-5",
                    summary="The source reports a measured result.",
                )
                first_id = create_urgency_assessment(
                    connection,
                    topic_id="oversight",
                    taxonomy_version="1.0.0",
                    period_start="2026-01-01",
                    period_end="2026-03-31",
                    urgency_score=4,
                    confidence=0.7,
                    rationale="The evaluation has meaningful limitations.",
                    uncertainty="The sample is small and not independently replicated.",
                    reviewer="reviewer-5",
                    evidence_statement_ids=[statement_id],
                )
                second_id = create_urgency_assessment(
                    connection,
                    topic_id="oversight",
                    taxonomy_version="1.0.0",
                    period_start="2026-01-01",
                    period_end="2026-03-31",
                    urgency_score=3,
                    confidence=0.8,
                    rationale="A revised review narrows the concern.",
                    uncertainty="Long-term effects remain unknown.",
                    reviewer="reviewer-6",
                    evidence_statement_ids=[statement_id],
                )
                judge_id = create_urgency_assessment(
                    connection,
                    topic_id="oversight",
                    taxonomy_version="1.0.0",
                    period_start="2026-01-01",
                    period_end="2026-03-31",
                    urgency_score=5,
                    confidence=0.65,
                    rationale="Independent judge assessment.",
                    uncertainty="The judge only saw a compact reviewed excerpt.",
                    reviewer="external-judge-1",
                    evidence_statement_ids=[statement_id],
                    progress_status="partially_resolved",
                    assessor_type="llm",
                    judge_provider="independent-lab",
                    judge_model="safety-judge-v1",
                )
                assessment_state = dict(
                    connection.execute(
                        "SELECT id, is_current FROM topic_urgency_assessments"
                    ).fetchall()
                )
                current = list_urgency_assessments(
                    connection,
                    ReportFilters(topic="oversight", since="2026-02-01"),
                )
                report = render_report(connection)
                changed_article = parse_article(
                    SOURCE,
                    article.url,
                    "<h1>Evaluation</h1><p>In our evaluation, the model completed 5 of 10 tasks.</p>",
                )
                save_records(connection, [(changed_article, [])], "1.0.0")
                save_statement_candidates(
                    connection,
                    changed_article,
                    extract_statements(changed_article, "1.0.0"),
                )
                stale_assessments = list_urgency_assessments(connection)
            self.assertEqual(assessment_state, {first_id: 0, second_id: 1, judge_id: 1})
            self.assertEqual(len(current), 2)
            self.assertEqual(current[0][6], 3)
            self.assertEqual(current[1][6], 5)
            self.assertEqual(current[1][12:16], (
            "partially_resolved",
            "llm",
            "independent-lab",
            "safety-judge-v1",
            ))
            self.assertIn("urgency 3/5", report)
            self.assertIn("LLM judge independent-lab/safety-judge-v1", report)
            self.assertIn("partially resolved", report)
            self.assertIn("Long-term effects remain unknown.", report)
            self.assertIn(article.url, report)
            self.assertEqual(stale_assessments, [])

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
                    'frontier_claim', 'Title', '2025-02-01', 'Summary',
                    '2026-01-01', '2026-01-01'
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
                    SELECT canonical_url, publisher, document_type, content_hash, last_change,
                           date_source, date_quality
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
                (
                    "https://example.org/a",
                    "Example",
                    "article",
                    "",
                    "unknown",
                    "legacy",
                    "low",
                ),
            )
            self.assertEqual(candidate, ("0.1.0", None, 1))

    def test_versioned_taxonomy_and_reference_links_are_valid(self) -> None:
        version, topics = load_taxonomy(Path("data/taxonomy.json"))
        references = json.loads(Path("data/references.json").read_text(encoding="utf-8"))["references"]
        reference_ids = {reference["id"] for reference in references}
        topic_ids = {topic["id"] for topic in topics}
        self.assertEqual(version, "1.2.0")
        self.assertGreaterEqual(len(topics), 45)
        self.assertTrue(
            all(reference_id in reference_ids for topic in topics for reference_id in topic["reference_ids"])
        )
        image_map = Path("docs/taxonomy-image-map.md").read_text(encoding="utf-8")
        mapped_ids = [
            line.split("`")[1]
            for line in image_map.splitlines()
            if line.startswith("|") and "`" in line
        ]
        self.assertGreaterEqual(len(mapped_ids), 40)
        self.assertTrue(set(mapped_ids).issubset(topic_ids))

    def test_pilot_topics_match_core_phrases_and_persist_aliases(self) -> None:
        version, topics = load_taxonomy(Path("data/taxonomy.json"))
        probes = {
            "AI swarms are starting to pose indirect takeover risk": "swarm-misalignment",
            "Models colluded with untrusted monitors": "collusion",
            "Recent frontier models are reward hacking": "reward-hacking",
            "Chain-of-thought monitorability matters": "cot-monitorability",
            "The model showed sandbagging": "sandbagging",
            "Researchers study multi-agent systems": "multi-agent-dynamics",
        }
        for passage, expected_topic in probes.items():
            with self.subTest(passage=passage):
                matched = {
                    candidate["topic_id"]
                    for candidate in find_topic_candidates(passage, topics)
                }
                self.assertIn(expected_topic, matched)
        with tempfile.TemporaryDirectory() as temporary_directory:
            with connect(Path(temporary_directory) / "taxonomy.db") as connection:
                save_taxonomy(connection, version, topics, "2026-12-24")
                aliases = json.loads(
                    connection.execute(
                        """
                        SELECT aliases_json FROM taxonomy_topics
                        WHERE version = ? AND topic_id = 'multi-agent-dynamics'
                        """,
                        (version,),
                    ).fetchone()[0]
                )
        self.assertIn("multi-agent interactions", aliases)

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
