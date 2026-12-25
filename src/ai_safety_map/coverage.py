from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import sqlite3

from ai_safety_map.ingest import canonicalize


@dataclass(frozen=True)
class DocumentExpectation:
    source_id: str
    expected_urls: tuple[str, ...] = ()
    expected_count: int | None = None


@dataclass(frozen=True)
class CoverageManifest:
    minimum_coverage: float
    expectations: tuple[DocumentExpectation, ...]


@dataclass(frozen=True)
class CoverageResult:
    source_id: str
    found: int
    expected: int
    coverage: float
    passed: bool
    missing_urls: tuple[str, ...]


def load_coverage_manifest(path: Path) -> CoverageManifest:
    with path.open(encoding="utf-8") as file:
        value = json.load(file)
    if not isinstance(value, dict):
        raise ValueError("Coverage manifest must be a JSON object.")
    minimum_coverage = value.get("minimum_coverage")
    if (
        isinstance(minimum_coverage, bool)
        or not isinstance(minimum_coverage, (int, float))
        or not 0 < minimum_coverage <= 1
    ):
        raise ValueError("Coverage manifest minimum_coverage must be in (0, 1].")
    raw_expectations = value.get("sources")
    if not isinstance(raw_expectations, list) or not raw_expectations:
        raise ValueError("Coverage manifest requires a non-empty sources list.")

    expectations: list[DocumentExpectation] = []
    seen_source_ids: set[str] = set()
    for item in raw_expectations:
        if not isinstance(item, dict):
            raise ValueError("Each coverage source must be a JSON object.")
        source_id = item.get("source_id")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError("Each coverage source requires a source_id.")
        if source_id in seen_source_ids:
            raise ValueError(f"Duplicate coverage source: {source_id}")
        seen_source_ids.add(source_id)
        raw_urls = item.get("expected_urls", [])
        if not isinstance(raw_urls, list) or any(
            not isinstance(url, str) or not url.strip() for url in raw_urls
        ):
            raise ValueError(f"Coverage source {source_id} has invalid expected_urls.")
        urls = tuple(canonicalize(url) for url in raw_urls)
        if len(urls) != len(set(urls)):
            raise ValueError(f"Coverage source {source_id} has duplicate expected URLs.")
        expected_count = item.get("expected_count")
        if expected_count is not None and (
            isinstance(expected_count, bool)
            or not isinstance(expected_count, int)
            or expected_count < 1
        ):
            raise ValueError(f"Coverage source {source_id} has invalid expected_count.")
        if not urls and expected_count is None:
            raise ValueError(
                f"Coverage source {source_id} requires expected_urls or expected_count."
            )
        if urls and expected_count is not None:
            raise ValueError(
                f"Coverage source {source_id} cannot define both expected_urls and expected_count."
            )
        expectations.append(
            DocumentExpectation(
                source_id=source_id,
                expected_urls=urls,
                expected_count=expected_count,
            )
        )
    return CoverageManifest(float(minimum_coverage), tuple(expectations))


def calculate_coverage(
    connection: sqlite3.Connection,
    manifest: CoverageManifest,
) -> list[CoverageResult]:
    current_by_source: dict[str, set[str]] = {}
    for source_id, canonical_url in connection.execute(
        "SELECT source_id, canonical_url FROM articles WHERE is_current = 1"
    ):
        current_by_source.setdefault(source_id, set()).add(canonical_url)

    results: list[CoverageResult] = []
    for expectation in manifest.expectations:
        current_urls = current_by_source.get(expectation.source_id, set())
        if expectation.expected_urls:
            expected = len(expectation.expected_urls)
            missing = tuple(url for url in expectation.expected_urls if url not in current_urls)
            found = expected - len(missing)
        else:
            expected = expectation.expected_count
            if expected is None:
                raise ValueError(
                    f"Coverage source {expectation.source_id} has no expectation."
                )
            found = min(len(current_urls), expected)
            missing = ()
        coverage = found / expected
        results.append(
            CoverageResult(
                source_id=expectation.source_id,
                found=found,
                expected=expected,
                coverage=coverage,
                passed=coverage >= manifest.minimum_coverage,
                missing_urls=missing,
            )
        )
    return results
