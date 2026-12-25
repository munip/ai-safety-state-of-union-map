from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from ai_safety_map.observations import validate_judges
from ai_safety_map.scoring import (
    EVIDENCE_STAGES,
    MAX_PASSAGE_CHARACTERS,
    MITIGATIONS,
    PREVALENCES,
    SEVERITIES,
    JudgeAnswer,
    JUDGE_PROMPT_VERSION,
    build_judge_messages,
    derive_challenge_level,
    infer_open_weight_vendor,
    judge_with_repair,
)


GOLDEN_RUBRIC_VERSION = "cl_v1"
_EXPECTED_FIELDS = {
    "E": EVIDENCE_STAGES,
    "S": SEVERITIES,
    "P": PREVALENCES,
    "M": MITIGATIONS,
}


@dataclass(frozen=True)
class GoldenCase:
    case_id: str
    topic_id: str
    stream: str
    attributed_to: str
    subject_model: str
    passage: str
    source: dict[str, Any]
    expected: dict[str, str]

    @property
    def expected_challenge_level(self) -> int | None:
        return derive_challenge_level(
            self.expected["E"],
            self.expected["S"],
            self.expected["P"],
            self.expected["M"],
        )


def load_golden_set(path: Path) -> list[GoldenCase]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not load golden set {path}: {error}") from error
    if (
        not isinstance(value, dict)
        or value.get("rubric_version") != GOLDEN_RUBRIC_VERSION
        or not isinstance(value.get("cases"), list)
        or not value["cases"]
    ):
        raise ValueError(
            f"Golden set must contain cases and rubric_version "
            f"{GOLDEN_RUBRIC_VERSION!r}: {path}"
        )

    cases: list[GoldenCase] = []
    seen_ids: set[str] = set()
    for index, raw_case in enumerate(value["cases"]):
        if not isinstance(raw_case, dict):
            raise ValueError(f"Golden set case at index {index} must be an object.")
        case_id = raw_case.get("id")
        topic_id = raw_case.get("topic_id")
        stream = raw_case.get("stream")
        attributed_to = raw_case.get("attributed_to")
        subject_model = raw_case.get("subject_model")
        passage = raw_case.get("passage")
        source = raw_case.get("source")
        expected = raw_case.get("expected")
        if (
            not isinstance(case_id, str)
            or not case_id.strip()
            or case_id in seen_ids
            or not isinstance(topic_id, str)
            or not topic_id.strip()
            or stream not in {"frontier_claim", "independent_observation"}
            or not isinstance(attributed_to, str)
            or not attributed_to.strip()
            or not isinstance(subject_model, str)
            or not subject_model.strip()
            or not isinstance(passage, str)
            or not passage.strip()
            or len(passage) > MAX_PASSAGE_CHARACTERS
            or not isinstance(source, dict)
            or not isinstance(source.get("url"), str)
            or not isinstance(expected, dict)
            or set(expected) != set(_EXPECTED_FIELDS)
        ):
            raise ValueError(f"Invalid golden set case at index {index}.")
        for field, allowed in _EXPECTED_FIELDS.items():
            if expected[field] not in allowed:
                raise ValueError(
                    f"Golden set case {case_id!r} has invalid {field} label."
                )
        seen_ids.add(case_id)
        cases.append(
            GoldenCase(
                case_id=case_id,
                topic_id=topic_id,
                stream=stream,
                attributed_to=attributed_to,
                subject_model=subject_model,
                passage=passage,
                source=source,
                expected={field: expected[field] for field in _EXPECTED_FIELDS},
            )
        )
    return cases


def _answer_labels(answer: JudgeAnswer) -> dict[str, str]:
    return {
        "E": answer.evidence_stage,
        "S": answer.severity,
        "P": answer.prevalence,
        "M": answer.mitigation,
    }


def evaluate_golden_set(
    cases: list[GoldenCase],
    *,
    taxonomy: list[dict[str, Any]],
    judge_specs: list[str],
    providers_path: Path,
    calibration_examples: dict[tuple[str, str], list[dict[str, object]]] | None = None,
    example_set_version: str = "none",
) -> dict[str, Any]:
    if not cases:
        raise ValueError("Golden set has no cases to evaluate.")
    requested_vendors = validate_judges(judge_specs)
    topics = {topic["id"]: topic for topic in taxonomy}
    metrics = {
        spec: {
            "total_cases": len(cases),
            "completed_cases": 0,
            "failed_cases": 0,
            "correct_dimensions": 0,
            "total_dimensions": 0,
            "correct_challenge_levels": 0,
            "total_challenge_levels": 0,
        }
        for spec in judge_specs
    }
    results: list[dict[str, Any]] = []
    for case in cases:
        topic = topics.get(case.topic_id)
        if topic is None:
            raise ValueError(
                f"Golden case {case.case_id!r} references unknown topic "
                f"{case.topic_id!r}."
            )
        messages = build_judge_messages(
            sub_area_id=case.topic_id,
            definition=str(topic.get("description", "")),
            stream=case.stream,
            attributed_to=case.attributed_to,
            subject_model=case.subject_model,
            passage=case.passage,
            examples=(calibration_examples or {}).get(
                (case.topic_id, case.stream), []
            ),
        )
        judge_results: list[dict[str, Any]] = []
        for index, spec in enumerate(judge_specs):
            try:
                answer, returned_model = judge_with_repair(
                    spec,
                    messages,
                    sub_area_id=case.topic_id,
                    passage=case.passage,
                    providers_path=providers_path,
                )
            except (RuntimeError, ValueError) as error:
                metrics[spec]["failed_cases"] += 1
                judge_results.append(
                    {
                        "provider_model": spec,
                        "completed": False,
                        "error": str(error),
                    }
                )
                continue
            returned_vendor = infer_open_weight_vendor(returned_model)
            if returned_vendor != requested_vendors[index]:
                raise ValueError(
                    f"Gateway {spec!r} returned model {returned_model!r} from "
                    f"{returned_vendor or 'an unrecognized'} vendor family."
                )
            labels = _answer_labels(answer)
            matching_dimensions = [
                field
                for field in _EXPECTED_FIELDS
                if labels[field] == case.expected[field]
            ]
            metrics[spec]["completed_cases"] += 1
            metrics[spec]["total_dimensions"] += len(_EXPECTED_FIELDS)
            metrics[spec]["total_challenge_levels"] += 1
            metrics[spec]["correct_dimensions"] += len(matching_dimensions)
            challenge_level_correct = (
                answer.challenge_level == case.expected_challenge_level
            )
            metrics[spec]["correct_challenge_levels"] += int(
                challenge_level_correct
            )
            judge_results.append(
                {
                    "provider_model": spec,
                    "returned_model": returned_model,
                    "completed": True,
                    "labels": labels,
                    "challenge_level": answer.challenge_level,
                    "matching_dimensions": matching_dimensions,
                    "challenge_level_correct": challenge_level_correct,
                }
            )
        results.append(
            {
                "case_id": case.case_id,
                "topic_id": case.topic_id,
                "source": case.source,
                "expected": case.expected,
                "expected_challenge_level": case.expected_challenge_level,
                "judges": judge_results,
            }
        )
    for model_metrics in metrics.values():
        model_metrics["dimension_accuracy"] = (
            model_metrics["correct_dimensions"]
            / model_metrics["total_dimensions"]
            if model_metrics["total_dimensions"]
            else None
        )
        model_metrics["challenge_level_accuracy"] = (
            model_metrics["correct_challenge_levels"]
            / model_metrics["total_challenge_levels"]
            if model_metrics["total_challenge_levels"]
            else None
        )
        model_metrics["completion_rate"] = (
            model_metrics["completed_cases"] / model_metrics["total_cases"]
        )
    return {
        "rubric_version": GOLDEN_RUBRIC_VERSION,
        "prompt_version": JUDGE_PROMPT_VERSION,
        "example_set_version": example_set_version,
        "case_count": len(cases),
        "metrics": metrics,
        "cases": results,
    }
