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
from ai_safety_map.evidence import (
    STATEMENT_TYPES,
    apply_evidence_review,
    evaluate_dataset,
    extract_statements,
    list_evidence,
    save_statement_candidates,
)
from ai_safety_map.ingest import load_json, scan_source, validate_sources
from ai_safety_map.report import write_report
from ai_safety_map.review import apply_review, list_reviews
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-safety-map")
    subparsers = parser.add_subparsers(dest="command", required=True)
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
    report = subparsers.add_parser("report", help="Generate an offline Markdown report")
    report.add_argument("--database", type=Path, default=DEFAULT_DB)
    report.add_argument("--output", type=Path, default=DEFAULT_REPORT)
    report.add_argument("--dated-output", type=Path)
    report.add_argument("--topic")
    report.add_argument(
        "--stream",
        choices=["frontier_claim", "independent_observation"],
    )
    report.add_argument("--source")
    report.add_argument("--model")
    report.add_argument("--since", help="Include publication dates on or after YYYY-MM-DD")
    report.add_argument("--until", help="Include publication dates on or before YYYY-MM-DD")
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
            return 1 if failed_sources else 0
        if args.command == "health":
            with connect(args.database) as connection:
                health_rows = list_source_health(connection)
            if not health_rows:
                print("No sources are registered.")
            for row in health_rows:
                source_id, name, status, attempted, succeeded, failures, error = row
                status = status or "not scanned"
                print(f"{source_id} - {name}: {status}")
                if attempted:
                    print(f"  Last attempt: {attempted}")
                if succeeded:
                    print(f"  Last success: {succeeded}")
                if failures:
                    print(f"  Consecutive failures: {failures}")
                if error:
                    print(f"  Last error: {error}")
            return 0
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
            dated_output = args.dated_output or args.output.with_name(
                f"{date.today().isoformat()}.md"
            )
            with connect(args.database) as connection:
                write_report(connection, args.output, filters)
                if dated_output != args.output:
                    write_report(connection, dated_output, filters)
            print(f"Wrote report to {args.output} and dated report to {dated_output}.")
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
