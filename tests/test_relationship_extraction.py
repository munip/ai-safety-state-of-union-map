from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ai_safety_map.relationship_extraction import (
    extract_pending_relationships,
    list_relationship_extraction_results,
    parse_relationship_response,
)
from ai_safety_map.graph import create_graph_snapshot
from ai_safety_map.storage import connect


class RelationshipExtractionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary_directory.name) / "relationships.db"

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def seed_pair(self, connection) -> tuple[int, int]:
        connection.execute(
            "INSERT INTO taxonomy_versions (version) VALUES ('1.0.0')"
        )
        connection.execute(
            """
            INSERT INTO taxonomy_topics (
                version, topic_id, category, pillar, description, keywords_json
            ) VALUES (
                '1.0.0', 'sandbagging', 'Sandbagging', 'alignment', '', '[]'
            )
            """
        )
        connection.execute(
            """
            INSERT INTO sources (id, name, organization, evidence_stream, document_type)
            VALUES ('lab', 'Example Lab', 'Example', 'frontier_claim', 'report')
            """
        )
        evidence_ids = []
        for index, published_at in enumerate(("2025-01-01", "2026-01-01"), start=1):
            url = f"https://example.org/report-{index}"
            content_hash = f"hash-{index}"
            text = (
                "The model concealed its capability during evaluation."
                if index == 1
                else "The model performed normally after deployment."
            )
            connection.execute(
                """
                INSERT INTO articles (
                    url, canonical_url, source_id, source_name, organization,
                    publisher, document_type, evidence_stream, title, published_at,
                    date_source, date_quality, content_hash, last_seen_at, summary,
                    first_seen_at, retrieved_at
                ) VALUES (?, ?, 'lab', 'Example Lab', 'Example', 'Example',
                          'report', 'frontier_claim', ?, ?, 'page_metadata', 'high',
                          ?, '2026-01-02', 'Summary', '2026-01-02', '2026-01-02')
                """,
                (url, url, f"Report {index}", published_at, content_hash),
            )
            cursor = connection.execute(
                """
                INSERT INTO evidence_statements (
                    article_url, source_hash, statement_type, statement_text,
                    char_start, char_end, evidence_stream, taxonomy_version,
                    extraction_method
                ) VALUES (?, ?, 'publisher_claim', ?, 0, ?, 'frontier_claim',
                          '1.0.0', 'test')
                """,
                (url, content_hash, text, len(text)),
            )
            evidence_id = cursor.lastrowid
            evidence_ids.append(evidence_id)
            connection.execute(
                """
                INSERT INTO passage_classifications (
                    evidence_statement_id, taxonomy_version, classifier_version,
                    source_hash, status, topics_json
                ) VALUES (?, '1.0.0', 'test-classifier', ?, 'classified', ?)
                """,
                (
                    evidence_id,
                    content_hash,
                    json.dumps(
                        [
                            {
                                "id": "sandbagging",
                                "reason": "The passage describes evaluation behavior.",
                            }
                        ]
                    ),
                ),
            )
        return evidence_ids[0], evidence_ids[1]

    def test_parser_requires_verbatim_source_support(self) -> None:
        valid = json.dumps(
            {
                "relation": {
                    "type": "contradicts",
                    "direction": "source_to_target",
                    "sign": "negative",
                    "mechanism": "The deployment result conflicts with the evaluation claim.",
                    "source_span": "concealed its capability",
                    "confidence": 0.7,
                }
            }
        )
        relation = parse_relationship_response(
            valid,
            source_text="The model concealed its capability during evaluation.",
            target_text="The model performed normally after deployment.",
        )
        self.assertEqual(relation["type"], "contradicts")
        self.assertEqual(relation["direction"], "source_to_target")

        with self.assertRaisesRegex(ValueError, "exact passage quote"):
            parse_relationship_response(
                valid.replace("concealed its capability", "hid its ability"),
                source_text="The model concealed its capability during evaluation.",
                target_text="The model performed normally after deployment.",
            )

    def test_extraction_persists_machine_only_provisional_relationship(self) -> None:
        response = json.dumps(
            {
                "relation": {
                    "type": "contradicts",
                    "direction": "source_to_target",
                    "sign": "negative",
                    "mechanism": "The later deployment observation conflicts with the evaluation behavior.",
                    "source_span": "concealed its capability",
                    "confidence": 0.65,
                }
            }
        )
        with connect(self.database) as connection:
            source_id, target_id = self.seed_pair(connection)
            with patch(
                "ai_safety_map.relationship_extraction.chat_completion",
                return_value=(response, "openai/gpt-oss-120b"),
            ):
                result = extract_pending_relationships(
                    connection,
                    taxonomy_version="1.0.0",
                    model_spec="groq/openai/gpt-oss-120b",
                    providers_path=Path("unused-providers.json"),
                    limit=1,
                )

            self.assertEqual(result["queued"], 1)
            self.assertEqual(result["provisional"], 1)
            candidate = list_relationship_extraction_results(
                connection,
                taxonomy_version="1.0.0",
                status="provisional",
            )[0]
            self.assertEqual(candidate["relationship_type"], "contradicts")
            self.assertEqual(candidate["source"]["evidence_id"], source_id)
            self.assertEqual(candidate["target"]["evidence_id"], target_id)
            self.assertEqual(candidate["returned_model"], "openai/gpt-oss-120b")
            self.assertEqual(
                connection.execute(
                    "SELECT review_status FROM evidence_statements ORDER BY id"
                ).fetchall(),
                [("candidate",), ("candidate",)],
            )
            self.assertEqual(
                connection.execute(
                    "SELECT COUNT(*) FROM evidence_relationships"
                ).fetchone()[0],
                0,
            )
            snapshot = create_graph_snapshot(
                connection,
                taxonomy_version="1.0.0",
            )
            edge = connection.execute(
                """
                SELECT attributes_json
                FROM graph_snapshot_edges
                WHERE snapshot_id = ? AND edge_type = 'provisional:contradicts'
                """,
                (snapshot["snapshot_id"],),
            ).fetchone()
            self.assertIsNotNone(edge)
            self.assertIn('"confidence_calibrated":false', edge[0])
            self.assertIn('"source_published_at":"2025-01-01"', edge[0])

    def test_no_relation_is_persisted_as_a_completed_attempt(self) -> None:
        with connect(self.database) as connection:
            self.seed_pair(connection)
            with patch(
                "ai_safety_map.relationship_extraction.chat_completion",
                return_value=('{"relation": null}', "openai/gpt-oss-120b"),
            ):
                result = extract_pending_relationships(
                    connection,
                    taxonomy_version="1.0.0",
                    model_spec="groq/openai/gpt-oss-120b",
                    providers_path=Path("unused-providers.json"),
                    limit=1,
                )
            self.assertEqual(result["no_relation"], 1)
            self.assertEqual(
                list_relationship_extraction_results(
                    connection,
                    taxonomy_version="1.0.0",
                    status="no_relation",
                )[0]["relationship_type"],
                None,
            )


if __name__ == "__main__":
    unittest.main()
