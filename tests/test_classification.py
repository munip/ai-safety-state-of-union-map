from __future__ import annotations

import json
from pathlib import Path
import threading
import tempfile
import unittest
from unittest.mock import patch

from ai_safety_map.classification import (
    CLASSIFIER_VERSION,
    classify_pending_passages,
    evaluate_classifications,
    list_classifications,
    parse_classification_response,
)
from ai_safety_map.cli import load_taxonomy
from ai_safety_map.ingest import Article, find_topic_candidates
from ai_safety_map.storage import connect, save_records, save_taxonomy


TAXONOMY_VERSION = "1.1.0"
TOPIC = {
    "id": "monitoring",
    "category": "Monitoring",
    "pillar": "control",
    "description": "Monitoring and oversight of model behavior.",
    "aliases": ["monitoring"],
    "keywords": ["monitor"],
}
PASSAGE = "The study found that monitor failures increased under adversarial pressure."


class PassageClassificationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary_directory.name) / "state.db"
        with connect(self.database) as connection:
            save_taxonomy(connection, TAXONOMY_VERSION, [TOPIC])
            article = Article(
                source_id="example",
                source_name="Example Lab",
                organization="Example Lab",
                evidence_stream="independent_observation",
                document_type="research_report",
                url="https://example.org/monitoring-study",
                canonical_url="https://example.org/monitoring-study",
                title="Monitoring study",
                published_at="2026-01-01",
                updated_at=None,
                model_version=None,
                content_hash="source-hash",
                summary="A monitoring study.",
                text=PASSAGE,
                retrieved_at="2026-01-02T00:00:00+00:00",
                date_source="metadata",
                date_quality="high",
            )
            save_records(connection, [(article, [])], TAXONOMY_VERSION)
            cursor = connection.execute(
                """
                INSERT INTO evidence_statements (
                    article_url, source_hash, statement_type, statement_text,
                    char_start, char_end, evidence_stream, taxonomy_version,
                    extraction_method
                ) VALUES (?, ?, 'observed_measurement', ?, 0, ?, ?, ?, 'test')
                """,
                (
                    article.url,
                    article.content_hash,
                    PASSAGE,
                    len(PASSAGE),
                    article.evidence_stream,
                    TAXONOMY_VERSION,
                ),
            )
            self.evidence_id = int(cursor.lastrowid)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_failed_classification_requires_explicit_retry_and_is_evaluable(self) -> None:
        valid_response = json.dumps(
            {
                "topics": [{"id": "monitoring", "reason": "It reports monitor failures."}],
                "novel_topics": [],
            }
        )
        with connect(self.database) as connection:
            with patch(
                "ai_safety_map.classification.chat_completion",
                side_effect=RuntimeError("HTTP 429"),
            ):
                failed = classify_pending_passages(
                    connection,
                    taxonomy_version=TAXONOMY_VERSION,
                    taxonomy=[TOPIC],
                    model_spec="groq/example-model",
                    providers_path=Path("providers.json"),
                    limit=1,
                )
            self.assertEqual(failed["failed"], 1)
            self.assertEqual(
                list_classifications(
                    connection,
                    taxonomy_version=TAXONOMY_VERSION,
                    status="failed",
                )[0]["last_error"],
                "HTTP 429",
            )

            with patch(
                "ai_safety_map.classification.chat_completion",
                return_value=(valid_response, "example-model"),
            ):
                retried = classify_pending_passages(
                    connection,
                    taxonomy_version=TAXONOMY_VERSION,
                    taxonomy=[TOPIC],
                    model_spec="groq/example-model",
                    providers_path=Path("providers.json"),
                    limit=1,
                    retry_failed=True,
                )
            self.assertEqual(retried["classified"], 1)
            self.assertEqual(retried["failed"], 0)
            rows = list_classifications(
                connection,
                taxonomy_version=TAXONOMY_VERSION,
                status="classified",
            )
            self.assertEqual(rows[0]["topics"][0]["id"], "monitoring")
            self.assertEqual(rows[0]["returned_model"], "example-model")

            metrics = evaluate_classifications(
                connection,
                cases=[
                    {
                        "evidence_statement_id": self.evidence_id,
                        "expected_topic_ids": ["monitoring"],
                    }
                ],
                taxonomy_version=TAXONOMY_VERSION,
                topic_ids=["monitoring"],
            )
        self.assertEqual(metrics["classified_count"], 1)
        self.assertEqual(metrics["per_topic"]["monitoring"]["precision"], 1.0)
        self.assertEqual(metrics["per_topic"]["monitoring"]["recall"], 1.0)
        with connect(self.database) as connection:
            status = connection.execute(
                "SELECT review_status FROM evidence_statements WHERE id = ?",
                (self.evidence_id,),
            ).fetchone()
        self.assertEqual(status[0], "candidate")
        self.assertEqual(CLASSIFIER_VERSION, "passage_multilabel_v1")

    def test_response_rejects_unknown_or_duplicate_taxonomy_ids(self) -> None:
        unknown = json.dumps(
            {"topics": [{"id": "not-a-topic", "reason": "No."}], "novel_topics": []}
        )
        duplicate = json.dumps(
            {
                "topics": [
                    {"id": "monitoring", "reason": "First."},
                    {"id": "monitoring", "reason": "Second."},
                ],
                "novel_topics": [],
            }
        )
        for content in (unknown, duplicate):
            with self.subTest(content=content), self.assertRaises(ValueError):
                parse_classification_response(
                    content,
                    taxonomy_ids={"monitoring"},
                )

    def test_pending_passages_can_be_classified_concurrently(self) -> None:
        valid_response = json.dumps(
            {
                "topics": [{"id": "monitoring", "reason": "It reports monitor failures."}],
                "novel_topics": [],
            }
        )
        with connect(self.database) as connection:
            for index in range(1, 3):
                connection.execute(
                    """
                    INSERT INTO evidence_statements (
                        article_url, source_hash, statement_type, statement_text,
                        char_start, char_end, evidence_stream, taxonomy_version,
                        extraction_method
                    ) VALUES (?, 'source-hash', 'observed_measurement', ?, ?, ?, ?,
                              ?, 'test')
                    """,
                    (
                        "https://example.org/monitoring-study",
                        PASSAGE,
                        index * len(PASSAGE),
                        (index + 1) * len(PASSAGE),
                        "independent_observation",
                        TAXONOMY_VERSION,
                    ),
                )
            simultaneous_requests = threading.Barrier(3)

            def classify_request(*_args, **_kwargs):
                simultaneous_requests.wait(timeout=5)
                return valid_response, "example-model"

            with patch(
                "ai_safety_map.classification.chat_completion",
                side_effect=classify_request,
            ):
                result = classify_pending_passages(
                    connection,
                    taxonomy_version=TAXONOMY_VERSION,
                    taxonomy=[TOPIC],
                    model_spec="groq/example-model",
                    providers_path=Path("providers.json"),
                    limit=3,
                    workers=3,
                )

            self.assertEqual(result["classified"], 3)
            self.assertEqual(result["failed"], 0)
            statuses = connection.execute(
                """
                SELECT status, COUNT(*) FROM passage_classifications
                GROUP BY status
                """
            ).fetchall()
            self.assertEqual(statuses, [("classified", 3)])

    def test_gap_analysis_probe_phrases_match_taxonomy_topics(self) -> None:
        _, taxonomy = load_taxonomy(Path("data/taxonomy.json"))
        probes = {
            "AI swarms are starting to pose indirect takeover risk": {
                "swarm-misalignment",
            },
            "models colluded with untrusted monitors": {"collusion"},
            "recent frontier models are reward hacking": {"reward-hacking"},
            "alignment faking and sandbagging": {"alignment-faking", "sandbagging"},
            "agents keep disabling monitoring": {"agent-oversight"},
            "Eval-production behavior gaps in agent safety and role of eval-awareness": {
                "distribution-shift",
                "benchmark-design",
            },
            "OpenAI agents keep disabling monitoring": {"agent-oversight"},
            "What affects chain-of-thought monitorability across model lifecycle": {
                "cot-monitorability",
            },
            "Towards training-time mitigations for alignment faking in RL": {
                "alignment-faking",
            },
        }
        for phrase, expected_topics in probes.items():
            with self.subTest(phrase=phrase):
                matched = {
                    str(candidate["topic_id"])
                    for candidate in find_topic_candidates(phrase, taxonomy)
                }
                self.assertTrue(expected_topics.issubset(matched))


if __name__ == "__main__":
    unittest.main()
