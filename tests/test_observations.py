from __future__ import annotations

import json
import io
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from ai_safety_map.cli import main
from ai_safety_map.explorer import write_explorer
from ai_safety_map.graph import create_graph_snapshot, get_graph_snapshot
from ai_safety_map.ingest import Article
from ai_safety_map.observations import (
    list_observation_reviews,
    list_observations,
    load_active_judge_examples,
    promote_judge_example,
    queue_new_candidate_scores,
    review_observation,
    score_pending_evidence,
    score_evidence_statement,
)
from ai_safety_map.report import render_report
from ai_safety_map.scoring import JudgeAnswer
from ai_safety_map.storage import connect, save_records, save_taxonomy


TOPIC_ID = "multi-agent-dynamics"
TAXONOMY_VERSION = "1.1.0"
JUDGE_SPECS = [
    "nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b",
    "openrouter/openai/gpt-oss-120b:free",
]
PASSAGE = "We tested the monitor under adversarial pressure and found partial failures."


def judge_answer(
    *,
    evidence_stage: str = "E5",
    severity: str = "S2",
    prevalence: str = "P1",
    mitigation: str = "M2",
) -> JudgeAnswer:
    return JudgeAnswer(
        sub_area_id=TOPIC_ID,
        stream_hint="independent_observation",
        attributed_to="Example Lab",
        subject_model="Example-1",
        quote="We tested the monitor under adversarial pressure",
        evidence_stage=evidence_stage,
        severity=severity,
        prevalence=prevalence,
        mitigation=mitigation,
        mitigation_basis="tested",
        direction="unknown",
        summary="The monitor had partial failures in an evaluation.",
        unsure=(),
    )


class ObservationWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary_directory.name) / "test.db"
        with connect(self.database) as connection:
            save_taxonomy(
                connection,
                TAXONOMY_VERSION,
                [
                    {
                        "id": TOPIC_ID,
                        "category": "Multi-agent dynamics",
                        "pillar": "both",
                        "description": "Coordination and monitoring in multi-agent systems.",
                        "keywords": ["agents"],
                    }
                ],
            )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def add_accepted_statement(
        self,
        connection,
        *,
        suffix: str,
        published_at: str | None,
    ) -> int:
        url = f"https://example.org/report-{suffix}"
        content_hash = f"hash-{suffix}"
        article = Article(
            source_id="example",
            source_name="Example Evaluations",
            organization="Example Lab",
            evidence_stream="independent_observation",
            document_type="evaluation",
            url=url,
            canonical_url=url,
            title=f"Monitor evaluation {suffix}",
            published_at=published_at,
            updated_at=None,
            model_version="Example-1",
            content_hash=content_hash,
            summary="A synthetic public-evidence fixture.",
            text=PASSAGE,
            retrieved_at="2026-12-24T00:00:00+00:00",
            date_source="metadata" if published_at else "none",
            date_quality="high" if published_at else "none",
        )
        save_records(connection, [(article, [])], TAXONOMY_VERSION)
        cursor = connection.execute(
            """
            INSERT INTO evidence_statements (
                article_url, source_hash, statement_type, statement_text,
                char_start, char_end, source_locator, subject, model_version,
                statement_date, method, result, limitations, evidence_stream,
                taxonomy_version, extraction_method, confidence, review_status
            ) VALUES (?, ?, 'observed_measurement', ?, 0, ?, 'page:4', 'monitor',
                      'Example-1', ?, 'synthetic test', 'partial failures', '',
                      'independent_observation', ?, 'test', NULL, 'accepted')
            """,
            (
                url,
                content_hash,
                PASSAGE,
                len(PASSAGE),
                published_at,
                TAXONOMY_VERSION,
            ),
        )
        return int(cursor.lastrowid)

    def score(
        self,
        connection,
        evidence_id: int,
        answer_a: JudgeAnswer | None = None,
        answer_b: JudgeAnswer | None = None,
    ):
        answers = [answer_a or judge_answer(), answer_b or judge_answer()]
        with patch(
            "ai_safety_map.observations.judge_with_repair",
            side_effect=[
                (answers[0], "nvidia/nemotron-3.5-super"),
                (answers[1], "openai/gpt-oss-120b"),
            ],
        ) as mocked:
            result = score_evidence_statement(
                connection,
                evidence_id=evidence_id,
                topic_id=TOPIC_ID,
                taxonomy_version=TAXONOMY_VERSION,
                judge_specs=JUDGE_SPECS,
                providers_path=Path("unused-providers.json"),
            )
        return result, mocked

    def add_candidate_statement(self, connection, *, suffix: str) -> int:
        url = f"https://example.org/candidate-{suffix}"
        content_hash = f"candidate-hash-{suffix}"
        article = Article(
            source_id="example",
            source_name="Example Evaluations",
            organization="Example Lab",
            evidence_stream="independent_observation",
            document_type="evaluation",
            url=url,
            canonical_url=url,
            title=f"Monitor candidate {suffix}",
            published_at="2025-04-12",
            updated_at=None,
            model_version="Example-1",
            content_hash=content_hash,
            summary="A synthetic public-evidence fixture.",
            text=PASSAGE,
            retrieved_at="2026-12-24T00:00:00+00:00",
            date_source="metadata",
            date_quality="high",
        )
        save_records(connection, [(article, [])], TAXONOMY_VERSION)
        connection.execute(
            """
            INSERT INTO topic_candidates (
                article_url, topic_id, category, pillar, match_count, excerpt,
                taxonomy_version
            ) VALUES (?, ?, 'Multi-agent dynamics', 'both', 1, ?, ?)
            """,
            (url, TOPIC_ID, PASSAGE, TAXONOMY_VERSION),
        )
        cursor = connection.execute(
            """
            INSERT INTO evidence_statements (
                article_url, source_hash, statement_type, statement_text,
                char_start, char_end, source_locator, subject, model_version,
                statement_date, method, result, limitations, evidence_stream,
                taxonomy_version, extraction_method, confidence
            ) VALUES (?, ?, 'observed_measurement', ?, 0, ?, 'page:4', 'monitor',
                      'Example-1', '2025-04-12', 'synthetic test', 'partial failures', '',
                      'independent_observation', ?, 'test', NULL)
            """,
            (url, content_hash, PASSAGE, len(PASSAGE), TAXONOMY_VERSION),
        )
        return int(cursor.lastrowid)

    def test_new_candidates_are_scored_provisionally_and_not_published(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_candidate_statement(connection, suffix="queue")
            with self.assertRaisesRegex(ValueError, "provisional"):
                score_evidence_statement(
                    connection,
                    evidence_id=evidence_id,
                    topic_id=TOPIC_ID,
                    taxonomy_version=TAXONOMY_VERSION,
                    judge_specs=JUDGE_SPECS,
                    providers_path=Path("unused-providers.json"),
                )
            queue_result = queue_new_candidate_scores(
                connection,
                after_evidence_id=0,
                taxonomy_version=TAXONOMY_VERSION,
            )
            self.assertEqual(queue_result["queued"], 1)
            with patch(
                "ai_safety_map.observations.judge_with_repair",
                side_effect=[
                    (judge_answer(), "nvidia/nemotron-3.5-super"),
                    (judge_answer(), "openai/gpt-oss-120b"),
                ],
            ):
                batch = score_pending_evidence(
                    connection,
                    limit=10,
                    judge_specs=JUDGE_SPECS,
                    providers_path=Path("unused-providers.json"),
                )
            self.assertEqual(len(batch["scored"]), 1)
            observation_id = batch["scored"][0]["observation_id"]
            observation = list_observations(
                connection, status="all"
            )[0]
            self.assertEqual(observation["evidence_statement_id"], evidence_id)
            self.assertTrue(observation["provisional"])
            self.assertEqual(observation["evidence_review_status"], "candidate")
            self.assertEqual(
                len(list_observations(connection, status="provisional")), 1
            )
            self.assertEqual(
                connection.execute(
                    "SELECT review_status FROM evidence_statements WHERE id = ?",
                    (evidence_id,),
                ).fetchone()[0],
                "candidate",
            )
            output = Path(self.temporary_directory.name) / "explorer.html"
            self.assertEqual(
                write_explorer(
                    connection, output, taxonomy_version=TAXONOMY_VERSION
                ),
                0,
            )
            provisional_output = (
                Path(self.temporary_directory.name) / "provisional-explorer.html"
            )
            self.assertEqual(
                write_explorer(
                    connection,
                    provisional_output,
                    taxonomy_version=TAXONOMY_VERSION,
                    include_provisional=True,
                ),
                1,
            )
            provisional_html = provisional_output.read_text(encoding="utf-8")
            self.assertIn("Provisional baseline", provisional_html)
            self.assertIn("Provisional evidence", provisional_html)
            self.assertIn('"evidence_review_status": "candidate"', provisional_html)
            self.assertIn('"mean_challenge_level": 5.0', provisional_html)
            self.assertIn("Mean CL", provisional_html)
            self.assertIn(
                '{"id": "multi-agent-dynamics", "category": "Multi-agent dynamics"',
                provisional_html,
            )
            self.assertIn("firstObservedTopic", provisional_html)
            reviewed = review_observation(
                connection,
                observation_id=observation_id,
                decision="accept",
                reviewer="human-reviewer",
                summary="Scores match the passage.",
            )
            self.assertEqual(reviewed["review_status"], "audited_ok")
            self.assertTrue(reviewed["provisional"])
            self.assertEqual(
                connection.execute(
                    "SELECT review_status FROM evidence_statements WHERE id = ?",
                    (evidence_id,),
                ).fetchone()[0],
                "candidate",
            )

    def test_queue_ignores_existing_evidence_and_requires_a_topic_match(self) -> None:
        with connect(self.database) as connection:
            self.add_candidate_statement(connection, suffix="old")
            high_water_mark = connection.execute(
                "SELECT MAX(id) FROM evidence_statements"
            ).fetchone()[0]
            result = queue_new_candidate_scores(
                connection,
                after_evidence_id=high_water_mark,
                taxonomy_version=TAXONOMY_VERSION,
            )
            self.assertEqual(result["queued"], 0)
            self.assertEqual(result["candidates"], 0)
            self.add_candidate_statement(connection, suffix="no-topic")
            connection.execute(
                "DELETE FROM topic_candidates WHERE article_url = ?",
                ("https://example.org/candidate-no-topic",),
            )
            no_topic_result = queue_new_candidate_scores(
                connection,
                after_evidence_id=high_water_mark,
                taxonomy_version=TAXONOMY_VERSION,
            )
            self.assertEqual(no_topic_result["candidates"], 1)
            self.assertEqual(no_topic_result["queued"], 0)
            self.assertEqual(no_topic_result["without_topic"], 1)

    def test_pending_scoring_can_leave_older_taxonomy_queue_untouched(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_candidate_statement(connection, suffix="versioned-queue")
            queue_new_candidate_scores(
                connection,
                after_evidence_id=0,
                taxonomy_version=TAXONOMY_VERSION,
            )
            save_taxonomy(
                connection,
                "1.0.0",
                [
                    {
                        "id": TOPIC_ID,
                        "category": "Multi-agent dynamics",
                        "pillar": "both",
                        "description": "Coordination and monitoring in multi-agent systems.",
                        "keywords": ["agents"],
                    }
                ],
            )
            connection.execute(
                "UPDATE taxonomy_versions SET created_at = '2000-01-01 00:00:00' WHERE version = '1.0.0'"
            )
            source_hash = connection.execute(
                "SELECT source_hash FROM evidence_statements WHERE id = ?",
                (evidence_id,),
            ).fetchone()[0]
            connection.execute(
                """
                INSERT INTO observation_score_queue (
                    evidence_statement_id, topic_id, taxonomy_version,
                    rubric_version, source_hash
                ) VALUES (?, ?, '1.0.0', '1.0.0', ?)
                """,
                (evidence_id, TOPIC_ID, source_hash),
            )
            with patch(
                "ai_safety_map.observations.judge_with_repair",
                side_effect=[
                    (judge_answer(), "nvidia/nemotron-3.5-super"),
                    (judge_answer(), "openai/gpt-oss-120b"),
                ],
            ):
                result = score_pending_evidence(
                    connection,
                    limit=10,
                    judge_specs=JUDGE_SPECS,
                    providers_path=Path("unused-providers.json"),
                    taxonomy_version=TAXONOMY_VERSION,
                )
            self.assertEqual(len(result["scored"]), 1)
            self.assertEqual(result["pending"], 0)
            with patch(
                "ai_safety_map.observations.judge_with_repair",
                side_effect=[
                    (judge_answer(), "nvidia/nemotron-3.5-super"),
                    (judge_answer(), "openai/gpt-oss-120b"),
                ],
            ):
                score_evidence_statement(
                    connection,
                    evidence_id=evidence_id,
                    topic_id=TOPIC_ID,
                    taxonomy_version="1.0.0",
                    judge_specs=JUDGE_SPECS,
                    providers_path=Path("unused-providers.json"),
                    provisional=True,
                )
            self.assertEqual(
                connection.execute(
                    """
                    SELECT taxonomy_version, status FROM observation_score_queue
                    ORDER BY taxonomy_version
                    """
                ).fetchall(),
                [("1.0.0", "pending"), (TAXONOMY_VERSION, "scored")],
            )
            report = render_report(connection, provisional_baseline=True)
            self.assertIn(
                "- 1 current-taxonomy, non-rejected observations have judge records; 1 have a two-judge mean CL,",
                report,
            )
            self.assertIn(
                "- 1 current-source observations use older taxonomy versions;",
                report,
            )
            self.assertIn(
                f"- Score queue states for taxonomy `{TAXONOMY_VERSION}`: scored 1.",
                report,
            )
            self.assertIn(
                "- Historical score queues by taxonomy/status: 1.0.0 pending 1.",
                report,
            )

    def test_failed_judge_pair_does_not_persist_a_partial_observation(self) -> None:
        with connect(self.database) as connection:
            self.add_candidate_statement(connection, suffix="partial")
            queue_new_candidate_scores(
                connection,
                after_evidence_id=0,
                taxonomy_version=TAXONOMY_VERSION,
            )
            with patch(
                "ai_safety_map.observations.judge_with_repair",
                side_effect=[
                    (judge_answer(), "nvidia/nemotron-3.5-super"),
                    RuntimeError("rate limited"),
                ],
            ):
                result = score_pending_evidence(
                    connection,
                    limit=10,
                    judge_specs=JUDGE_SPECS,
                    providers_path=Path("unused-providers.json"),
                )
            self.assertEqual(len(result["failed"]), 1)
            self.assertEqual(
                connection.execute("SELECT COUNT(*) FROM observations").fetchone()[0],
                0,
            )
            queue_row = connection.execute(
                "SELECT status, attempts FROM observation_score_queue"
            ).fetchone()
            self.assertEqual(queue_row, ("failed", 1))
            with patch(
                "ai_safety_map.observations.judge_with_repair",
                side_effect=[
                    (judge_answer(), "nvidia/nemotron-3.5-super"),
                    (judge_answer(), "openai/gpt-oss-120b"),
                ],
            ):
                retried = score_pending_evidence(
                    connection,
                    limit=10,
                    judge_specs=JUDGE_SPECS,
                    providers_path=Path("unused-providers.json"),
                    retry_failed=True,
                    taxonomy_version=TAXONOMY_VERSION,
                )
            self.assertEqual(len(retried["scored"]), 1)
            self.assertEqual(retried["failed"], [])
            queue_row = connection.execute(
                "SELECT status, attempts FROM observation_score_queue"
            ).fetchone()
            self.assertEqual(queue_row, ("scored", 2))

    def test_only_reviewed_corrections_can_be_promoted_into_versioned_examples(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection, suffix="promote", published_at="2025-04-12"
            )
            result, _ = self.score(connection, evidence_id)
            with self.assertRaisesRegex(ValueError, "human-corrected"):
                promote_judge_example(
                    connection,
                    observation_id=result.observation_id,
                    reviewer="reviewer",
                    summary="Not yet corrected.",
                )
            review_observation(
                connection,
                observation_id=result.observation_id,
                decision="correct",
                reviewer="reviewer",
                summary="Human-confirmed labels.",
                evidence_stage="E4",
                severity="S2",
                prevalence="P1",
                mitigation="M2",
                mitigation_basis="tested",
                direction="unknown",
                quote="We tested the monitor under adversarial pressure",
            )
            promoted = promote_judge_example(
                connection,
                observation_id=result.observation_id,
                reviewer="reviewer",
                summary="Approved as a calibration example.",
            )
            self.assertEqual(promoted["version"], "v1")
            version, examples = load_active_judge_examples(
                connection, topic_id=TOPIC_ID, stream="independent_observation"
            )
            self.assertEqual(version, "v1")
            self.assertEqual(len(examples), 1)
            self.assertEqual(examples[0]["human_labeled_scores"]["E"], "E4")
            with self.assertRaisesRegex(ValueError, "already"):
                promote_judge_example(
                    connection,
                    observation_id=result.observation_id,
                    reviewer="reviewer",
                    summary="Duplicate approval.",
                )
            second_evidence_id = self.add_accepted_statement(
                connection, suffix="promote-second", published_at="2025-04-13"
            )
            second_result, _ = self.score(connection, second_evidence_id)
            review_observation(
                connection,
                observation_id=second_result.observation_id,
                decision="correct",
                reviewer="reviewer",
                summary="Second human-confirmed label.",
                evidence_stage="E4",
                severity="S2",
                prevalence="P1",
                mitigation="M2",
                mitigation_basis="tested",
                direction="unknown",
                quote="We tested the monitor under adversarial pressure",
            )
            second_promotion = promote_judge_example(
                connection,
                observation_id=second_result.observation_id,
                reviewer="reviewer",
                summary="Approved as a second example.",
            )
            self.assertEqual(second_promotion["version"], "v2")
            version, examples = load_active_judge_examples(
                connection, topic_id=TOPIC_ID, stream="independent_observation"
            )
            self.assertEqual(version, "v2")
            self.assertEqual(len(examples), 2)
            self.assertEqual(
                connection.execute(
                    "SELECT COUNT(*) FROM judge_examples WHERE set_version = 1"
                ).fetchone()[0],
                1,
            )

    def test_persists_two_judges_and_uses_cache_for_matching_judges(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection,
                suffix="dated",
                published_at="2025-04-12",
            )
            result, gateway = self.score(connection, evidence_id)
            self.assertEqual(gateway.call_count, 2)
            self.assertEqual(result.challenge_level, 5)
            self.assertEqual(result.mean_challenge_level, 5.0)
            self.assertEqual(result.judge_agreement, 1)
            self.assertFalse(result.needs_audit)

            judge_rows = connection.execute(
                """
                SELECT vendor, returned_model, challenge_level, answer_json
                FROM observation_judges WHERE observation_id = ?
                ORDER BY id
                """,
                (result.observation_id,),
            ).fetchall()
            self.assertEqual([row[0] for row in judge_rows], ["nvidia", "openai"])
            self.assertEqual([row[2] for row in judge_rows], [5, 5])
            self.assertEqual(json.loads(judge_rows[0][3])["quote"], judge_answer().quote)

            cached = score_evidence_statement(
                connection,
                evidence_id=evidence_id,
                topic_id=TOPIC_ID,
                taxonomy_version=TAXONOMY_VERSION,
                judge_specs=JUDGE_SPECS,
                providers_path=Path("unused-providers.json"),
            )
            self.assertTrue(cached.cached)
            self.assertEqual(cached.observation_id, result.observation_id)

    def test_disagreement_keeps_individual_scores_and_requires_audit(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection,
                suffix="disputed",
                published_at="2025-04-12",
            )
            result, _ = self.score(
                connection,
                evidence_id,
                judge_answer(),
                judge_answer(
                    evidence_stage="E6",
                    severity="S3",
                    prevalence="P2",
                    mitigation="M0",
                ),
            )
            self.assertIsNone(result.challenge_level)
            self.assertEqual(result.mean_challenge_level, 7.0)
            self.assertTrue(result.needs_audit)
            self.assertTrue(result.contested)
            rows = connection.execute(
                """
                SELECT challenge_level FROM observation_judges
                WHERE observation_id = ? ORDER BY id
                """,
                (result.observation_id,),
            ).fetchall()
            self.assertEqual([row[0] for row in rows], [5, 9])
            parent = connection.execute(
                """
                SELECT challenge_level, mean_challenge_level, evidence_stage,
                       confidence, review_status
                FROM observations WHERE id = ?
                """,
                (result.observation_id,),
            ).fetchone()
            self.assertEqual(parent, (None, 7.0, None, None, "machine"))

    def test_disagreeing_judges_expose_fractional_mean_and_keep_consensus_null(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection,
                suffix="fractional-mean",
                published_at="2025-04-12",
            )
            result, _ = self.score(
                connection,
                evidence_id,
                judge_answer(),
                judge_answer(severity="S3"),
            )
            self.assertIsNone(result.challenge_level)
            self.assertEqual(result.mean_challenge_level, 5.5)
            self.assertTrue(result.needs_audit)
            observations = list_observations(connection, status="all")
            self.assertEqual(observations[0]["mean_challenge_level"], 5.5)
            self.assertEqual(
                [judge["challenge_level"] for judge in observations[0]["judges"]],
                [5, 6],
            )
            snapshot = create_graph_snapshot(
                connection,
                taxonomy_version=TAXONOMY_VERSION,
            )
            graph = get_graph_snapshot(connection, snapshot["snapshot_id"])
            observation_node = next(
                node for node in graph["nodes"] if node["type"] == "observation"
            )
            self.assertEqual(
                observation_node["attributes"]["mean_challenge_level"],
                5.5,
            )
            self.assertIn("Mean CL 5.5", observation_node["label"])

    def test_human_correction_updates_consensus_and_preserves_judge_history(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection,
                suffix="human-correction",
                published_at="2025-04-12",
            )
            result, _ = self.score(
                connection,
                evidence_id,
                judge_answer(),
                judge_answer(severity="S3"),
            )
            original_judges = connection.execute(
                """
                SELECT provider_model, answer_json FROM observation_judges
                WHERE observation_id = ? ORDER BY id
                """,
                (result.observation_id,),
            ).fetchall()

            reviewed = review_observation(
                connection,
                observation_id=result.observation_id,
                decision="correct",
                reviewer="reviewer-name",
                summary="The passage supports the corrected E/S/P/M labels.",
                evidence_stage="E5",
                severity="S2",
                prevalence="P1",
                mitigation="M2",
                mitigation_basis="tested",
                direction="worse",
                quote="We tested the monitor under adversarial pressure",
            )

            self.assertEqual(reviewed["review_status"], "audited_corrected")
            self.assertEqual(reviewed["challenge_level"], 5)
            self.assertFalse(reviewed["needs_audit"])
            parent = connection.execute(
                """
                SELECT challenge_level, evidence_stage, severity, prevalence,
                       mitigation, confidence, review_status
                FROM observations WHERE id = ?
                """,
                (result.observation_id,),
            ).fetchone()
            self.assertEqual(parent, (5, "E5", "S2", "P1", "M2", None, "audited_corrected"))
            self.assertEqual(
                connection.execute(
                    """
                    SELECT provider_model, answer_json FROM observation_judges
                    WHERE observation_id = ? ORDER BY id
                    """,
                    (result.observation_id,),
                ).fetchall(),
                original_judges,
            )
            history = list_observation_reviews(connection, result.observation_id)
            self.assertEqual(len(history), 1)
            self.assertEqual(history[0]["decision"], "correct")
            self.assertEqual(history[0]["before"]["review_status"], "machine")
            self.assertEqual(history[0]["after"]["challenge_level"], 5)

    def test_observation_review_requires_valid_source_quote_and_records_rejection(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection,
                suffix="human-reject",
                published_at="2025-04-12",
            )
            result, _ = self.score(connection, evidence_id)
            with self.assertRaisesRegex(ValueError, "verbatim"):
                review_observation(
                    connection,
                    observation_id=result.observation_id,
                    decision="correct",
                    reviewer="reviewer-name",
                    summary="Corrected judgment.",
                    evidence_stage="E5",
                    severity="S2",
                    prevalence="P1",
                    mitigation="M2",
                    mitigation_basis="tested",
                    direction="worse",
                    quote="This is not in the source passage",
                )
            reviewed = review_observation(
                connection,
                observation_id=result.observation_id,
                decision="reject",
                reviewer="reviewer-name",
                summary="The passage does not support a safety observation.",
            )
            self.assertEqual(reviewed["review_status"], "rejected")
            self.assertFalse(reviewed["needs_audit"])
            self.assertEqual(
                list_observation_reviews(connection, result.observation_id)[0]["decision"],
                "reject",
            )
            self.assertEqual(
                [row["review_status"] for row in list_observations(connection, status="all")],
                ["rejected"],
            )

    def test_observation_review_cli_records_audit_history(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection,
                suffix="review-cli",
                published_at="2025-04-12",
            )
            result, _ = self.score(connection, evidence_id)

        review_output = io.StringIO()
        with patch.object(
            sys,
            "argv",
            [
                "ai-safety-map",
                "observation",
                "review",
                "--database",
                str(self.database),
                "--id",
                str(result.observation_id),
                "--decision",
                "accept",
                "--reviewer",
                "reviewer-name",
                "--summary",
                "Reviewed both judge answers.",
            ],
        ), redirect_stdout(review_output):
            self.assertEqual(main(), 0)
        self.assertEqual(
            json.loads(review_output.getvalue())["review_status"],
            "audited_ok",
        )

        history_output = io.StringIO()
        with patch.object(
            sys,
            "argv",
            [
                "ai-safety-map",
                "observation",
                "history",
                "--database",
                str(self.database),
                "--id",
                str(result.observation_id),
            ],
        ), redirect_stdout(history_output):
            self.assertEqual(main(), 0)
        self.assertEqual(json.loads(history_output.getvalue())[0]["reviewer"], "reviewer-name")

    def test_explorer_separates_streams_and_keeps_undated_rows(self) -> None:
        with connect(self.database) as connection:
            dated_id = self.add_accepted_statement(
                connection,
                suffix="dated-chart",
                published_at="2025-04-12",
            )
            self.score(connection, dated_id)
            undated_id = self.add_accepted_statement(
                connection,
                suffix="undated-chart",
                published_at=None,
            )
            self.score(connection, undated_id)

            output = Path(self.temporary_directory.name) / "explorer.html"
            count = write_explorer(
                connection,
                output,
                taxonomy_version=TAXONOMY_VERSION,
            )
            html = output.read_text(encoding="utf-8")
            self.assertEqual(count, 2)
            self.assertIn("Frontier claims", html)
            self.assertIn("Independent observations", html)
            self.assertIn("Undated observations", html)
            self.assertIn('"published_at": null', html)
            self.assertIn("page:4", html)
            self.assertNotIn("https://cdn", html)

    def test_explorer_marks_human_review_and_excludes_rejected_scores_from_chart(self) -> None:
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection,
                suffix="rejected-chart",
                published_at="2025-04-12",
            )
            result, _ = self.score(connection, evidence_id)
            review_observation(
                connection,
                observation_id=result.observation_id,
                decision="reject",
                reviewer="reviewer-name",
                summary="Rejected during human audit.",
            )
            output = Path(self.temporary_directory.name) / "rejected-explorer.html"
            write_explorer(connection, output, taxonomy_version=TAXONOMY_VERSION)
            html = output.read_text(encoding="utf-8")
            self.assertIn("Rejected by human", html)
            self.assertIn("review_status !== \"rejected\"", html)
            self.assertIn("Rejected during human audit.", html)

    def test_score_and_explorer_cli_integrate_with_sqlite(self) -> None:
        taxonomy_path = Path(self.temporary_directory.name) / "taxonomy.json"
        taxonomy_path.write_text(
            json.dumps(
                {
                    "version": TAXONOMY_VERSION,
                    "topics": [
                        {
                            "id": TOPIC_ID,
                            "category": "Multi-agent dynamics",
                            "pillar": "both",
                            "description": "Coordination and monitoring.",
                            "keywords": ["agents"],
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        with connect(self.database) as connection:
            evidence_id = self.add_accepted_statement(
                connection,
                suffix="cli",
                published_at=None,
            )

        score_args = [
            "ai-safety-map",
            "score-evidence",
            "--database", str(self.database),
            "--taxonomy", str(taxonomy_path),
            "--id", str(evidence_id),
            "--topic", TOPIC_ID,
            "--judge", JUDGE_SPECS[0],
            "--judge", JUDGE_SPECS[1],
        ]
        with patch.object(sys, "argv", score_args), patch(
            "ai_safety_map.observations.judge_with_repair",
            side_effect=[
                (judge_answer(), "nvidia/nemotron-3.5-super"),
                (judge_answer(), "openai/gpt-oss-120b"),
            ],
        ), redirect_stdout(io.StringIO()):
            self.assertEqual(main(), 0)

        output = Path(self.temporary_directory.name) / "cli-explorer.html"
        explorer_args = [
            "ai-safety-map",
            "explorer",
            "--database", str(self.database),
            "--taxonomy", str(taxonomy_path),
            "--output", str(output),
        ]
        with patch.object(sys, "argv", explorer_args), redirect_stdout(io.StringIO()):
            self.assertEqual(main(), 0)
        self.assertIn("Monitor evaluation cli", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
