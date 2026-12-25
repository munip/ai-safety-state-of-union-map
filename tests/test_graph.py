from __future__ import annotations

import tempfile
from pathlib import Path
import unittest

from ai_safety_map.graph import (
    create_graph_snapshot,
    get_graph_snapshot,
    list_graph_snapshots,
)
from ai_safety_map.storage import connect


class GraphSnapshotTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary_directory.name) / "graph.db"

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def seed_graph(self, connection) -> None:
        connection.execute(
            "INSERT INTO taxonomy_versions (version) VALUES ('1.0.0')"
        )
        connection.execute(
            """
            INSERT INTO taxonomy_topics (
                version, topic_id, category, pillar, description, keywords_json
            ) VALUES ('1.0.0', 'sandbagging', 'Sandbagging', 'alignment', '', '[]')
            """
        )
        connection.execute(
            """
            INSERT INTO sources (id, name, organization, evidence_stream, document_type)
            VALUES ('lab', 'Example Lab', 'Example', 'frontier_claim', 'report')
            """
        )
        connection.execute(
            """
            INSERT INTO articles (
                url, canonical_url, source_id, source_name, organization, publisher,
                document_type, evidence_stream, title, published_at, date_source,
                date_quality, content_hash, last_seen_at, summary, first_seen_at,
                retrieved_at
            ) VALUES (
                'https://example.org/report', 'https://example.org/report', 'lab',
                'Example Lab', 'Example', 'Example', 'report', 'frontier_claim',
                'Example report', '2026-01-02', 'page_metadata', 'high', 'hash-1',
                '2026-01-03', 'Summary', '2026-01-03', '2026-01-03'
            )
            """
        )
        connection.execute(
            """
            INSERT INTO evidence_statements (
                article_url, source_hash, statement_type, statement_text,
                char_start, char_end, evidence_stream, taxonomy_version,
                extraction_method
            ) VALUES (
                'https://example.org/report', 'hash-1', 'publisher_claim',
                'The model withheld capability during evaluation.', 0, 54,
                'frontier_claim', '1.0.0', 'test'
            )
            """
        )
        connection.execute(
            """
            INSERT INTO topic_candidates (
                article_url, topic_id, category, pillar, match_count, excerpt,
                taxonomy_version
            ) VALUES (
                'https://example.org/report', 'sandbagging', 'Sandbagging',
                'alignment', 1, 'withheld capability', '1.0.0'
            )
            """
        )

    def test_snapshot_is_persisted_and_projection_hash_is_reproducible(self) -> None:
        with connect(self.database) as connection:
            self.seed_graph(connection)
            first = create_graph_snapshot(
                connection,
                taxonomy_version="1.0.0",
            )
            second = create_graph_snapshot(
                connection,
                taxonomy_version="1.0.0",
            )

            self.assertEqual(first["content_hash"], second["content_hash"])
            self.assertEqual(first["node_count"], 3)
            self.assertEqual(first["edge_count"], 2)
            snapshots = list_graph_snapshots(connection)
            self.assertEqual(len(snapshots), 2)
            self.assertEqual(snapshots[0]["content_hash"], snapshots[1]["content_hash"])
            self.assertEqual(
                connection.execute(
                    "SELECT COUNT(*) FROM graph_snapshot_nodes WHERE snapshot_id = ?",
                    (first["snapshot_id"],),
                ).fetchone()[0],
                3,
            )
            persisted = get_graph_snapshot(connection, first["snapshot_id"])
            self.assertEqual(persisted["node_count"], len(persisted["nodes"]))
            self.assertEqual(persisted["edge_count"], len(persisted["edges"]))

    def test_time_window_excludes_undated_and_out_of_range_articles(self) -> None:
        with connect(self.database) as connection:
            self.seed_graph(connection)
            snapshot = create_graph_snapshot(
                connection,
                taxonomy_version="1.0.0",
                window_start="2027-01-01",
                window_end="2027-12-31",
            )
            self.assertEqual(snapshot["node_count"], 1)
            self.assertEqual(snapshot["edge_count"], 0)

    def test_invalid_time_window_is_rejected(self) -> None:
        with connect(self.database) as connection:
            with self.assertRaisesRegex(ValueError, "must use YYYY-MM-DD"):
                create_graph_snapshot(
                    connection,
                    taxonomy_version="1.0.0",
                    window_start="not-a-date",
                )


if __name__ == "__main__":
    unittest.main()
