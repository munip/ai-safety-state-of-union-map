from __future__ import annotations

from dataclasses import dataclass, replace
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
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen
from urllib.robotparser import RobotFileParser

from pypdf import PdfReader
from pypdf.errors import PdfReadError


MAX_PAGE_BYTES = 5_000_000
MAX_PDF_BYTES = 50_000_000
MAX_PDF_PAGES = 500
MAX_FETCH_ATTEMPTS = 3
MAX_RETRY_WAIT_SECONDS = 60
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
    date_source: str = "none"
    date_quality: str = "none"
    listing_text: str | None = None
    listing_date_text: str | None = None
    listing_published_at: str | None = None
    model_version_source: str = "none"


@dataclass(frozen=True)
class SourceScan:
    records: list[tuple[Article, list[dict[str, str | int]]]]
    complete_index: bool


@dataclass(frozen=True)
class DiscoveredArticleLink:
    url: str
    listing_text: str
    listing_date_text: str | None
    published_at: str | None


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []
        self.title_parts: list[str] = []
        self.h1_parts: list[str] = []
        self.paragraphs: list[str] = []
        self.meta: dict[str, str] = {}
        self.json_ld: list[str] = []
        self.canonical_link: str | None = None
        self._active: str | None = None
        self._parts: list[str] = []
        self._active_link: int | None = None
        self._link_parts: list[list[str]] = []
        self.next_page_links: list[str] = []
        self._in_json_ld = False
        self._json_ld_parts: list[str] = []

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
        elif tag == "script" and attributes.get("type", "").lower() == "application/ld+json":
            self._in_json_ld = True
            self._json_ld_parts = []

    def handle_data(self, data: str) -> None:
        if self._in_json_ld:
            self._json_ld_parts.append(data)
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
        elif tag == "script" and self._in_json_ld:
            self.json_ld.append("".join(self._json_ld_parts))
            self._in_json_ld = False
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


def validate_sources(value: object) -> list[dict[str, Any]]:
    if not isinstance(value, list) or not value:
        raise ValueError("Source configuration must be a non-empty JSON list.")
    sources: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    required = (
        "id",
        "name",
        "organization",
        "evidence_stream",
        "listing_url",
        "host",
    )
    for index, entry in enumerate(value):
        if not isinstance(entry, dict):
            raise ValueError(f"Source entry {index} must be a JSON object.")
        source = dict(entry)
        for field in required:
            if not isinstance(source.get(field), str) or not source[field].strip():
                raise ValueError(f"Source entry {index} requires a non-empty {field}.")
        source_id = source["id"]
        if source_id in seen_ids:
            raise ValueError(f"Duplicate source id: {source_id}")
        seen_ids.add(source_id)
        if source["evidence_stream"] not in {
            "frontier_claim",
            "independent_observation",
        }:
            raise ValueError(f"Source {source_id} has an invalid evidence stream.")
        listing = urlsplit(canonicalize(source["listing_url"]))
        host = source["host"].lower()
        if listing.hostname != host:
            raise ValueError(
                f"Source {source_id} listing URL host must match its configured host."
            )
        if "upgrade_http_links" in source and not isinstance(
            source["upgrade_http_links"], bool
        ):
            raise ValueError(f"Source {source_id} upgrade_http_links must be a boolean.")
        if not re.fullmatch(r"[A-Za-z0-9.-]+", host) or ".." in host:
            raise ValueError(f"Source {source_id} has an invalid host name.")
        allowed_hosts = source.get("allowed_hosts", [host])
        if (
            not isinstance(allowed_hosts, list)
            or not allowed_hosts
            or any(
                not isinstance(allowed_host, str)
                or not re.fullmatch(r"[A-Za-z0-9.-]+", allowed_host)
                or ".." in allowed_host
                for allowed_host in allowed_hosts
            )
        ):
            raise ValueError(f"Source {source_id} has an invalid allowed_hosts list.")
        normalized_allowed_hosts = {allowed_host.lower() for allowed_host in allowed_hosts}
        if host not in normalized_allowed_hosts or listing.hostname not in normalized_allowed_hosts:
            raise ValueError(f"Source {source_id} allowed_hosts must include its index host.")
        source["host"] = host
        source["allowed_hosts"] = sorted(normalized_allowed_hosts)
        patterns = source.get("path_patterns", [source.get("path_pattern", "")])
        if (
            not isinstance(patterns, list)
            or not patterns
            or any(not isinstance(pattern, str) or not pattern for pattern in patterns)
        ):
            raise ValueError(f"Source {source_id} requires one or more path patterns.")
        try:
            for pattern in patterns:
                re.compile(pattern)
            for pattern_name in (
                "link_text_pattern",
                "link_text_exclude_pattern",
            ):
                if source.get(pattern_name) is not None:
                    re.compile(source[pattern_name])
        except (TypeError, re.error) as error:
            raise ValueError(f"Source {source_id} contains an invalid regular expression.") from error
        supplemental_urls = source.get("supplemental_urls", [])
        if not isinstance(supplemental_urls, list) or any(
            not isinstance(url, str) or not url.strip()
            for url in supplemental_urls
        ):
            raise ValueError(f"Source {source_id} has invalid supplemental_urls.")
        canonical_supplemental_urls = [
            canonicalize(url) for url in supplemental_urls
        ]
        if len(canonical_supplemental_urls) != len(set(canonical_supplemental_urls)):
            raise ValueError(f"Source {source_id} has duplicate supplemental URLs.")
        for url in canonical_supplemental_urls:
            parts = urlsplit(url)
            if (
                parts.hostname not in normalized_allowed_hosts
                or not any(re.fullmatch(pattern, parts.path) for pattern in patterns)
            ):
                raise ValueError(
                    f"Source {source_id} supplemental URL is outside its configured hosts or paths: {url}"
                )
        source["supplemental_urls"] = canonical_supplemental_urls
        for limit_name, default in (("max_articles", 12), ("max_index_pages", 20)):
            limit = source.get(limit_name, default)
            if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
                raise ValueError(f"Source {source_id} {limit_name} must be a positive integer.")
        if "index_complete" in source and not isinstance(source["index_complete"], bool):
            raise ValueError(f"Source {source_id} index_complete must be a boolean.")
        sources.append(source)
    return sources


def robots_allows(robots_text: str, url: str) -> bool:
    parser = RobotFileParser()
    parser.parse(robots_text.splitlines())
    return parser.can_fetch(USER_AGENT, url)


def _wait_for_host(host: str) -> None:
    elapsed = time.monotonic() - _LAST_REQUEST_AT.get(host, 0)
    if elapsed < 1:
        time.sleep(1 - elapsed)
    _LAST_REQUEST_AT[host] = time.monotonic()


class _SourceRedirectHandler(HTTPRedirectHandler):
    def __init__(
        self,
        allowed_hosts: set[str],
        *,
        check_redirect_robots: bool = True,
    ) -> None:
        super().__init__()
        self.allowed_hosts = {host.lower() for host in allowed_hosts}
        self.check_redirect_robots = check_redirect_robots

    def redirect_request(
        self,
        request: Request,
        file: Any,
        code: int,
        message: str,
        headers: Any,
        new_url: str,
    ) -> Request | None:
        target_url = canonicalize(new_url)
        target_host = urlsplit(target_url).hostname
        if target_host is None:
            raise RuntimeError(f"Redirect target has no host: {target_url}")
        if target_host not in self.allowed_hosts:
            raise RuntimeError(
                f"Source redirected outside its configured hosts: {target_url}"
            )
        if self.check_redirect_robots:
            robots = _robots_for_host(target_host, self.allowed_hosts)
            if not robots.can_fetch(USER_AGENT, target_url):
                raise RuntimeError(f"Robots policy disallows redirected URL {target_url}")
        _wait_for_host(target_host)
        return super().redirect_request(
            request,
            file,
            code,
            message,
            headers,
            target_url,
        )


def _open_with_retries(
    request: Request,
    timeout: int,
    host: str,
    allowed_hosts: set[str] | None = None,
    *,
    check_redirect_robots: bool = True,
):
    opener = (
        build_opener(
            _SourceRedirectHandler(
                allowed_hosts,
                check_redirect_robots=check_redirect_robots,
            )
        )
        if allowed_hosts is not None
        else None
    )
    for attempt in range(MAX_FETCH_ATTEMPTS):
        _wait_for_host(host)
        try:
            if opener:
                return opener.open(request, timeout=timeout)
            return urlopen(request, timeout=timeout)
        except HTTPError as error:
            retryable = error.code == 429 or 500 <= error.code < 600
            if not retryable or attempt == MAX_FETCH_ATTEMPTS - 1:
                raise
            retry_after = error.headers.get("Retry-After") if error.headers else None
            try:
                delay = float(retry_after) if retry_after is not None else 2**attempt
            except ValueError:
                delay = 2**attempt
            if delay > MAX_RETRY_WAIT_SECONDS:
                raise RuntimeError(
                    f"Server requested a retry delay over {MAX_RETRY_WAIT_SECONDS} seconds."
                ) from error
            error.close()
            time.sleep(max(delay, 0))
        except (URLError, TimeoutError):
            if attempt == MAX_FETCH_ATTEMPTS - 1:
                raise
            time.sleep(2**attempt)
    raise RuntimeError("Network request retry loop ended unexpectedly.")


def _robots_for_host(
    host: str,
    allowed_hosts: set[str] | None = None,
) -> RobotFileParser:
    if host in _ROBOTS_CACHE:
        return _ROBOTS_CACHE[host]
    approved_hosts = {item.lower() for item in (allowed_hosts or {host})}
    approved_hosts.add(host.lower())
    final_host = host.lower()
    robots_url = f"https://{host}/robots.txt"
    request = Request(robots_url, headers={"User-Agent": USER_AGENT})
    parser = RobotFileParser()
    try:
        with _open_with_retries(
            request,
            timeout=20,
            host=host,
            allowed_hosts=approved_hosts,
            check_redirect_robots=False,
        ) as response:
            final_host = urlsplit(canonicalize(response.geturl())).hostname
            if final_host is None or final_host not in approved_hosts:
                raise RuntimeError(
                    f"Robots file redirected outside its configured hosts: {robots_url}"
                )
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
    _ROBOTS_CACHE[final_host] = parser
    return parser


def fetch_html(
    url: str,
    expected_host: str,
    allowed_hosts: set[str] | None = None,
) -> str | bytes:
    target = canonicalize(url)
    if urlsplit(target).hostname != expected_host:
        raise ValueError(f"URL host does not match configured source host: {target}")
    approved_hosts = {host.lower() for host in (allowed_hosts or {expected_host})}
    approved_hosts.add(expected_host.lower())
    if not _robots_for_host(expected_host, approved_hosts).can_fetch(USER_AGENT, target):
        raise RuntimeError(f"Robots policy disallows fetching {target}")
    request = Request(
        target,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html, application/xhtml+xml, application/pdf;q=0.9",
        },
    )
    try:
        with _open_with_retries(
            request,
            timeout=20,
            host=expected_host,
            allowed_hosts=approved_hosts,
        ) as response:
            final_url = canonicalize(response.geturl())
            if urlsplit(final_url).hostname not in approved_hosts:
                raise ValueError(f"Source redirected outside its configured hosts: {final_url}")
            content_type = response.headers.get_content_type()
            if content_type == "application/pdf":
                content = response.read(MAX_PDF_BYTES + 1)
                if len(content) > MAX_PDF_BYTES:
                    raise ValueError(f"PDF exceeds the {MAX_PDF_BYTES}-byte limit: {target}")
                return content
            if content_type not in {"text/html", "application/xhtml+xml"}:
                raise ValueError(f"Expected HTML from {target}, received {content_type}")
            content = response.read(MAX_PAGE_BYTES + 1)
            if len(content) > MAX_PAGE_BYTES:
                raise ValueError(f"Page exceeds the {MAX_PAGE_BYTES}-byte limit: {target}")
            charset = response.headers.get_content_charset() or "utf-8"
            return content.decode(charset, errors="replace")
    except (HTTPError, URLError, TimeoutError) as error:
        raise RuntimeError(f"Could not fetch {target}: {error}") from error


def fetch_pdf(
    url: str,
    expected_host: str,
    allowed_hosts: set[str] | None = None,
) -> bytes:
    target = canonicalize(url)
    if urlsplit(target).hostname != expected_host:
        raise ValueError(f"URL host does not match configured source host: {target}")
    approved_hosts = {host.lower() for host in (allowed_hosts or {expected_host})}
    approved_hosts.add(expected_host.lower())
    if not _robots_for_host(expected_host, approved_hosts).can_fetch(USER_AGENT, target):
        raise RuntimeError(f"Robots policy disallows fetching {target}")
    request = Request(target, headers={"User-Agent": USER_AGENT, "Accept": "application/pdf"})
    try:
        with _open_with_retries(
            request,
            timeout=30,
            host=expected_host,
            allowed_hosts=approved_hosts,
        ) as response:
            final_url = canonicalize(response.geturl())
            if urlsplit(final_url).hostname not in approved_hosts:
                raise ValueError(f"Source redirected outside its configured hosts: {final_url}")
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
    return [
        item.url
        for item in discover_article_links(source, listing_html, base_url)
    ]


def discover_article_links(
    source: dict[str, Any],
    listing_html: str,
    base_url: str | None = None,
) -> list[DiscoveredArticleLink]:
    parser = PageParser()
    parser.feed(listing_html)
    listing_url = canonicalize(base_url or source["listing_url"])
    patterns = source.get("path_patterns", [source.get("path_pattern", "")])
    compiled_patterns = [re.compile(pattern) for pattern in patterns if pattern]
    allowed_hosts = set(source.get("allowed_hosts", [source["host"]]))
    link_text_pattern = source.get("link_text_pattern")
    compiled_link_pattern = re.compile(link_text_pattern, re.IGNORECASE) if link_text_pattern else None
    link_text_exclude_pattern = source.get("link_text_exclude_pattern")
    compiled_link_exclude_pattern = (
        re.compile(link_text_exclude_pattern, re.IGNORECASE)
        if link_text_exclude_pattern
        else None
    )
    links: list[DiscoveredArticleLink] = []
    seen: set[str] = set()
    for href, label in parser.links:
        parts = urlsplit(urljoin(listing_url, href))
        if (
            parts.scheme == "http"
            and source.get("upgrade_http_links", False)
            and parts.hostname in allowed_hosts
        ):
            parts = parts._replace(scheme="https")
        if parts.scheme != "https" or parts.hostname not in allowed_hosts:
            continue
        if not any(pattern.fullmatch(parts.path) for pattern in compiled_patterns):
            continue
        if compiled_link_pattern and not compiled_link_pattern.search(label):
            continue
        if compiled_link_exclude_pattern and compiled_link_exclude_pattern.search(label):
            continue
        absolute = canonicalize(urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, "")))
        if absolute not in seen:
            seen.add(absolute)
            date_text, published_at = _listing_date(label)
            links.append(
                DiscoveredArticleLink(
                    url=absolute,
                    listing_text=label[:2_000],
                    listing_date_text=date_text,
                    published_at=published_at,
                )
            )
    return links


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


def _published_date_from_url(url: str) -> str | None:
    match = re.search(r"(?<!\d)(20\d{2})[-/](\d{1,2})[-/](\d{1,2})(?!\d)", url)
    if not match:
        return None
    try:
        return datetime(
            int(match.group(1)), int(match.group(2)), int(match.group(3))
        ).isoformat()
    except ValueError:
        return None


def _published_date_from_text(text: str) -> str | None:
    match = re.search(
        r"\b(?:published|publication date|released)\s*(?:on)?\s*:?\s*"
        r"([A-Za-z]{3,9}\s+\d{1,2}(?:st|nd|rd|th)?[,]?\s+\d{4}|"
        r"\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}|"
        r"\d{4}-\d{2}-\d{2})",
        text,
        re.IGNORECASE,
    )
    if not match:
        return None
    value = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", match.group(1), flags=re.I)
    value = value.replace(",", "")
    for format_string in ("%Y-%m-%d", "%B %d %Y", "%b %d %Y", "%d %B %Y", "%d %b %Y"):
        try:
            return datetime.strptime(value, format_string).isoformat()
        except ValueError:
            continue
    return None


def _parse_calendar_date(value: str) -> str | None:
    normalized = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", value, flags=re.IGNORECASE)
    normalized = normalized.replace(",", "")
    for format_string in (
        "%Y-%m-%d",
        "%B %d %Y",
        "%b %d %Y",
        "%d %B %Y",
        "%d %b %Y",
    ):
        try:
            return datetime.strptime(normalized, format_string).isoformat()
        except ValueError:
            continue
    return None


def _listing_date(text: str) -> tuple[str | None, str | None]:
    date_pattern = re.compile(
        r"(?<!\w)(?:"
        r"\d{4}-\d{2}-\d{2}|"
        r"[A-Za-z]{3,9}\s+\d{1,2}(?:st|nd|rd|th)?[,]?\s+\d{4}|"
        r"\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}|"
        r"[A-Za-z]{3,9}\s+\d{4}"
        r")(?!\w)",
        re.IGNORECASE,
    )
    month_year: str | None = None
    for match in date_pattern.finditer(text):
        date_text = match.group(0).strip()
        published_at = _parse_calendar_date(date_text)
        if published_at:
            return date_text, published_at
        if month_year is None:
            month_year = date_text
    return month_year, None


def _published_date_from_json_ld(scripts: list[str]) -> str | None:
    def find_date(value: object) -> str | None:
        if isinstance(value, dict):
            for key in ("datePublished", "dateCreated"):
                candidate = value.get(key)
                if isinstance(candidate, str) and (normalized := _normalize_timestamp(candidate)):
                    return normalized
            for nested in value.values():
                if result := find_date(nested):
                    return result
        elif isinstance(value, list):
            for nested in value:
                if result := find_date(nested):
                    return result
        return None

    for script in scripts:
        try:
            data = json.loads(script)
        except json.JSONDecodeError:
            continue
        if published := find_date(data):
            return published
    return None


_MODEL_CARD_URL_ALIASES = {
    "/9ff93dfa8f445c932415d335c88852ef47f1201e.pdf": "Claude 3.7 Sonnet",
    "/c7822cdc35ad788ec87e14b3a9d45010f1f86c38.pdf": (
        "Claude 3.5 Haiku; Claude 3.5 Sonnet"
    ),
    "/fed9cc193a14b84131812372d8d5857f8f304c52.pdf": "Claude 3.5 Sonnet",
    "/c6a80a657af445f40e31afac050f3bf76d3b1404.pdf": "Claude 3",
    "/bd2a28d2535bfb0494cc8e2a3bf135d2e7523226.pdf": "Claude 2",
    "/f2986af8d052f26236f6251da62d16172cfabd6e.pdf": "Claude 3.0 Opus",
}


def _model_version_for_article(
    source: dict[str, Any],
    document_type: str,
    title: str,
    url: str,
) -> tuple[str | None, str]:
    configured = source.get("model_version")
    if isinstance(configured, str) and configured.strip():
        return configured.strip(), "source_config"
    if document_type != "model_system_card":
        return None, "none"

    path = urlsplit(url).path.casefold()
    url_alias = _MODEL_CARD_URL_ALIASES.get(path)
    if url_alias:
        return url_alias, "card_url_alias"

    normalized_title = re.sub(r"[‐‑‒–—]", "-", title)
    identities: list[str] = []
    for family, version in re.findall(
        r"\b(?:Claude\s+)?(Opus|Sonnet|Haiku|Mythos|Fable)\s+(\d+(?:\.\d+)?)\b",
        normalized_title,
        re.IGNORECASE,
    ):
        identity = f"Claude {family.title()} {version}"
        if identity not in identities:
            identities.append(identity)
    for identity in re.findall(
        r"\bClaude\s+Mythos\s+Preview\b|\bClaude\s+\d+(?:\.\d+)?\b",
        normalized_title,
        re.IGNORECASE,
    ):
        normalized_identity = re.sub(r"\s+", " ", identity.strip())
        if normalized_identity.casefold() not in {
            item.casefold() for item in identities
        }:
            identities.append(normalized_identity)
    for identity in re.findall(
        r"\bGPT-(?:Live-\d+(?:\.\d+)?|Ada|\d+(?:\.\d+)?o?(?:\s+(?:Astra|Cyber|Codex(?:\s+Max)?|Instant|Thinking))?)\b",
        normalized_title,
        re.IGNORECASE,
    ):
        normalized_identity = re.sub(r"(?i)^gpt", "GPT", identity)
        normalized_identity = re.sub(
            r"(?i)\b(live|ada|astra|cyber|codex)\b",
            lambda match: match.group(0).title(),
            normalized_identity,
        )
        if normalized_identity.casefold() not in {
            item.casefold() for item in identities
        }:
            identities.append(normalized_identity)
    for family in re.findall(r"\bo[134](?:-mini)?\b", normalized_title, re.IGNORECASE):
        identity = f"OpenAI {family.lower()}"
        if identity.casefold() not in {item.casefold() for item in identities}:
            identities.append(identity)
    for identity in re.findall(r"\bSora(?:\s+2)?\b", normalized_title, re.IGNORECASE):
        normalized_identity = identity.title()
        if normalized_identity.casefold() not in {
            item.casefold() for item in identities
        }:
            identities.append(normalized_identity)
    if identities:
        return "; ".join(identities), "card_title"
    return None, "none"


def parse_article(source: dict[str, Any], url: str, html: str) -> Article:
    parser = PageParser()
    parser.feed(html)
    title = parser.h1_parts[0] if parser.h1_parts else (parser.title_parts[0] if parser.title_parts else "")
    summary = parser.meta.get("description") or parser.meta.get("og:description") or ""
    page_published = _normalize_timestamp(
        parser.meta.get("article:published_time")
        or parser.meta.get("datepublished")
        or parser.meta.get("og:published_time")
        or parser.meta.get("citation_publication_date")
        or parser.meta.get("dc.date")
        or parser.meta.get("date")
        or parser.meta.get("time:datetime")
    )
    json_ld_published = _published_date_from_json_ld(parser.json_ld)
    url_published = _published_date_from_url(url)
    visible_published = _published_date_from_text("\n".join(parser.paragraphs))
    published, date_source, date_quality = (
        (url_published, "url", "medium")
        if url_published
        else (page_published, "page_metadata", "high")
        if page_published
        else (json_ld_published, "jsonld", "high")
        if json_ld_published
        else (visible_published, "page_text", "medium")
        if visible_published
        else (None, "none", "none")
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
    title = title or article_url
    model_version, model_version_source = _model_version_for_article(
        source,
        source.get("document_type", "article"),
        title,
        article_url,
    )
    return Article(
        source_id=source["id"],
        source_name=source["name"],
        organization=source["organization"],
        evidence_stream=source["evidence_stream"],
        document_type=source.get("document_type", "article"),
        url=article_url,
        canonical_url=canonical_url,
        title=title,
        published_at=published,
        updated_at=updated,
        model_version=model_version,
        content_hash=sha256(html.encode("utf-8")).hexdigest(),
        summary=summary[:1000],
        text=text[:100_000],
        retrieved_at=datetime.now(timezone.utc).isoformat(),
        date_source=date_source,
        date_quality=date_quality,
        model_version_source=model_version_source,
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
    model_version, model_version_source = _model_version_for_article(
        source,
        source.get("document_type", "research_report"),
        title,
        article_url,
    )
    created = metadata.creation_date if metadata else None
    url_published = _published_date_from_url(url)
    pdf_published = _normalize_timestamp(created.isoformat() if created else None)
    published, date_source, date_quality = (
        (url_published, "url", "medium")
        if url_published
        else (pdf_published, "pdf_metadata", "low")
        if pdf_published
        else (None, "none", "none")
    )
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
        model_version=model_version,
        content_hash=sha256(content).hexdigest(),
        summary=text[:500],
        text=text[:100_000],
        retrieved_at=datetime.now(timezone.utc).isoformat(),
        date_source=date_source,
        date_quality=date_quality,
        model_version_source=model_version_source,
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


def _fetch_for_source(
    fetcher: Any,
    url: str,
    host: str,
    allowed_hosts: set[str],
) -> Any:
    if fetcher is fetch_html:
        return fetch_html(url, host, allowed_hosts)
    if fetcher is fetch_pdf:
        return fetch_pdf(url, host, allowed_hosts)
    return fetcher(url, host)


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
    allowed_hosts = {
        host.lower()
        for host in source.get("allowed_hosts", [source["host"]])
    }
    allowed_hosts.add(source["host"].lower())
    pending_pages = [canonicalize(source["listing_url"])]
    seen_pages: set[str] = set()
    seen_articles: set[str] = set()
    article_urls: list[str] = []
    listing_by_url: dict[str, DiscoveredArticleLink] = {}
    complete_index = True
    while pending_pages:
        if len(seen_pages) >= max_index_pages:
            complete_index = False
            break
        page_url = pending_pages.pop(0)
        if page_url in seen_pages:
            continue
        page_host = urlsplit(page_url).hostname
        if page_host is None:
            raise ValueError(f"Index page URL has no host: {page_url}")
        listing = _fetch_for_source(fetcher, page_url, page_host, allowed_hosts)
        seen_pages.add(page_url)
        for link in discover_article_links(source, listing, page_url):
            if link.url not in seen_articles:
                seen_articles.add(link.url)
                article_urls.append(link.url)
                listing_by_url[link.url] = link
                continue
            previous = listing_by_url[link.url]
            selected_date = (
                previous
                if previous.published_at
                else link
                if link.published_at
                else previous
            )
            listing_by_url[link.url] = DiscoveredArticleLink(
                url=link.url,
                listing_text=max(
                    (previous.listing_text, link.listing_text), key=len
                ),
                listing_date_text=(
                    selected_date.listing_date_text
                    or previous.listing_date_text
                    or link.listing_date_text
                ),
                published_at=previous.published_at or link.published_at,
            )
        for next_page in discover_next_page_urls(source, listing, page_url):
            if next_page not in seen_pages and next_page not in pending_pages:
                pending_pages.append(next_page)
        if len(article_urls) >= max_articles:
            complete_index = False
            break
    for url in source.get("supplemental_urls", []):
        if url not in seen_articles:
            seen_articles.add(url)
            article_urls.append(url)
            listing_by_url[url] = DiscoveredArticleLink(
                url=url,
                listing_text="",
                listing_date_text=None,
                published_at=None,
            )
    if len(article_urls) > max_articles:
        complete_index = False
    if pending_pages:
        complete_index = False
    article_urls = article_urls[:max_articles]
    if not article_urls:
        raise RuntimeError(
            f"No matching article links found for {source['name']}; check the index and path pattern."
        )
    for url in article_urls:
        listing = listing_by_url[url]
        host = urlsplit(url).hostname
        if host is None:
            raise ValueError(f"Article URL has no host: {url}")
        if urlsplit(url).path.lower().endswith(".pdf"):
            pdf_content = _fetch_for_source(pdf_fetcher, url, host, allowed_hosts)
            article = parse_pdf_article(source, url, pdf_content)
        else:
            content = _fetch_for_source(fetcher, url, host, allowed_hosts)
            if isinstance(content, bytes):
                article = parse_pdf_article(source, url, content)
            else:
                article = parse_article(source, url, content)
        if article.published_at is None and listing.published_at is not None:
            article = replace(
                article,
                published_at=listing.published_at,
                date_source="listing_page",
                date_quality="medium",
            )
        article = replace(
            article,
            listing_text=listing.listing_text or None,
            listing_date_text=listing.listing_date_text,
            listing_published_at=listing.published_at,
        )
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
