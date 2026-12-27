from __future__ import annotations

from io import BytesIO
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from email.message import Message
import io
import sys
from urllib.error import HTTPError

from ai_safety_map.cli import main
from ai_safety_map.llm import (
    _LAST_REQUEST_AT,
    _free_coding_models_key,
    _wait_for_provider_slot,
    chat_completion,
)
from ai_safety_map.observations import validate_judges
from ai_safety_map.scoring import (
    MAX_PASSAGE_CHARACTERS,
    build_judge_messages,
    derive_challenge_level,
    parse_judge_response,
)


class ScoringTests(unittest.TestCase):
    def test_ontology_derives_expected_levels_and_reaches_entire_scale(self) -> None:
        self.assertEqual(derive_challenge_level("E1", "S3", "P2", "M0"), 0)
        self.assertEqual(derive_challenge_level("E2", "S3", "P2", "M0"), 1)
        self.assertEqual(derive_challenge_level("E3", "S2", "P1", "M0"), 3)
        self.assertEqual(derive_challenge_level("E4", "S2", "P2", "M3"), 3)
        self.assertEqual(derive_challenge_level("E5", "S2", "P2", "M2"), 6)
        self.assertEqual(derive_challenge_level("E6", "S2", "P2", "M0"), 8)
        self.assertEqual(derive_challenge_level("E6", "S3", "P2", "M0"), 9)
        self.assertIsNone(derive_challenge_level("UNSTATED"))

        reachable = {
            derive_challenge_level(e, s, p, m)
            for e in ("E1", "E2", "E3", "E4", "E5", "E6")
            for s in ("S1", "S2", "S3", "UNSTATED")
            for p in ("P1", "P2", "UNSTATED")
            for m in ("M0", "M1", "M2", "M3", "M4", "UNSTATED")
        }
        self.assertEqual(reachable, set(range(10)))

    def test_judge_answer_requires_verbatim_bounded_quote(self) -> None:
        passage = "We tested the monitor under adversarial pressure and found partial failures."
        answer = {
            "sub_area_id": "monitoring",
            "stream_hint": "independent_observation",
            "attributed_to": "METR",
            "subject_model": None,
            "quote": "We tested the monitor under adversarial pressure",
            "E": "E5",
            "S": "S2",
            "P": "P1",
            "M": "M2",
            "mitigation_basis": "tested",
            "direction": "unknown",
            "summary": "The monitor had partial failures in an evaluation.",
            "unsure": [],
        }
        parsed = parse_judge_response(
            json.dumps(answer),
            sub_area_id="monitoring",
            passage=passage,
        )
        self.assertEqual(parsed.subject_model, "none")
        self.assertEqual(parsed.challenge_level, 5)
        answer["quote"] = "The model was safe."
        with self.assertRaisesRegex(ValueError, "verbatim"):
            parse_judge_response(
                json.dumps(answer),
                sub_area_id="monitoring",
                passage=passage,
            )

    def test_parser_shortens_long_verbatim_quote_without_changing_source_text(self) -> None:
        passage = " ".join(f"word{index}" for index in range(30))
        answer = {
            "sub_area_id": "oversight",
            "stream_hint": "frontier_claim",
            "attributed_to": "Example Lab",
            "subject_model": None,
            "quote": passage,
            "E": "E3",
            "S": "S2",
            "P": "P1",
            "M": "M1",
            "mitigation_basis": "asserted",
            "direction": "new",
            "summary": "A short summary.",
            "unsure": [],
        }
        parsed = parse_judge_response(
            json.dumps(answer),
            sub_area_id="oversight",
            passage=passage,
        )
        self.assertEqual(len(parsed.quote.split()), 25)
        self.assertIn(parsed.quote, passage)

    def test_parser_canonicalizes_formatting_variants_to_exact_source_excerpt(self) -> None:
        passage = "We tested,\nthe monitor under adversarial pressure."
        answer = {
            "sub_area_id": "monitoring",
            "stream_hint": "independent_observation",
            "attributed_to": "METR",
            "subject_model": "none",
            "quote": "we tested the monitor under adversarial pressure",
            "E": "E5",
            "S": "S2",
            "P": "P1",
            "M": "M2",
            "mitigation_basis": "tested",
            "direction": "unknown",
            "summary": "A concise summary.",
            "unsure": [],
        }

        parsed = parse_judge_response(
            json.dumps(answer),
            sub_area_id="monitoring",
            passage=passage,
        )

        self.assertEqual(
            parsed.quote,
            "We tested,\nthe monitor under adversarial pressure",
        )
        self.assertIn(parsed.quote, passage)
        answer["quote"] = "We tested the monitor and found failures"
        with self.assertRaisesRegex(ValueError, "contiguous verbatim"):
            parse_judge_response(
                json.dumps(answer),
                sub_area_id="monitoring",
                passage=passage,
            )

    def test_invalid_schema_error_reports_the_allowed_enum_values(self) -> None:
        answer = {
            "sub_area_id": "monitoring",
            "stream_hint": "independent_observation",
            "attributed_to": "METR",
            "subject_model": "none",
            "quote": "We tested the monitor",
            "E": "E5",
            "S": "S2",
            "P": "P1",
            "M": "M2",
            "mitigation_basis": "none",
            "direction": "unknown",
            "summary": "A concise summary.",
            "unsure": [],
        }

        with self.assertRaisesRegex(
            ValueError,
            "invalid mitigation_basis='none'.*asserted, tested",
        ):
            parse_judge_response(
                json.dumps(answer),
                sub_area_id="monitoring",
                passage="We tested the monitor under pressure.",
            )

    def test_judge_prompt_rejects_unbounded_passages(self) -> None:
        with self.assertRaisesRegex(ValueError, "judging limit"):
            build_judge_messages(
                sub_area_id="monitoring",
                definition="A monitoring topic.",
                stream="independent_observation",
                attributed_to="METR",
                subject_model="none",
                passage="x" * (MAX_PASSAGE_CHARACTERS + 1),
            )

    def test_judge_prompt_includes_at_most_three_calibration_examples(self) -> None:
        examples = [
            {"passage": f"example {index}", "human_labeled_scores": {"E": "E4"}}
            for index in range(4)
        ]
        messages = build_judge_messages(
            sub_area_id="monitoring",
            definition="A monitoring topic.",
            stream="independent_observation",
            attributed_to="METR",
            subject_model="none",
            passage="A current passage.",
            examples=examples,
        )
        payload = json.loads(messages[1]["content"])
        self.assertEqual(len(payload["human_labeled_examples"]), 3)
        self.assertEqual(payload["human_labeled_examples"][0]["passage"], "example 0")


class GatewayTests(unittest.TestCase):
    def test_fcm_key_import_reads_matching_provider_key_from_user_config(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / ".free-coding-models.json"
            config_path.write_text(
                json.dumps({"apiKeys": {"NVIDIA": {"apiKey": "test-secret-token"}}}),
                encoding="utf-8",
            )
            with patch("ai_safety_map.llm.Path.home", return_value=Path(temporary_directory)):
                imported_key = _free_coding_models_key("nvidia")
        self.assertTrue(imported_key == "test-secret-token")

    def test_persisted_judges_must_be_distinct_verified_open_weight_vendors(self) -> None:
        vendors = validate_judges(
            [
                "nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b",
                "openrouter/openai/gpt-oss-120b:free",
            ]
        )
        self.assertEqual(vendors, ("nvidia", "openai"))
        with self.assertRaisesRegex(ValueError, "different model vendors"):
            validate_judges(
                [
                    "openrouter/openai/gpt-oss-120b:free",
                    "nvidia/openai/gpt-oss-120b",
                ]
            )
        with self.assertRaisesRegex(ValueError, "free model route"):
            validate_judges(
                [
                    "nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b",
                    "openrouter/openai/gpt-oss-120b",
                ]
            )

    def test_openai_compatible_request_uses_configured_gateway(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / "providers.json"
            config_path.write_text(
                json.dumps(
                    {
                        "providers": {
                            "example": {
                                "base_url": "https://gateway.example/v1",
                                "api_key_env": "EXAMPLE_API_KEY",
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            response = BytesIO(
                json.dumps(
                    {
                        "model": "vendor/model-v1",
                        "choices": [
                            {"message": {"content": '{"answer":"ok"}'}}
                        ],
                    }
                ).encode("utf-8")
            )
            with patch.dict(os.environ, {"EXAMPLE_API_KEY": "test-key"}), patch(
                "ai_safety_map.llm.urlopen", return_value=response
            ) as mocked_urlopen:
                content, model = chat_completion(
                    "example/vendor/model-v1",
                    [{"role": "user", "content": "test"}],
                    providers_path=config_path,
                )
            request = mocked_urlopen.call_args.args[0]
            self.assertEqual(request.full_url, "https://gateway.example/v1/chat/completions")
            self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
            self.assertEqual(request.get_header("User-agent"), "OpenAI/Python")
            self.assertEqual(content, '{"answer":"ok"}')
            self.assertEqual(model, "vendor/model-v1")

    def test_provider_rate_limit_spaces_requests(self) -> None:
        _LAST_REQUEST_AT.pop("rate-test", None)
        with (
            patch("ai_safety_map.llm.time.monotonic", side_effect=[10.0, 11.0]),
            patch("ai_safety_map.llm.time.sleep") as sleep,
        ):
            _wait_for_provider_slot("rate-test", 30)
            _wait_for_provider_slot("rate-test", 30)
        sleep.assert_called_once_with(1.0)
        _LAST_REQUEST_AT.pop("rate-test", None)

    def test_http_429_retries_after_provider_backoff(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / "providers.json"
            config_path.write_text(
                json.dumps(
                    {
                        "providers": {
                            "example": {
                                "base_url": "https://gateway.example/v1",
                                "api_key_env": "EXAMPLE_API_KEY",
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            headers = Message()
            headers["Retry-After"] = "0"
            rate_limit = HTTPError(
                "https://gateway.example/v1/chat/completions",
                429,
                "rate limited",
                headers,
                None,
            )
            success = BytesIO(
                json.dumps(
                    {
                        "model": "vendor/model-v1",
                        "choices": [{"message": {"content": "ok"}}],
                    }
                ).encode("utf-8")
            )
            with (
                patch.dict(os.environ, {"EXAMPLE_API_KEY": "test-key"}),
                patch("ai_safety_map.llm._wait_for_provider_slot"),
                patch("ai_safety_map.llm.time.sleep") as sleep,
                patch(
                    "ai_safety_map.llm.urlopen",
                    side_effect=[rate_limit, success],
                ) as mocked_urlopen,
            ):
                result = chat_completion(
                    "example/vendor/model-v1",
                    [{"role": "user", "content": "test"}],
                    providers_path=config_path,
                )
            self.assertEqual(result, ("ok", "vendor/model-v1"))
            self.assertEqual(mocked_urlopen.call_count, 2)
            sleep.assert_called_once_with(1.0)

    def test_plain_http_gateways_are_restricted_to_loopback(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / "providers.json"
            config_path.write_text(
                json.dumps(
                    {
                        "providers": {
                            "remote": {
                                "base_url": "http://gateway.example/v1",
                                "api_key": "local-key",
                                "allow_http": True,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "invalid base URL"):
                chat_completion(
                    "remote/model",
                    [{"role": "user", "content": "test"}],
                    providers_path=config_path,
                )

    def test_judge_command_calls_two_gateways_and_reports_ontology_score(self) -> None:
        passage = "We tested the monitor under adversarial pressure and found partial failures."
        answer = {
            "sub_area_id": "multi-agent-dynamics",
            "stream_hint": "independent_observation",
            "attributed_to": "METR",
            "subject_model": None,
            "quote": "We tested the monitor under adversarial pressure",
            "E": "E5",
            "S": "S2",
            "P": "P1",
            "M": "M2",
            "mitigation_basis": "tested",
            "direction": "unknown",
            "summary": "The monitor had partial failures in an evaluation.",
            "unsure": [],
        }
        output = io.StringIO()
        with patch.object(
            sys,
            "argv",
            [
                "ai-safety-map",
                "judge-passage",
                "--topic",
                "multi-agent-dynamics",
                "--passage",
                passage,
                "--stream",
                "independent_observation",
                "--attributed-to",
                "METR",
                "--judge",
                "fcm/fcm:agents",
                "--judge",
                "openrouter/vendor/model",
            ],
        ), patch(
            "ai_safety_map.cli.chat_completion",
            side_effect=[
                ("not json", "vendor/model-a"),
                (json.dumps(answer), "vendor/model-a"),
                (json.dumps(answer), "vendor/model-b"),
            ],
        ) as call_gateway, redirect_stdout(output):
            self.assertEqual(main(), 0)
        result = json.loads(output.getvalue())
        self.assertEqual(call_gateway.call_count, 3)
        self.assertEqual(result["challenge_level"], 5)
        self.assertEqual(result["judge_agreement"], 1)
        self.assertEqual(result["judgments"][0]["answer"]["subject_model"], "none")


if __name__ == "__main__":
    unittest.main()
