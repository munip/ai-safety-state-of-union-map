from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from ai_safety_map.evidence import (
    STATEMENT_TYPES,
    apply_evidence_review,
    evaluate_dataset,
    extract_statements,
    list_evidence,
    save_statement_candidates,
)
from ai_safety_map.ingest import load_json, scan_source
from ai_safety_map.report import write_report
from ai_safety_map.review import apply_review, list_reviews
from ai_safety_map.storage import connect, save_records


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
    report = subparsers.add_parser("report", help="Generate an offline Markdown report")
    report.add_argument("--database", type=Path, default=DEFAULT_DB)
    report.add_argument("--output", type=Path, default=DEFAULT_REPORT)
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
            sources = load_json(args.sources)
            taxonomy_version, taxonomy = load_taxonomy(args.taxonomy)
            article_count = 0
            statement_count = 0
            with connect(args.database) as connection:
                for source in sources:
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
            print(
                f"Processed {article_count} article records and {statement_count} "
                f"statement candidates into {args.database}."
            )
            return 0
        if args.command == "report":
            with connect(args.database) as connection:
                write_report(connection, args.output)
            print(f"Wrote report to {args.output}.")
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
                        print("  Note: no longer matched by the current keyword pass.")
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
            )
        print(f"Recorded {args.decision} review for {args.topic} on {args.url}.")
        return 0
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
