from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from ai_safety_map.coverage import calculate_coverage, load_coverage_manifest


class CoverageTests(unittest.TestCase):
    def test_exact_document_coverage_reports_missing_urls_and_threshold(self) -> None:
        connection = sqlite3.connect(":memory:")
        connection.execute(
            "CREATE TABLE articles (source_id TEXT, canonical_url TEXT, is_current INTEGER)"
        )
        connection.executemany(
            "INSERT INTO articles VALUES (?, ?, ?)",
            [
                ("example", "https://example.org/one", 1),
                ("example", "https://example.org/old", 0),
            ],
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest_path = Path(temp_dir) / "manifest.json"
            manifest_path.write_text(
                json.dumps(
                    {
                        "minimum_coverage": 0.95,
                        "sources": [
                            {
                                "source_id": "example",
                                "expected_urls": [
                                    "https://example.org/one",
                                    "https://example.org/two",
                                ],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            manifest = load_coverage_manifest(manifest_path)
            [result] = calculate_coverage(connection, manifest)
            connection.close()

        self.assertEqual((result.found, result.expected), (1, 2))
        self.assertEqual(result.missing_urls, ("https://example.org/two",))
        self.assertFalse(result.passed)

    def test_count_expectation_caps_coverage_at_one(self) -> None:
        connection = sqlite3.connect(":memory:")
        connection.execute(
            "CREATE TABLE articles (source_id TEXT, canonical_url TEXT, is_current INTEGER)"
        )
        connection.executemany(
            "INSERT INTO articles VALUES (?, ?, 1)",
            [
                ("example", "https://example.org/one"),
                ("example", "https://example.org/two"),
                ("example", "https://example.org/three"),
            ],
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest_path = Path(temp_dir) / "manifest.json"
            manifest_path.write_text(
                json.dumps(
                    {
                        "minimum_coverage": 0.95,
                        "sources": [{"source_id": "example", "expected_count": 2}],
                    }
                ),
                encoding="utf-8",
            )
            [result] = calculate_coverage(
                connection,
                load_coverage_manifest(manifest_path),
            )
            connection.close()

        self.assertEqual((result.found, result.expected), (2, 2))
        self.assertEqual(result.coverage, 1)
        self.assertTrue(result.passed)


if __name__ == "__main__":
    unittest.main()
