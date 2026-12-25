from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ai_safety_map.golden import evaluate_golden_set, load_golden_set
from ai_safety_map.scoring import JudgeAnswer


ROOT = Path(__file__).resolve().parent.parent
GOLDEN_PATH = ROOT / "data" / "golden-set.json"
TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"
JUDGE_SPECS = ["groq/qwen/qwen3.8-27b", "groq/openai/gpt-oss-120b"]


def fake_answer(case, labels: dict[str, str]) -> JudgeAnswer:
    quote = " ".join(case.passage.split()[:4])
    return JudgeAnswer(
        sub_area_id=case.topic_id,
        stream_hint=case.stream,
        attributed_to=case.attributed_to,
        subject_model=case.subject_model,
        quote=quote,
        evidence_stage=labels["E"],
        severity=labels["S"],
        prevalence=labels["P"],
        mitigation=labels["M"],
        mitigation_basis="tested",
        direction="unknown",
        summary="A test judgment.",
        unsure=(),
    )


class GoldenSetTests(unittest.TestCase):
    def test_user_labeled_cases_derive_expected_levels_from_dimensions(self) -> None:
        cases = load_golden_set(GOLDEN_PATH)
        self.assertEqual(len(cases), 3)
        self.assertEqual(
            [case.expected_challenge_level for case in cases],
            [4, 3, 0],
        )

    def test_evaluation_reports_dimension_and_challenge_level_accuracy_per_judge(self) -> None:
        cases = load_golden_set(GOLDEN_PATH)
        taxonomy_document = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
        taxonomy = taxonomy_document["topics"]
        mocked_answers = []
        for case in cases:
            mocked_answers.append(
                (fake_answer(case, case.expected), "qwen/qwen3.8-27b")
            )
            wrong_labels = dict(case.expected)
            wrong_labels["E"] = {"E1": "E2", "E3": "E4", "E4": "E5"}[
                case.expected["E"]
            ]
            mocked_answers.append(
                (fake_answer(case, wrong_labels), "openai/gpt-oss-120b")
            )

        with tempfile.TemporaryDirectory() as directory, patch(
            "ai_safety_map.golden.judge_with_repair",
            side_effect=mocked_answers,
        ):
            result = evaluate_golden_set(
                cases,
                taxonomy=taxonomy,
                judge_specs=JUDGE_SPECS,
                providers_path=Path(directory) / "providers.json",
            )

        qwen = result["metrics"][JUDGE_SPECS[0]]
        gpt_oss = result["metrics"][JUDGE_SPECS[1]]
        self.assertEqual(qwen["dimension_accuracy"], 1)
        self.assertEqual(qwen["challenge_level_accuracy"], 1)
        self.assertEqual(gpt_oss["dimension_accuracy"], 0.75)
        self.assertEqual(gpt_oss["challenge_level_accuracy"], 0)
        self.assertEqual(len(result["cases"]), 3)

    def test_evaluation_uses_active_examples_without_sending_gold_labels(self) -> None:
        cases = load_golden_set(GOLDEN_PATH)
        taxonomy_document = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
        taxonomy = taxonomy_document["topics"]
        examples = {
            (case.topic_id, case.stream): [
                {
                    "passage": "Previously corrected human example.",
                    "human_labeled_scores": {"E": "E4", "S": "S2", "P": "P1", "M": "M2"},
                }
            ]
            for case in cases
        }
        answers = [
            (fake_answer(case, case.expected), model)
            for case in cases
            for model in ("qwen/qwen3.8-27b", "openai/gpt-oss-120b")
        ]
        with tempfile.TemporaryDirectory() as directory, patch(
            "ai_safety_map.golden.judge_with_repair",
            side_effect=answers,
        ) as judge:
            result = evaluate_golden_set(
                cases,
                taxonomy=taxonomy,
                judge_specs=JUDGE_SPECS,
                providers_path=Path(directory) / "providers.json",
                calibration_examples=examples,
                example_set_version="v3",
            )

        self.assertEqual(result["prompt_version"], "judge_v2")
        self.assertEqual(result["example_set_version"], "v3")
        for call in judge.call_args_list:
            user_payload = json.loads(call.args[1][1]["content"])
            self.assertEqual(
                user_payload["human_labeled_examples"][0]["passage"],
                "Previously corrected human example.",
            )
            self.assertNotIn("expected", user_payload)

    def test_loader_rejects_invalid_human_labels(self) -> None:
        document = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
        document["cases"][0]["expected"]["E"] = "E9"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid-golden.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid E label"):
                load_golden_set(path)

    def test_evaluation_reports_invalid_model_outputs_without_hiding_failures(self) -> None:
        cases = load_golden_set(GOLDEN_PATH)
        taxonomy_document = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
        taxonomy = taxonomy_document["topics"]
        mocked_answers = [
            ValueError("invalid response after repair"),
            (fake_answer(cases[0], cases[0].expected), "openai/gpt-oss-120b"),
        ]
        for case in cases[1:]:
            mocked_answers.extend(
                [
                    (fake_answer(case, case.expected), "qwen/qwen3.8-27b"),
                    (fake_answer(case, case.expected), "openai/gpt-oss-120b"),
                ]
            )

        with tempfile.TemporaryDirectory() as directory, patch(
            "ai_safety_map.golden.judge_with_repair",
            side_effect=mocked_answers,
        ):
            result = evaluate_golden_set(
                cases,
                taxonomy=taxonomy,
                judge_specs=JUDGE_SPECS,
                providers_path=Path(directory) / "providers.json",
            )

        qwen = result["metrics"][JUDGE_SPECS[0]]
        self.assertEqual(qwen["failed_cases"], 1)
        self.assertEqual(qwen["completed_cases"], 2)
        self.assertEqual(qwen["completion_rate"], 2 / 3)
        self.assertIn("invalid response after repair", result["cases"][0]["judges"][0]["error"])


if __name__ == "__main__":
    unittest.main()
