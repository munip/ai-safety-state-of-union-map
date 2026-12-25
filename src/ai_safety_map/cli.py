from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys

from ai_safety_map.analysis import (
    PROGRESS_STATUSES,
    ReportFilters,
    URGENCY_RUBRIC,
    create_urgency_assessment,
    list_urgency_assessments,
    list_urgency_evidence,
)
from ai_safety_map.classification import (
    classify_pending_passages,
    evaluate_classifications,
    list_classifications,
    load_classification_gold_set,
)
from ai_safety_map.coverage import calculate_coverage, load_coverage_manifest
from ai_safety_map.evidence import (
    STATEMENT_TYPES,
    apply_evidence_review,
    evaluate_dataset,
    extract_statements,
    list_evidence,
    save_statement_candidates,
)
from ai_safety_map.explorer import write_explorer
from ai_safety_map.graph import (
    create_graph_snapshot,
    get_graph_snapshot,
    list_graph_snapshots,
)
from ai_safety_map.golden import evaluate_golden_set, load_golden_set
from ai_safety_map.ingest import load_json, scan_source, validate_sources
from ai_safety_map.llm import chat_completion, split_model_spec
from ai_safety_map.observations import (
    list_observation_reviews,
    list_observations,
    load_active_judge_examples,
    observation_result_json,
    promote_judge_example,
    queue_new_candidate_scores,
    review_observation,
    score_pending_evidence,
    score_evidence_statement,
)
from ai_safety_map.report import write_report
from ai_safety_map.relationship_extraction import (
    extract_pending_relationships,
    list_relationship_extraction_results,
)
from ai_safety_map.review import apply_review, list_reviews
from ai_safety_map.scoring import build_judge_messages, parse_judge_response
from ai_safety_map.relationships import (
    LINEAGE_TYPES,
    RELATIONSHIP_TYPES,
    create_model_lineage,
    create_model_release,
    create_relationship,
    list_model_lineage,
    list_model_releases,
    list_relationships,
    review_model_lineage,
    review_relationship,
)
from ai_safety_map.storage import (
    connect,
    list_source_health,
    record_source_attempt,
    record_source_failure,
    record_source_success,
    save_records,
    save_source_metadata,
    save_taxonomy,
)


DEFAULT_DB = Path("data/state.db")
DEFAULT_SOURCES = Path("data/sources.json")
DEFAULT_TAXONOMY = Path("data/taxonomy.json")
DEFAULT_REPORT = Path("reports/latest.md")
DEFAULT_EVALUATION_SET = Path("data/evidence-evaluation.json")
DEFAULT_GOLDEN_SET = Path("data/golden-set.json")
DEFAULT_EXPLORER = Path("reports/explorer.html")
DEFAULT_COVERAGE_MANIFEST = Path("data/expected-documents.json")
DEFAULT_BASELINE_REPORT = Path("docs/reports/baseline.md")
DEFAULT_BASELINE_EXPLORER = Path("docs/reports/baseline-explorer.html")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-safety-map")
    subparsers = parser.add_subparsers(dest="command", required=True)
    judge = subparsers.add_parser(
        "judge-passage",
        help="Score one passage with two configured OpenAI-compatible model gateways",
    )
    judge.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    judge.add_argument("--providers", type=Path, default=Path("data/llm-providers.json"))
    judge.add_argument("--topic", required=True)
    passage = judge.add_mutually_exclusive_group(required=True)
    passage.add_argument("--passage")
    passage.add_argument("--passage-file", type=Path)
    judge.add_argument(
        "--stream",
        choices=["frontier_claim", "independent_observation"],
        required=True,
    )
    judge.add_argument("--attributed-to", required=True)
    judge.add_argument("--subject-model", default="none")
    judge.add_argument(
        "--judge",
        action="append",
        required=True,
        help="Provider/model spec; provide exactly two from distinct configured gateways",
    )
    score = subparsers.add_parser(
        "score-evidence",
        help="Persist two validated open-weight judge results for an accepted statement",
    )
    score.add_argument("--database", type=Path, default=DEFAULT_DB)
    score.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    score.add_argument("--providers", type=Path, default=Path("data/llm-providers.json"))
    score.add_argument("--id", type=int, required=True, help="Accepted evidence statement ID")
    score.add_argument("--topic", required=True)
    score.add_argument("--attributed-to")
    score.add_argument("--subject-model")
    score.add_argument(
        "--judge",
        action="append",
        required=True,
        help="Provider/model spec; provide exactly two from different open-weight vendors",
    )
    score.add_argument("--force", action="store_true", help="Rejudge a machine-only observation")
    score_pending = subparsers.add_parser(
        "score-pending",
        help="Score a capped batch of new evidence candidates provisionally",
    )
    score_pending.add_argument("--database", type=Path, default=DEFAULT_DB)
    score_pending.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    score_pending.add_argument("--providers", type=Path, default=Path("data/llm-providers.json"))
    score_pending.add_argument("--limit", type=int, default=10)
    score_pending.add_argument("--retry-failed", action="store_true")
    score_pending.add_argument(
        "--judge",
        action="append",
        required=True,
        help="Provider/model spec; provide exactly two from different open-weight vendors",
    )
    observation = subparsers.add_parser(
        "observation",
        help="Inspect and human-review persisted machine observations",
    )
    observation_commands = observation.add_subparsers(
        dest="observation_command",
        required=True,
    )
    observation_list = observation_commands.add_parser(
        "list",
        help="List observations for audit or inspect prior human decisions",
    )
    observation_list.add_argument("--database", type=Path, default=DEFAULT_DB)
    observation_list.add_argument(
        "--status",
        choices=[
            "needs-audit",
            "provisional",
            "machine",
            "audited_ok",
            "audited_corrected",
            "rejected",
            "all",
        ],
        default="needs-audit",
    )
    observation_list.add_argument("--limit", type=int, default=50)
    observation_list.add_argument("--include-stale", action="store_true")
    observation_review = observation_commands.add_parser(
        "review",
        help="Review judge scores without accepting the source evidence",
    )
    observation_review.add_argument("--database", type=Path, default=DEFAULT_DB)
    observation_review.add_argument("--id", type=int, required=True)
    observation_review.add_argument(
        "--decision",
        choices=["accept", "correct", "reject"],
        required=True,
    )
    observation_review.add_argument("--reviewer", required=True)
    observation_review.add_argument("--summary", required=True)
    observation_review.add_argument("--evidence-stage")
    observation_review.add_argument("--severity")
    observation_review.add_argument("--prevalence")
    observation_review.add_argument("--mitigation")
    observation_review.add_argument("--mitigation-basis")
    observation_review.add_argument("--direction")
    observation_review.add_argument("--quote")
    observation_history = observation_commands.add_parser(
        "history",
        help="Show the append-only human review history for an observation",
    )
    observation_history.add_argument("--database", type=Path, default=DEFAULT_DB)
    observation_history.add_argument("--id", type=int, required=True)
    observation_promote = observation_commands.add_parser(
        "promote-example",
        help="Approve a corrected accepted observation as a versioned judge example",
    )
    observation_promote.add_argument("--database", type=Path, default=DEFAULT_DB)
    observation_promote.add_argument("--id", type=int, required=True)
    observation_promote.add_argument("--reviewer", required=True)
    observation_promote.add_argument("--summary", required=True)
    golden = subparsers.add_parser(
        "evaluate-golden",
        help="Evaluate two open-weight judges against the human-labeled golden set",
    )
    golden.add_argument("--dataset", type=Path, default=DEFAULT_GOLDEN_SET)
    golden.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    golden.add_argument(
        "--database",
        type=Path,
        help="Load the active reviewer-approved calibration examples from SQLite",
    )
    golden.add_argument("--providers", type=Path, default=Path("data/llm-providers.json"))
    golden.add_argument(
        "--judge",
        action="append",
        required=True,
        help="Provide exactly two model specs from different open-weight vendors",
    )
    classify_pending = subparsers.add_parser(
        "classify-pending",
        help="Classify current evidence passages provisionally with an open-weight model",
    )
    classify_pending.add_argument("--database", type=Path, default=DEFAULT_DB)
    classify_pending.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    classify_pending.add_argument("--providers", type=Path, default=Path("data/llm-providers.json"))
    classify_pending.add_argument("--model", required=True, help="Provider/model spec")
    classify_pending.add_argument("--limit", type=int, default=10)
    classify_pending.add_argument(
        "--workers",
        type=int,
        default=5,
        help="Concurrent passage requests (1-5); provider RPM limits still apply",
    )
    classify_pending.add_argument("--retry-failed", action="store_true")
    classification_list = subparsers.add_parser(
        "classification-list",
        help="Inspect provisional passage labels, failures, and novel-topic suggestions",
    )
    classification_list.add_argument("--database", type=Path, default=DEFAULT_DB)
    classification_list.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    classification_list.add_argument(
        "--status",
        choices=["all", "pending", "classified", "failed"],
        default="all",
    )
    classification_list.add_argument("--limit", type=int, default=50)
    classification_list.add_argument("--novel-only", action="store_true")
    classification_evaluation = subparsers.add_parser(
        "evaluate-classification",
        help="Measure stored passage labels against a human-labeled dataset",
    )
    classification_evaluation.add_argument(
        "--dataset",
        type=Path,
        required=True,
        help="JSON cases with evidence_statement_id and expected_topic_ids",
    )
    classification_evaluation.add_argument("--database", type=Path, default=DEFAULT_DB)
    classification_evaluation.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    explorer = subparsers.add_parser(
        "explorer",
        help="Export a local HTML visualization from persisted observations",
    )
    explorer.add_argument("--database", type=Path, default=DEFAULT_DB)
    explorer.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    explorer.add_argument("--output", type=Path, default=DEFAULT_EXPLORER)
    explorer.add_argument(
        "--include-provisional",
        action="store_true",
        help="Include machine observations linked to candidate evidence statements",
    )
    graph_snapshot = subparsers.add_parser(
        "graph-snapshot",
        help="Create or list reproducible SQLite-backed graph projections",
    )
    graph_commands = graph_snapshot.add_subparsers(
        dest="graph_command",
        required=True,
    )
    graph_create = graph_commands.add_parser("create", help="Persist a graph snapshot")
    graph_create.add_argument("--database", type=Path, default=DEFAULT_DB)
    graph_create.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    graph_create.add_argument("--since", help="Optional inclusive YYYY-MM-DD start")
    graph_create.add_argument("--until", help="Optional inclusive YYYY-MM-DD end")
    graph_list = graph_commands.add_parser("list", help="List persisted graph snapshots")
    graph_list.add_argument("--database", type=Path, default=DEFAULT_DB)
    graph_show = graph_commands.add_parser(
        "show",
        help="Read a persisted snapshot's nodes and edges",
    )
    graph_show.add_argument("--database", type=Path, default=DEFAULT_DB)
    graph_show.add_argument("--id", type=int, required=True)
    relationship_extract = subparsers.add_parser(
        "extract-relationships",
        help="Extract bounded, source-quoted provisional relationships from classified passages",
    )
    relationship_extract.add_argument("--database", type=Path, default=DEFAULT_DB)
    relationship_extract.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    relationship_extract.add_argument(
        "--providers",
        type=Path,
        default=Path("data/llm-providers.json"),
    )
    relationship_extract.add_argument("--model", required=True)
    relationship_extract.add_argument("--limit", type=int, default=10)
    relationship_extract.add_argument("--retry-failed", action="store_true")
    relationship_candidates = subparsers.add_parser(
        "relationship-candidates",
        help="Inspect machine-extracted provisional relationship candidates",
    )
    relationship_candidates.add_argument("--database", type=Path, default=DEFAULT_DB)
    relationship_candidates.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    relationship_candidates.add_argument(
        "--status",
        choices=["all", "pending", "failed", "no_relation", "provisional", "stale"],
        default="all",
    )
    relationship_candidates.add_argument("--limit", type=int, default=50)
    scan = subparsers.add_parser("scan", help="Fetch configured article indexes and store candidates")
    scan.add_argument("--database", type=Path, default=DEFAULT_DB)
    scan.add_argument("--sources", type=Path, default=DEFAULT_SOURCES)
    scan.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    validate = subparsers.add_parser(
        "validate-sources",
        help="Validate source configuration without fetching pages",
    )
    validate.add_argument("--sources", type=Path, default=DEFAULT_SOURCES)
    health = subparsers.add_parser("health", help="Show the latest status of each configured source")
    health.add_argument("--database", type=Path, default=DEFAULT_DB)
    health.add_argument(
        "--coverage-manifest",
        type=Path,
        default=DEFAULT_COVERAGE_MANIFEST,
    )
    report = subparsers.add_parser("report", help="Generate an offline Markdown report")
    report.add_argument("--database", type=Path, default=DEFAULT_DB)
    report.add_argument("--output", type=Path, default=DEFAULT_REPORT)
    report.add_argument("--dated-output", type=Path)
    report.add_argument(
        "--coverage-manifest",
        type=Path,
        default=DEFAULT_COVERAGE_MANIFEST,
    )
    report.add_argument("--topic")
    report.add_argument(
        "--stream",
        choices=["frontier_claim", "independent_observation"],
    )
    report.add_argument("--source")
    report.add_argument("--model")
    report.add_argument("--since", help="Include publication dates on or after YYYY-MM-DD")
    report.add_argument("--until", help="Include publication dates on or before YYYY-MM-DD")
    baseline = subparsers.add_parser(
        "baseline-report",
        help="Generate a provisional machine-only report, explorer, and graph snapshot",
    )
    baseline.add_argument("--database", type=Path, default=DEFAULT_DB)
    baseline.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    baseline.add_argument(
        "--coverage-manifest",
        type=Path,
        default=DEFAULT_COVERAGE_MANIFEST,
    )
    baseline.add_argument("--output", type=Path, default=DEFAULT_BASELINE_REPORT)
    baseline.add_argument("--dated-output", type=Path)
    baseline.add_argument(
        "--explorer-output",
        type=Path,
        default=DEFAULT_BASELINE_EXPLORER,
    )
    baseline.add_argument("--since", help="Optional inclusive YYYY-MM-DD graph window")
    baseline.add_argument("--until", help="Optional inclusive YYYY-MM-DD graph window")
    review = subparsers.add_parser("review", help="Review automated topic candidates")
    review_commands = review.add_subparsers(dest="review_command", required=True)
    queue = review_commands.add_parser("list", help="List candidates or reviewed topic tags")
    queue.add_argument("--database", type=Path, default=DEFAULT_DB)
    queue.add_argument("--status", choices=["candidate", "accepted", "rejected"], default="candidate")
    queue.add_argument("--limit", type=int, default=50)
    queue.add_argument("--include-stale", action="store_true")
    apply = review_commands.add_parser("apply", help="Record a human review decision")
    apply.add_argument("--database", type=Path, default=DEFAULT_DB)
    apply.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    apply.add_argument("--url", required=True)
    apply.add_argument("--topic", required=True)
    apply.add_argument("--decision", choices=["accept", "reject", "classify", "reclassify"], required=True)
    apply.add_argument("--new-topic")
    apply.add_argument("--reviewer", required=True)
    apply.add_argument("--summary", required=True)
    apply.add_argument("--excerpt")
    apply.add_argument("--confidence", type=float)
    apply.add_argument(
        "--evidence-id",
        type=int,
        help="Link the topic assessment to an accepted, current evidence statement from this article",
    )
    evidence = subparsers.add_parser("evidence", help="Review extracted evidence statements")
    evidence_commands = evidence.add_subparsers(dest="evidence_command", required=True)
    evidence_queue = evidence_commands.add_parser("list", help="List evidence statement candidates")
    evidence_queue.add_argument("--database", type=Path, default=DEFAULT_DB)
    evidence_queue.add_argument("--status", choices=["candidate", "accepted", "rejected"], default="candidate")
    evidence_queue.add_argument("--limit", type=int, default=50)
    evidence_queue.add_argument("--include-stale", action="store_true")
    evidence_apply = evidence_commands.add_parser("apply", help="Accept or reject an evidence statement")
    evidence_apply.add_argument("--database", type=Path, default=DEFAULT_DB)
    evidence_apply.add_argument("--id", type=int, required=True)
    evidence_apply.add_argument("--decision", choices=["accept", "reject"], required=True)
    evidence_apply.add_argument("--reviewer", required=True)
    evidence_apply.add_argument("--summary", required=True)
    evidence_apply.add_argument("--type", choices=sorted(STATEMENT_TYPES))
    evidence_apply.add_argument("--subject")
    evidence_apply.add_argument("--method")
    evidence_apply.add_argument("--result")
    evidence_apply.add_argument("--limitations")
    evaluate = subparsers.add_parser(
        "evaluate-extractor",
        help="Measure candidate statement-type precision and recall on a labeled set",
    )
    evaluate.add_argument("--dataset", type=Path, default=DEFAULT_EVALUATION_SET)
    relationship = subparsers.add_parser("relationship", help="Record and review evidence relationships")
    relationship_commands = relationship.add_subparsers(dest="relationship_command", required=True)
    relationship_add = relationship_commands.add_parser("add", help="Propose an evidence relationship")
    relationship_add.add_argument("--database", type=Path, default=DEFAULT_DB)
    relationship_add.add_argument("--source-statement", type=int, required=True)
    relationship_add.add_argument("--target-statement", type=int, required=True)
    relationship_add.add_argument("--type", choices=sorted(RELATIONSHIP_TYPES), required=True)
    relationship_add.add_argument("--source-span", required=True)
    relationship_add.add_argument("--explanation", required=True)
    relationship_add.add_argument("--submitted-by", required=True)
    relationship_list = relationship_commands.add_parser("list", help="List evidence relationships")
    relationship_list.add_argument("--database", type=Path, default=DEFAULT_DB)
    relationship_list.add_argument("--status", choices=["candidate", "accepted", "rejected"], default="candidate")
    relationship_list.add_argument("--limit", type=int, default=50)
    relationship_list.add_argument("--include-stale", action="store_true")
    relationship_apply = relationship_commands.add_parser("apply", help="Review a proposed relationship")
    relationship_apply.add_argument("--database", type=Path, default=DEFAULT_DB)
    relationship_apply.add_argument("--id", type=int, required=True)
    relationship_apply.add_argument("--decision", choices=["accept", "reject"], required=True)
    relationship_apply.add_argument("--reviewer", required=True)
    relationship_apply.add_argument("--summary", required=True)
    relationship_apply.add_argument("--confidence", type=float)
    model = subparsers.add_parser("model", help="Record evidence-backed model releases and lineage")
    model_commands = model.add_subparsers(dest="model_command", required=True)
    release_add = model_commands.add_parser("release-add", help="Record a release from an accepted statement")
    release_add.add_argument("--database", type=Path, default=DEFAULT_DB)
    release_add.add_argument("--organization", required=True)
    release_add.add_argument("--model-name", required=True)
    release_add.add_argument("--version", required=True)
    release_add.add_argument("--date", required=True)
    release_add.add_argument("--evidence-id", type=int, required=True)
    release_add.add_argument("--submitted-by", required=True)
    release_list = model_commands.add_parser("release-list", help="List recorded model releases")
    release_list.add_argument("--database", type=Path, default=DEFAULT_DB)
    lineage_add = model_commands.add_parser("lineage-add", help="Propose a sourced model lineage link")
    lineage_add.add_argument("--database", type=Path, default=DEFAULT_DB)
    lineage_add.add_argument("--predecessor", type=int, required=True)
    lineage_add.add_argument("--successor", type=int, required=True)
    lineage_add.add_argument("--evidence-id", type=int, required=True)
    lineage_add.add_argument("--type", choices=sorted(LINEAGE_TYPES), required=True)
    lineage_add.add_argument("--rationale", required=True)
    lineage_add.add_argument("--submitted-by", required=True)
    lineage_list = model_commands.add_parser("lineage-list", help="List model lineage proposals")
    lineage_list.add_argument("--database", type=Path, default=DEFAULT_DB)
    lineage_list.add_argument("--status", choices=["candidate", "accepted", "rejected"], default="candidate")
    lineage_apply = model_commands.add_parser("lineage-apply", help="Review a model lineage proposal")
    lineage_apply.add_argument("--database", type=Path, default=DEFAULT_DB)
    lineage_apply.add_argument("--id", type=int, required=True)
    lineage_apply.add_argument("--decision", choices=["accept", "reject"], required=True)
    lineage_apply.add_argument("--reviewer", required=True)
    lineage_apply.add_argument("--summary", required=True)
    lineage_apply.add_argument("--confidence", type=float)
    urgency = subparsers.add_parser(
        "urgency",
        help="Record and inspect explicit reviewer urgency assessments",
    )
    urgency_commands = urgency.add_subparsers(dest="urgency_command", required=True)
    urgency_add = urgency_commands.add_parser("add", help="Record a topic urgency assessment")
    urgency_add.add_argument("--database", type=Path, default=DEFAULT_DB)
    urgency_add.add_argument("--topic", required=True)
    urgency_add.add_argument("--taxonomy-version", required=True)
    urgency_add.add_argument("--period-start", required=True)
    urgency_add.add_argument("--period-end", required=True)
    urgency_add.add_argument(
        "--score",
        type=int,
        choices=range(1, 6),
        required=True,
        help="1=monitor, 2=low, 3=moderate, 4=high, 5=critical",
    )
    urgency_add.add_argument("--confidence", type=float, required=True)
    urgency_add.add_argument("--rationale", required=True)
    urgency_add.add_argument("--uncertainty", required=True)
    urgency_add.add_argument("--reviewer", required=True)
    urgency_add.add_argument(
        "--progress",
        choices=sorted(PROGRESS_STATUSES),
        default="unassessed",
        help="Source-supported state; never inferred from publication counts",
    )
    urgency_add.add_argument(
        "--assessor-type",
        choices=["human", "llm"],
        default="human",
    )
    urgency_add.add_argument("--judge-provider")
    urgency_add.add_argument("--judge-model")
    urgency_add.add_argument("--evidence-id", type=int, action="append", required=True)
    urgency_list = urgency_commands.add_parser("list", help="List current urgency assessments")
    urgency_list.add_argument("--database", type=Path, default=DEFAULT_DB)
    urgency_list.add_argument("--topic")
    urgency_list.add_argument("--since")
    urgency_list.add_argument("--until")
    return parser


def load_taxonomy(path: Path) -> tuple[str, list[dict[str, object]]]:
    document = load_json(path)
    if isinstance(document, list):
        version = "0.1.0"
        topics = document
    elif isinstance(document, dict):
        version = document.get("version")
        topics = document.get("topics")
    else:
        raise ValueError(f"Taxonomy must be a versioned object or a legacy list: {path}")
    if not isinstance(version, str) or not version.strip():
        raise ValueError(f"Taxonomy version is missing: {path}")
    if not isinstance(topics, list):
        raise ValueError(f"Taxonomy topics must be a list: {path}")
    topic_ids: set[str] = set()
    for topic in topics:
        if not isinstance(topic, dict):
            raise ValueError(f"Taxonomy topic entries must be objects: {path}")
        topic_id = topic.get("id")
        if not isinstance(topic_id, str) or not topic_id:
            raise ValueError(f"Every taxonomy topic requires an id: {path}")
        if topic_id in topic_ids:
            raise ValueError(f"Duplicate taxonomy topic id {topic_id!r}: {path}")
        topic_ids.add(topic_id)
        if topic.get("pillar") not in {"alignment", "control", "both"}:
            raise ValueError(f"Invalid pillar for taxonomy topic {topic_id!r}: {path}")
        if not isinstance(topic.get("keywords"), list) or not topic["keywords"]:
            raise ValueError(f"Taxonomy topic {topic_id!r} requires keywords: {path}")
    return version, topics


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "judge-passage":
            if len(args.judge) != 2:
                raise ValueError("Provide exactly two --judge model specs.")
            judge_providers = [split_model_spec(spec)[0] for spec in args.judge]
            if judge_providers[0] == judge_providers[1]:
                raise ValueError("The two judges must use distinct configured gateways.")
            passage_text = (
                args.passage_file.read_text(encoding="utf-8")
                if args.passage_file
                else args.passage
            )
            if not passage_text or not passage_text.strip():
                raise ValueError("The passage must not be empty.")
            _, taxonomy = load_taxonomy(args.taxonomy)
            topic = next((item for item in taxonomy if item["id"] == args.topic), None)
            if topic is None:
                raise ValueError(f"Unknown taxonomy topic: {args.topic}")
            messages = build_judge_messages(
                sub_area_id=args.topic,
                definition=str(topic.get("description", "")),
                stream=args.stream,
                attributed_to=args.attributed_to,
                subject_model=args.subject_model,
                passage=passage_text,
            )
            judgments = []
            for spec in args.judge:
                content, returned_model = chat_completion(
                    spec, messages, providers_path=args.providers
                )
                try:
                    answer = parse_judge_response(
                        content,
                        sub_area_id=args.topic,
                        passage=passage_text,
                    )
                except ValueError as initial_error:
                    repair_messages = messages + [
                        {"role": "assistant", "content": content},
                        {
                            "role": "user",
                            "content": (
                                "Your response failed validation: "
                                f"{initial_error} Return one corrected JSON object "
                                "that follows the original schema and uses a verbatim "
                                "quote from the supplied passage."
                            ),
                        },
                    ]
                    content, returned_model = chat_completion(
                        spec,
                        repair_messages,
                        providers_path=args.providers,
                    )
                    try:
                        answer = parse_judge_response(
                            content,
                            sub_area_id=args.topic,
                            passage=passage_text,
                        )
                    except ValueError as repair_error:
                        raise ValueError(
                            f"Judge {spec!r} returned invalid output after one repair attempt: "
                            f"{repair_error}"
                        ) from repair_error
                answer_record = {
                    "sub_area_id": answer.sub_area_id,
                    "stream_hint": answer.stream_hint,
                    "attributed_to": answer.attributed_to,
                    "subject_model": answer.subject_model,
                    "quote": answer.quote,
                    "E": answer.evidence_stage,
                    "S": answer.severity,
                    "P": answer.prevalence,
                    "M": answer.mitigation,
                    "mitigation_basis": answer.mitigation_basis,
                    "direction": answer.direction,
                    "summary": answer.summary,
                    "unsure": list(answer.unsure),
                }
                judgments.append(
                    {
                        "provider_model": spec,
                        "returned_model": returned_model,
                        "answer": answer_record,
                        "challenge_level": answer.challenge_level,
                    }
                )
            answer_a, answer_b = (item["answer"] for item in judgments)
            compared_fields = ("E", "S", "P", "M")
            agreement = sum(
                answer_a[field] == answer_b[field] for field in compared_fields
            ) / len(compared_fields)
            scores = [item["challenge_level"] for item in judgments]
            contested = (
                scores[0] is not None
                and scores[1] is not None
                and abs(scores[0] - scores[1]) >= 3
            )
            print(
                json.dumps(
                    {
                        "rubric_version": "cl_v1",
                        "sub_area_id": args.topic,
                        "judgments": judgments,
                        "judge_agreement": agreement,
                        "challenge_level": (
                            scores[0]
                            if agreement == 1 and scores[0] == scores[1]
                            else None
                        ),
                        "contested": contested,
                        "needs_audit": agreement < 1 or contested,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0
        if args.command == "score-evidence":
            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            topic = next((item for item in taxonomy if item["id"] == args.topic), None)
            if topic is None:
                raise ValueError(f"Unknown taxonomy topic: {args.topic}")
            taxonomy_document = load_json(args.taxonomy)
            effective_date = (
                taxonomy_document.get("effective_date")
                if isinstance(taxonomy_document, dict)
                else None
            )
            with connect(args.database) as connection:
                save_taxonomy(connection, taxonomy_version, taxonomy, effective_date)
                result = score_evidence_statement(
                    connection,
                    evidence_id=args.id,
                    topic_id=args.topic,
                    taxonomy_version=taxonomy_version,
                    judge_specs=args.judge,
                    providers_path=args.providers,
                    attributed_to=args.attributed_to,
                    subject_model=args.subject_model,
                    force=args.force,
                )
            print(json.dumps(observation_result_json(result), indent=2))
            return 0
        if args.command == "score-pending":
            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            taxonomy_document = load_json(args.taxonomy)
            effective_date = (
                taxonomy_document.get("effective_date")
                if isinstance(taxonomy_document, dict)
                else None
            )
            with connect(args.database) as connection:
                save_taxonomy(connection, taxonomy_version, taxonomy, effective_date)
                result = score_pending_evidence(
                    connection,
                    limit=args.limit,
                    judge_specs=args.judge,
                    providers_path=args.providers,
                    retry_failed=args.retry_failed,
                    taxonomy_version=taxonomy_version,
                )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1 if result["failed"] else 0
        if args.command == "classify-pending":
            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            taxonomy_document = load_json(args.taxonomy)
            effective_date = (
                taxonomy_document.get("effective_date")
                if isinstance(taxonomy_document, dict)
                else None
            )
            with connect(args.database) as connection:
                save_taxonomy(connection, taxonomy_version, taxonomy, effective_date)
                result = classify_pending_passages(
                    connection,
                    taxonomy_version=taxonomy_version,
                    taxonomy=taxonomy,
                    model_spec=args.model,
                    providers_path=args.providers,
                    limit=args.limit,
                    retry_failed=args.retry_failed,
                    workers=args.workers,
                )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1 if result["failed"] else 0
        if args.command == "classification-list":
            taxonomy_version, _ = load_taxonomy(args.taxonomy)
            with connect(args.database) as connection:
                result = list_classifications(
                    connection,
                    taxonomy_version=taxonomy_version,
                    status=args.status,
                    limit=args.limit,
                    novel_only=args.novel_only,
                )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "evaluate-classification":
            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            taxonomy_ids = {str(topic["id"]) for topic in taxonomy}
            cases = load_classification_gold_set(
                args.dataset,
                taxonomy_ids=taxonomy_ids,
            )
            with connect(args.database) as connection:
                result = evaluate_classifications(
                    connection,
                    cases=cases,
                    taxonomy_version=taxonomy_version,
                    topic_ids=sorted(taxonomy_ids),
                )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "observation":
            with connect(args.database) as connection:
                if args.observation_command == "list":
                    result = list_observations(
                        connection,
                        status=args.status,
                        limit=args.limit,
                        include_stale=args.include_stale,
                    )
                elif args.observation_command == "history":
                    result = list_observation_reviews(connection, args.id)
                elif args.observation_command == "promote-example":
                    result = promote_judge_example(
                        connection,
                        observation_id=args.id,
                        reviewer=args.reviewer,
                        summary=args.summary,
                    )
                else:
                    result = review_observation(
                        connection,
                        observation_id=args.id,
                        decision=args.decision,
                        reviewer=args.reviewer,
                        summary=args.summary,
                        evidence_stage=args.evidence_stage,
                        severity=args.severity,
                        prevalence=args.prevalence,
                        mitigation=args.mitigation,
                        mitigation_basis=args.mitigation_basis,
                        direction=args.direction,
                        quote=args.quote,
                    )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "explorer":
            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            taxonomy_document = load_json(args.taxonomy)
            effective_date = (
                taxonomy_document.get("effective_date")
                if isinstance(taxonomy_document, dict)
                else None
            )
            with connect(args.database) as connection:
                save_taxonomy(connection, taxonomy_version, taxonomy, effective_date)
                count = write_explorer(
                    connection,
                    args.output,
                    taxonomy_version=taxonomy_version,
                    include_provisional=args.include_provisional,
                )
            print(f"Wrote {count} observations to {args.output}.")
            return 0
        if args.command == "graph-snapshot":
            if args.graph_command == "create":
                taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
                taxonomy_document = load_json(args.taxonomy)
                effective_date = (
                    taxonomy_document.get("effective_date")
                    if isinstance(taxonomy_document, dict)
                    else None
                )
                with connect(args.database) as connection:
                    save_taxonomy(connection, taxonomy_version, taxonomy, effective_date)
                    result = create_graph_snapshot(
                        connection,
                        taxonomy_version=taxonomy_version,
                        window_start=args.since,
                        window_end=args.until,
                    )
            else:
                with connect(args.database) as connection:
                    result = (
                        list_graph_snapshots(connection)
                        if args.graph_command == "list"
                        else get_graph_snapshot(connection, args.id)
                    )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "extract-relationships":
            taxonomy_version, _ = load_taxonomy(args.taxonomy)
            with connect(args.database) as connection:
                result = extract_pending_relationships(
                    connection,
                    taxonomy_version=taxonomy_version,
                    model_spec=args.model,
                    providers_path=args.providers,
                    limit=args.limit,
                    retry_failed=args.retry_failed,
                )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1 if result["failed"] else 0
        if args.command == "relationship-candidates":
            taxonomy_version, _ = load_taxonomy(args.taxonomy)
            with connect(args.database) as connection:
                result = list_relationship_extraction_results(
                    connection,
                    taxonomy_version=taxonomy_version,
                    status=args.status,
                    limit=args.limit,
                )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "scan":
            sources = validate_sources(load_json(args.sources))
            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            taxonomy_document = load_json(args.taxonomy)
            effective_date = (
                taxonomy_document.get("effective_date")
                if isinstance(taxonomy_document, dict)
                else None
            )
            article_count = 0
            statement_count = 0
            failed_sources: list[str] = []
            with connect(args.database) as connection:
                save_taxonomy(connection, taxonomy_version, taxonomy, effective_date)
                high_water_mark = connection.execute(
                    "SELECT COALESCE(MAX(id), 0) FROM evidence_statements"
                ).fetchone()[0]
                for source in sources:
                    save_source_metadata(connection, source)
                    record_source_attempt(connection, source["id"])
                    try:
                        scan = scan_source(source, taxonomy)
                        max_articles = int(source.get("max_articles", 12))
                        complete_index = (
                            bool(source.get("index_complete", False))
                            and scan.complete_index
                            and len(scan.records) < max_articles
                        )
                        save_records(
                            connection,
                            scan.records,
                            taxonomy_version,
                            index_complete=complete_index,
                        )
                        for article, _ in scan.records:
                            statements = extract_statements(article, taxonomy_version)
                            save_statement_candidates(connection, article, statements)
                            statement_count += len(statements)
                        article_count += len(scan.records)
                    except (OSError, ValueError, RuntimeError) as error:
                        record_source_failure(connection, source["id"], str(error))
                        failed_sources.append(source["id"])
                        print(f"Source {source['id']} failed: {error}", file=sys.stderr)
                        continue
                    record_source_success(connection, source["id"])
                scoring_queue = queue_new_candidate_scores(
                    connection,
                    after_evidence_id=high_water_mark,
                    taxonomy_version=taxonomy_version,
                )
                topic_reviews = connection.execute(
                    """
                    SELECT COUNT(*) FROM topic_candidates
                    WHERE review_status = 'candidate' AND is_current = 1
                    """
                ).fetchone()[0]
                evidence_reviews = connection.execute(
                    """
                    SELECT COUNT(*) FROM evidence_statements
                    WHERE review_status = 'candidate' AND is_current = 1
                    """
                ).fetchone()[0]
            print(
                f"Processed {article_count} article records and {statement_count} "
                f"statement candidates into {args.database}; "
                f"{len(failed_sources)} source failures."
            )
            print(
                f"Review queue: {topic_reviews} topic candidates and "
                f"{evidence_reviews} evidence statements need attention."
            )
            print(
                f"Provisional scoring queue: {scoring_queue['queued']} new items; "
                f"{scoring_queue['without_topic']} had no eligible topic match."
            )
            return 1 if failed_sources else 0
        if args.command == "health":
            coverage_manifest = load_coverage_manifest(args.coverage_manifest)
            with connect(args.database) as connection:
                health_rows = list_source_health(connection)
                coverage_results = calculate_coverage(connection, coverage_manifest)
            unhealthy = not health_rows
            if not health_rows:
                print("No sources are registered.")
            for row in health_rows:
                source_id, name, status, attempted, succeeded, failures, error = row
                status = status or "not scanned"
                print(f"{source_id} - {name}: {status}")
                unhealthy = unhealthy or status != "healthy"
                if attempted:
                    print(f"  Last attempt: {attempted}")
                if succeeded:
                    print(f"  Last success: {succeeded}")
                if failures:
                    print(f"  Consecutive failures: {failures}")
                if error:
                    print(f"  Last error: {error}")
            for result in coverage_results:
                percentage = result.coverage * 100
                required = coverage_manifest.minimum_coverage * 100
                result_status = "PASS" if result.passed else "FAIL"
                print(
                    f"Coverage {result.source_id}: {result.found}/{result.expected} "
                    f"({percentage:.1f}%; required {required:.1f}%) - {result_status}"
                )
                if result.missing_urls:
                    for url in result.missing_urls[:10]:
                        print(f"  Missing expected document: {url}")
                    if len(result.missing_urls) > 10:
                        print(
                            f"  ... and {len(result.missing_urls) - 10} more missing."
                        )
                unhealthy = unhealthy or not result.passed
            return 1 if unhealthy else 0
        if args.command == "report":
            filters = ReportFilters(
                topic=args.topic,
                evidence_stream=args.stream,
                source=args.source,
                model=args.model,
                since=args.since,
                until=args.until,
            )
            filters.validate()
            coverage_manifest = load_coverage_manifest(args.coverage_manifest)
            dated_output = args.dated_output or args.output.with_name(
                f"{date.today().isoformat()}.md"
            )
            with connect(args.database) as connection:
                write_report(
                    connection,
                    args.output,
                    filters,
                    coverage_manifest,
                )
                if dated_output != args.output:
                    write_report(
                        connection,
                        dated_output,
                        filters,
                        coverage_manifest,
                    )
            print(f"Wrote report to {args.output} and dated report to {dated_output}.")
            return 0
        if args.command == "baseline-report":
            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            taxonomy_document = load_json(args.taxonomy)
            effective_date = (
                taxonomy_document.get("effective_date")
                if isinstance(taxonomy_document, dict)
                else None
            )
            coverage_manifest = load_coverage_manifest(args.coverage_manifest)
            dated_output = args.dated_output or args.output.with_name(
                f"{date.today().isoformat()}-baseline.md"
            )
            with connect(args.database) as connection:
                save_taxonomy(connection, taxonomy_version, taxonomy, effective_date)
                write_report(
                    connection,
                    args.output,
                    coverage_manifest=coverage_manifest,
                    provisional_baseline=True,
                )
                if dated_output != args.output:
                    write_report(
                        connection,
                        dated_output,
                        coverage_manifest=coverage_manifest,
                        provisional_baseline=True,
                    )
                count = write_explorer(
                    connection,
                    args.explorer_output,
                    taxonomy_version=taxonomy_version,
                    include_provisional=True,
                )
                snapshot = create_graph_snapshot(
                    connection,
                    taxonomy_version=taxonomy_version,
                    window_start=args.since,
                    window_end=args.until,
                )
            print(
                json.dumps(
                    {
                        "report": str(args.output),
                        "dated_report": str(dated_output),
                        "explorer": str(args.explorer_output),
                        "explorer_observations": count,
                        "graph_snapshot": snapshot,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0
        if args.command == "validate-sources":
            sources = validate_sources(load_json(args.sources))
            print(f"Validated {len(sources)} source configurations.")
            return 0
        if args.command == "evaluate-extractor":
            dataset = load_json(args.dataset)
            if not isinstance(dataset, list):
                raise ValueError(f"Evaluation dataset must be a list: {args.dataset}")
            metrics = evaluate_dataset(dataset)
            print(json.dumps(metrics, sort_keys=True))
            return 0
        if args.command == "evaluate-golden":
            cases = load_golden_set(args.dataset)
            _, taxonomy = load_taxonomy(args.taxonomy)
            calibration_examples = {}
            example_set_version = "none"
            if args.database:
                with connect(args.database) as connection:
                    for case in cases:
                        version, examples = load_active_judge_examples(
                            connection,
                            topic_id=case.topic_id,
                            stream=case.stream,
                        )
                        if example_set_version == "none":
                            example_set_version = version
                        elif version != example_set_version:
                            raise ValueError(
                                "The active calibration set changed during evaluation."
                            )
                        calibration_examples[(case.topic_id, case.stream)] = examples
            result = evaluate_golden_set(
                cases,
                taxonomy=taxonomy,
                judge_specs=args.judge,
                providers_path=args.providers,
                calibration_examples=calibration_examples,
                example_set_version=example_set_version,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "evidence":
            with connect(args.database) as connection:
                if args.evidence_command == "list":
                    statements = list_evidence(
                        connection,
                        status=args.status,
                        limit=args.limit,
                        include_stale=args.include_stale,
                    )
                    if not statements:
                        print("No matching evidence statements.")
                    for statement in statements:
                        (
                            statement_id, statement_type, text, locator, status, summary,
                            reviewer, reviewed_at, current, title, canonical, url, stream,
                            model_version, method, result, limitations,
                        ) = statement
                        print(f"[{status}] #{statement_id} {statement_type} ({stream})")
                        print(f"  {title} - {canonical or url}")
                        if locator:
                            print(f"  Source location: {locator}")
                        if model_version:
                            print(f"  Model/system version: {model_version}")
                        print(f'  Statement: "{text}"')
                        if summary:
                            print(f"  Review: {summary} ({reviewer}, {reviewed_at})")
                        for label, value in (
                            ("Method", method),
                            ("Result", result),
                            ("Limitations", limitations),
                        ):
                            if value:
                                print(f"  {label}: {value}")
                        if not current:
                            print("  Note: statement is from an outdated document version.")
                    return 0
                apply_evidence_review(
                    connection,
                    statement_id=args.id,
                    decision=args.decision,
                    reviewer=args.reviewer,
                    summary=args.summary,
                    statement_type=args.type,
                    subject=args.subject,
                    method=args.method,
                    result=args.result,
                    limitations=args.limitations,
                )
            print(f"Recorded {args.decision} review for evidence statement #{args.id}.")
            return 0
        if args.command == "relationship":
            with connect(args.database) as connection:
                if args.relationship_command == "add":
                    relationship_id = create_relationship(
                        connection,
                        source_statement_id=args.source_statement,
                        target_statement_id=args.target_statement,
                        relationship_type=args.type,
                        source_span=args.source_span,
                        explanation=args.explanation,
                        submitted_by=args.submitted_by,
                    )
                    print(f"Created relationship candidate #{relationship_id}.")
                elif args.relationship_command == "list":
                    relationships = list_relationships(
                        connection,
                        status=args.status,
                        limit=args.limit,
                        include_stale=args.include_stale,
                    )
                    if not relationships:
                        print("No matching relationships.")
                    for row in relationships:
                        (
                            relationship_id, relation_type, span, explanation, status,
                            confidence, reviewer, reviewed_at, review_summary,
                            source_text, source_title,
                            source_canonical, source_url, target_text, target_title,
                            target_canonical, target_url,
                        ) = row
                        print(f"[{status}] #{relationship_id} {relation_type}")
                        print(f"  From: {source_title} - {source_canonical or source_url}")
                        print(f'  "{source_text}"')
                        print(f"  To: {target_title} - {target_canonical or target_url}")
                        print(f'  "{target_text}"')
                        print(f"  Evidence span: {span}")
                        print(f"  Rationale: {explanation}")
                        if confidence is not None:
                            print(f"  Reviewer confidence: {confidence:.2f}")
                        if reviewer:
                            print(f"  Reviewed by: {reviewer} on {reviewed_at}")
                        if review_summary:
                            print(f"  Review summary: {review_summary}")
                else:
                    review_relationship(
                        connection,
                        relationship_id=args.id,
                        decision=args.decision,
                        reviewer=args.reviewer,
                        summary=args.summary,
                        confidence=args.confidence,
                    )
                    print(f"Recorded {args.decision} review for relationship #{args.id}.")
            return 0
        if args.command == "model":
            with connect(args.database) as connection:
                if args.model_command == "release-add":
                    release_id = create_model_release(
                        connection,
                        organization=args.organization,
                        model_name=args.model_name,
                        version_label=args.version,
                        release_date=args.date,
                        source_statement_id=args.evidence_id,
                        submitted_by=args.submitted_by,
                    )
                    print(f"Recorded model release #{release_id}.")
                elif args.model_command == "release-list":
                    releases = list_model_releases(connection)
                    if not releases:
                        print("No model releases recorded.")
                    for row in releases:
                        release_id, organization, name, version, release_date, statement, canonical, url = row
                        print(f"#{release_id} {organization} {name} {version} ({release_date})")
                        print(f"  Evidence: {canonical or url} - {statement}")
                elif args.model_command == "lineage-add":
                    lineage_id = create_model_lineage(
                        connection,
                        predecessor_release_id=args.predecessor,
                        successor_release_id=args.successor,
                        source_statement_id=args.evidence_id,
                        relation_type=args.type,
                        rationale=args.rationale,
                        submitted_by=args.submitted_by,
                    )
                    print(f"Created model lineage candidate #{lineage_id}.")
                elif args.model_command == "lineage-list":
                    lineage = list_model_lineage(connection, status=args.status)
                    if not lineage:
                        print("No matching model lineage records.")
                    for row in lineage:
                        (
                            lineage_id, relation_type, rationale, status, confidence,
                            review_summary, predecessor_org, predecessor_name, predecessor_version,
                            predecessor_date, successor_org, successor_name,
                            successor_version, successor_date, statement, canonical, url,
                        ) = row
                        print(
                            f"[{status}] #{lineage_id} {predecessor_org} "
                            f"{predecessor_name} {predecessor_version} ({predecessor_date}) "
                            f"{relation_type} {successor_org} {successor_name} "
                            f"{successor_version} ({successor_date})"
                        )
                        print(f"  Evidence: {canonical or url} - {statement}")
                        print(f"  Rationale: {rationale}")
                        if confidence is not None:
                            print(f"  Reviewer confidence: {confidence:.2f}")
                        if review_summary:
                            print(f"  Review summary: {review_summary}")
                else:
                    review_model_lineage(
                        connection,
                        lineage_id=args.id,
                        decision=args.decision,
                        reviewer=args.reviewer,
                        summary=args.summary,
                        confidence=args.confidence,
                    )
                    print(f"Recorded {args.decision} review for model lineage #{args.id}.")
            return 0
        if args.command == "urgency":
            with connect(args.database) as connection:
                if args.urgency_command == "add":
                    assessment_id = create_urgency_assessment(
                        connection,
                        topic_id=args.topic,
                        taxonomy_version=args.taxonomy_version,
                        period_start=args.period_start,
                        period_end=args.period_end,
                        urgency_score=args.score,
                        confidence=args.confidence,
                        rationale=args.rationale,
                        uncertainty=args.uncertainty,
                        reviewer=args.reviewer,
                        evidence_statement_ids=args.evidence_id,
                        progress_status=args.progress,
                        assessor_type=args.assessor_type,
                        judge_provider=args.judge_provider,
                        judge_model=args.judge_model,
                    )
                    print(f"Recorded urgency assessment #{assessment_id}.")
                else:
                    filters = ReportFilters(
                        topic=args.topic,
                        since=args.since,
                        until=args.until,
                    )
                    assessments = list_urgency_assessments(connection, filters)
                    if not assessments:
                        print("No matching urgency assessments.")
                    for row in assessments:
                        (
                            assessment_id, topic_id, category, version, period_start,
                            period_end, score, confidence, rationale, uncertainty,
                            reviewer, reviewed_at, progress_status, assessor_type,
                            judge_provider, judge_model,
                        ) = row
                        print(
                            f"#{assessment_id} {category} ({topic_id}; taxonomy {version}) "
                            f"{period_start} to {period_end}: urgency {score}/5 "
                            f"({URGENCY_RUBRIC[score].split(':', 1)[0]})"
                        )
                        assessor = (
                            f"LLM judge {judge_provider}/{judge_model}"
                            if assessor_type == "llm"
                            else f"reviewer {reviewer}"
                        )
                        print(
                            f"  Confidence: {confidence:.2f}; {assessor} "
                            f"on {reviewed_at}; progress: {progress_status}"
                        )
                        print(f"  Rationale: {rationale}")
                        print(f"  Uncertainty: {uncertainty}")
                        for evidence in list_urgency_evidence(connection, assessment_id):
                            evidence_id, text, locator, title, canonical, url = evidence
                            citation = canonical or url
                            if locator and locator.startswith("page:"):
                                citation += f"#page={locator.split(':', 1)[1]}"
                            print(f'  Evidence #{evidence_id}: "{text}" ({title}: {citation})')
            return 0
        with connect(args.database) as connection:
            if args.review_command == "list":
                reviews = list_reviews(
                    connection,
                    status=args.status,
                    limit=args.limit,
                    include_stale=args.include_stale,
                )
                if not reviews:
                    print("No matching review records.")
                for review in reviews:
                    url, canonical, title, publisher, doc_type, published, topic_id, category, pillar, status, excerpt, summary, reviewer, reviewed_at, version, current = review
                    print(f"[{status}] {category} / {topic_id} ({pillar}; taxonomy {version})")
                    print(f"  {title} - {publisher} ({doc_type}; {published or 'date unknown'})")
                    print(f"  {canonical or url}")
                    if excerpt:
                        print(f"  Excerpt: {excerpt}")
                    if summary:
                        print(f"  Review: {summary} ({reviewer}, {reviewed_at})")
                    if not current:
                        print("  Note: this review is no longer current.")
                return 0

            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            apply_review(
                connection,
                article_url=args.url,
                topic_id=args.topic,
                decision=args.decision,
                reviewer=args.reviewer,
                summary=args.summary,
                excerpt=args.excerpt,
                taxonomy=taxonomy,
                taxonomy_version=taxonomy_version,
                new_topic_id=args.new_topic,
                confidence=args.confidence,
                evidence_statement_id=args.evidence_id,
            )
        print(f"Recorded {args.decision} review for {args.topic} on {args.url}.")
        return 0
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
