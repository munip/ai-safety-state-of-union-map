from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag, urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

from pypdf import PdfReader
from pypdf.errors import PdfReadError


MAX_PAGE_BYTES = 3_000_000
MAX_PDF_BYTES = 20_000_000
MAX_PDF_PAGES = 500
USER_AGENT = "AI-Safety-State-Map/0.1 (+https://github.com/munip/ai-safety-state-of-the-union-map)"
_ROBOTS_CACHE: dict[str, RobotFileParser] = {}
_LAST_REQUEST_AT: dict[str, float] = {}


@dataclass(frozen=True)
class Article:
    source_id: str
    source_name: str
    organization: str
    evidence_stream: str
    document_type: str
    url: str
    canonical_url: str
    title: str
    published_at: str | None
    updated_at: str | None
    model_version: str | None
    content_hash: str
    summary: str
    text: str
    retrieved_at: str


@dataclass(frozen=True)
class SourceScan:
    records: list[tuple[Article, list[dict[str, str | int]]]]
    complete_index: bool


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []
        self.title_parts: list[str] = []
        self.h1_parts: list[str] = []
        self.paragraphs: list[str] = []
        self.meta: dict[str, str] = {}
        self.canonical_link: str | None = None
        self._active: str | None = None
        self._parts: list[str] = []
        self._active_link: int | None = None
        self._link_parts: list[list[str]] = []
        self.next_page_links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key.lower(): value for key, value in attrs if value is not None}
        if tag == "a" and attributes.get("href"):
            self.links.append((attributes["href"], ""))
            self._link_parts.append([])
            self._active_link = len(self.links) - 1
            if "next" in (attributes.get("rel") or "").lower().split():
                self.next_page_links.append(attributes["href"])
        elif tag in {"title", "h1", "p"}:
            self._active = tag
            self._parts = []
        elif tag == "meta":
            key = (attributes.get("property") or attributes.get("name") or "").lower()
            value = attributes.get("content")
            if key and value:
                self.meta[key] = value.strip()
        elif tag == "link" and "canonical" in (attributes.get("rel") or "").lower().split():
            self.canonical_link = attributes.get("href")
        elif tag == "time" and attributes.get("datetime"):
            self.meta.setdefault("time:datetime", attributes["datetime"])

    def handle_data(self, data: str) -> None:
        if self._active:
            self._parts.append(data.strip())
        if self._active_link is not None:
            self._link_parts[self._active_link].append(data.strip())

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._active_link is not None:
            href, _ = self.links[self._active_link]
            label = " ".join(part for part in self._link_parts[self._active_link] if part)
            self.links[self._active_link] = (href, label)
            self._active_link = None
        elif tag == self._active and tag in {"title", "h1", "p"}:
            value = " ".join(part for part in self._parts if part).strip()
            if value:
                if tag == "title":
                    self.title_parts.append(value)
                elif tag == "h1":
                    self.h1_parts.append(value)
                else:
                    self.paragraphs.append(value)
            self._active = None


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def canonicalize(url: str) -> str:
    url = urldefrag(url).url
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname:
        raise ValueError(f"Only absolute HTTPS URLs are accepted: {url}")
    if parts.username or parts.password or parts.port not in (None, 443):
        raise ValueError(f"Credentials and non-standard ports are not accepted: {url}")
    path = re.sub(r"/{2,}", "/", parts.path or "/")
    return urlunsplit((parts.scheme, parts.hostname.lower(), path, parts.query, ""))


def robots_allows(robots_text: str, url: str) -> bool:
    parser = RobotFileParser()
    parser.parse(robots_text.splitlines())
    return parser.can_fetch(USER_AGENT, url)


def _wait_for_host(host: str) -> None:
    elapsed = time.monotonic() - _LAST_REQUEST_AT.get(host, 0)
    if elapsed < 1:
        time.sleep(1 - elapsed)
    _LAST_REQUEST_AT[host] = time.monotonic()


def _robots_for_host(host: str) -> RobotFileParser:
    if host in _ROBOTS_CACHE:
        return _ROBOTS_CACHE[host]
    robots_url = f"https://{host}/robots.txt"
    request = Request(robots_url, headers={"User-Agent": USER_AGENT})
    parser = RobotFileParser()
    try:
        _wait_for_host(host)
        with urlopen(request, timeout=20) as response:
            if urlsplit(response.geturl()).hostname != host:
                raise RuntimeError(f"Robots file redirected outside its configured host: {robots_url}")
            content = response.read(500_001)
            if len(content) > 500_000:
                raise RuntimeError(f"Robots file exceeds the 500000-byte limit: {robots_url}")
            charset = response.headers.get_content_charset() or "utf-8"
            parser.parse(content.decode(charset, errors="replace").splitlines())
    except HTTPError as error:
        if error.code != 404:
            raise RuntimeError(f"Could not read robots policy at {robots_url}: {error}") from error
        parser.parse([])
    except (URLError, TimeoutError) as error:
        raise RuntimeError(f"Could not read robots policy at {robots_url}: {error}") from error
    _ROBOTS_CACHE[host] = parser
    return parser


def fetch_html(url: str, expected_host: str) -> str:
    target = canonicalize(url)
    if urlsplit(target).hostname != expected_host:
        raise ValueError(f"URL host does not match configured source host: {target}")
    if not _robots_for_host(expected_host).can_fetch(USER_AGENT, target):
        raise RuntimeError(f"Robots policy disallows fetching {target}")
    request = Request(target, headers={"User-Agent": USER_AGENT, "Accept": "text/html"})
    try:
        _wait_for_host(expected_host)
        with urlopen(request, timeout=20) as response:
            final_url = canonicalize(response.geturl())
            if urlsplit(final_url).hostname != expected_host:
                raise ValueError(f"Source redirected outside its configured host: {final_url}")
            content_type = response.headers.get_content_type()
            if content_type not in {"text/html", "application/xhtml+xml"}:
                raise ValueError(f"Expected HTML from {target}, received {content_type}")
            content = response.read(MAX_PAGE_BYTES + 1)
            if len(content) > MAX_PAGE_BYTES:
                raise ValueError(f"Page exceeds the {MAX_PAGE_BYTES}-byte limit: {target}")
            charset = response.headers.get_content_charset() or "utf-8"
            return content.decode(charset, errors="replace")
    except (HTTPError, URLError, TimeoutError) as error:
        raise RuntimeError(f"Could not fetch {target}: {error}") from error


def fetch_pdf(url: str, expected_host: str) -> bytes:
    target = canonicalize(url)
    if urlsplit(target).hostname != expected_host:
        raise ValueError(f"URL host does not match configured source host: {target}")
    if not _robots_for_host(expected_host).can_fetch(USER_AGENT, target):
        raise RuntimeError(f"Robots policy disallows fetching {target}")
    request = Request(target, headers={"User-Agent": USER_AGENT, "Accept": "application/pdf"})
    try:
        _wait_for_host(expected_host)
        with urlopen(request, timeout=30) as response:
            final_url = canonicalize(response.geturl())
            if urlsplit(final_url).hostname != expected_host:
                raise ValueError(f"Source redirected outside its configured host: {final_url}")
            content_type = response.headers.get_content_type()
            if content_type != "application/pdf":
                raise ValueError(f"Expected PDF from {target}, received {content_type}")
            content = response.read(MAX_PDF_BYTES + 1)
            if len(content) > MAX_PDF_BYTES:
                raise ValueError(f"PDF exceeds the {MAX_PDF_BYTES}-byte limit: {target}")
            return content
    except (HTTPError, URLError, TimeoutError) as error:
        raise RuntimeError(f"Could not fetch {target}: {error}") from error


def discover_article_urls(
    source: dict[str, Any],
    listing_html: str,
    base_url: str | None = None,
) -> list[str]:
    parser = PageParser()
    parser.feed(listing_html)
    listing_url = canonicalize(base_url or source["listing_url"])
    patterns = source.get("path_patterns", [source.get("path_pattern", "")])
    compiled_patterns = [re.compile(pattern) for pattern in patterns if pattern]
    allowed_hosts = set(source.get("allowed_hosts", [source["host"]]))
    link_text_pattern = source.get("link_text_pattern")
    compiled_link_pattern = re.compile(link_text_pattern, re.IGNORECASE) if link_text_pattern else None
    urls: list[str] = []
    seen: set[str] = set()
    for href, label in parser.links:
        parts = urlsplit(urljoin(listing_url, href))
        if parts.scheme != "https" or parts.hostname not in allowed_hosts:
            continue
        if not any(pattern.fullmatch(parts.path) for pattern in compiled_patterns):
            continue
        if compiled_link_pattern and not compiled_link_pattern.search(label):
            continue
        absolute = canonicalize(urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, "")))
        if absolute not in seen:
            seen.add(absolute)
            urls.append(absolute)
    return urls


def discover_next_page_urls(
    source: dict[str, Any],
    listing_html: str,
    base_url: str | None = None,
) -> list[str]:
    parser = PageParser()
    parser.feed(listing_html)
    listing_url = canonicalize(base_url or source["listing_url"])
    allowed_hosts = set(source.get("allowed_hosts", [source["host"]]))
    urls: list[str] = []
    for href in parser.next_page_links:
        parts = urlsplit(urljoin(listing_url, href))
        if parts.scheme != "https" or parts.hostname not in allowed_hosts:
            continue
        url = canonicalize(urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, "")))
        if url not in urls:
            urls.append(url)
    return urls


def _normalize_timestamp(value: str | None) -> str | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
    except ValueError:
        return None


def parse_article(source: dict[str, Any], url: str, html: str) -> Article:
    parser = PageParser()
    parser.feed(html)
    title = parser.h1_parts[0] if parser.h1_parts else (parser.title_parts[0] if parser.title_parts else "")
    summary = parser.meta.get("description") or parser.meta.get("og:description") or ""
    published = _normalize_timestamp(
        parser.meta.get("article:published_time")
        or parser.meta.get("datepublished")
        or parser.meta.get("og:published_time")
        or parser.meta.get("citation_publication_date")
        or parser.meta.get("dc.date")
        or parser.meta.get("date")
        or parser.meta.get("time:datetime")
    )
    updated = _normalize_timestamp(
        parser.meta.get("article:modified_time")
        or parser.meta.get("og:updated_time")
        or parser.meta.get("datemodified")
        or parser.meta.get("dc.modified")
        or parser.meta.get("citation_date")
    )
    article_url = canonicalize(url)
    canonical_url = article_url
    if parser.canonical_link:
        candidate_url = canonicalize(urljoin(article_url, parser.canonical_link))
        if urlsplit(candidate_url).hostname in set(source.get("allowed_hosts", [source["host"]])):
            canonical_url = candidate_url
    text = "\n".join(parser.paragraphs)
    if not summary and parser.paragraphs:
        summary = parser.paragraphs[0][:500]
    return Article(
        source_id=source["id"],
        source_name=source["name"],
        organization=source["organization"],
        evidence_stream=source["evidence_stream"],
        document_type=source.get("document_type", "article"),
        url=article_url,
        canonical_url=canonical_url,
        title=title or article_url,
        published_at=published,
        updated_at=updated,
        model_version=source.get("model_version"),
        content_hash=sha256(html.encode("utf-8")).hexdigest(),
        summary=summary[:1000],
        text=text[:100_000],
        retrieved_at=datetime.now(timezone.utc).isoformat(),
    )


def parse_pdf_article(source: dict[str, Any], url: str, content: bytes) -> Article:
    try:
        reader = PdfReader(BytesIO(content), strict=True)
    except PdfReadError as error:
        raise ValueError(f"Could not parse PDF {url}: {error}") from error
    if reader.is_encrypted:
        raise ValueError(f"Encrypted PDFs are not supported: {url}")
    if len(reader.pages) > MAX_PDF_PAGES:
        raise ValueError(f"PDF exceeds the {MAX_PDF_PAGES}-page limit: {url}")
    page_text = [
        f"[Page {index}] {text.strip()}"
        for index, page in enumerate(reader.pages, start=1)
        if (text := page.extract_text())
    ]
    text = "\n".join(page_text)
    if not text:
        raise ValueError(f"PDF contains no extractable text: {url}")
    article_url = canonicalize(url)
    metadata = reader.metadata
    title = metadata.title if metadata and metadata.title else Path(urlsplit(article_url).path).stem
    created = metadata.creation_date if metadata else None
    published = _normalize_timestamp(created.isoformat() if created else None)
    return Article(
        source_id=source["id"],
        source_name=source["name"],
        organization=source["organization"],
        evidence_stream=source["evidence_stream"],
        document_type=source.get("document_type", "research_report"),
        url=article_url,
        canonical_url=article_url,
        title=title or article_url,
        published_at=published,
        updated_at=None,
        model_version=source.get("model_version"),
        content_hash=sha256(content).hexdigest(),
        summary=text[:500],
        text=text[:100_000],
        retrieved_at=datetime.now(timezone.utc).isoformat(),
    )


def find_topic_candidates(text: str, taxonomy: list[dict[str, Any]]) -> list[dict[str, str | int]]:
    lowered = text.casefold()
    candidates: list[dict[str, str | int]] = []
    for topic in taxonomy:
        matches = [
            keyword
            for keyword in topic["keywords"]
            if re.search(r"(?<!\w)" + re.escape(keyword.casefold()) + r"(?!\w)", lowered)
        ]
        if matches:
            first_match = re.search(
                r"(?<!\w)" + re.escape(matches[0].casefold()) + r"(?!\w)", lowered
            )
            start = max(0, first_match.start() - 100) if first_match else 0
            end = min(len(text), (first_match.end() + 180) if first_match else 280)
            candidates.append(
                {
                    "topic_id": topic["id"],
                    "category": topic["category"],
                    "pillar": topic["pillar"],
                    "match_count": len(matches),
                    "excerpt": text[start:end].strip(),
                }
            )
    return candidates


def scan_source(
    source: dict[str, Any],
    taxonomy: list[dict[str, Any]],
    fetcher=fetch_html,
    pdf_fetcher=fetch_pdf,
) -> SourceScan:
    records: list[tuple[Article, list[dict[str, str | int]]]] = []
    max_articles = int(source.get("max_articles", 12))
    max_index_pages = int(source.get("max_index_pages", 20))
    if max_articles < 1 or max_index_pages < 1:
        raise ValueError("Source article and index page limits must be positive.")
    pending_pages = [canonicalize(source["listing_url"])]
    seen_pages: set[str] = set()
    seen_articles: set[str] = set()
    article_urls: list[str] = []
    complete_index = True
    while pending_pages:
        if len(seen_pages) >= max_index_pages:
            complete_index = False
            break
        page_url = pending_pages.pop(0)
        if page_url in seen_pages:
            continue
        page_host = urlsplit(page_url).hostname
        listing = fetcher(page_url, page_host)
        seen_pages.add(page_url)
        for url in discover_article_urls(source, listing, page_url):
            if url not in seen_articles:
                seen_articles.add(url)
                article_urls.append(url)
        for next_page in discover_next_page_urls(source, listing, page_url):
            if next_page not in seen_pages and next_page not in pending_pages:
                pending_pages.append(next_page)
        if len(article_urls) >= max_articles:
            complete_index = False
            break
    if pending_pages:
        complete_index = False
    article_urls = article_urls[:max_articles]
    if not article_urls:
        raise RuntimeError(
            f"No matching article links found for {source['name']}; check the index and path pattern."
        )
    for url in article_urls:
        host = urlsplit(url).hostname
        if urlsplit(url).path.lower().endswith(".pdf"):
            pdf_content = pdf_fetcher(url, host)
            article = parse_pdf_article(source, url, pdf_content)
        else:
            html = fetcher(url, host)
            article = parse_article(source, url, html)
        candidates = find_topic_candidates(
            f"{article.title}\n{article.summary}\n{article.text}", taxonomy
        )
        records.append((article, candidates))
    return SourceScan(records, complete_index)


def scan_sources(
    sources: list[dict[str, Any]],
    taxonomy: list[dict[str, Any]],
    fetcher=fetch_html,
    pdf_fetcher=fetch_pdf,
) -> list[tuple[Article, list[dict[str, str | int]]]]:
    return [
        record
        for source in sources
        for record in scan_source(source, taxonomy, fetcher, pdf_fetcher).records
    ]
