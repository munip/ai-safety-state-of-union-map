from __future__ import annotations

import argparse
from pathlib import Path
import sys

from ai_safety_map.ingest import load_json, scan_sources
from ai_safety_map.report import write_report
from ai_safety_map.storage import connect, save_records


DEFAULT_DB = Path("data/state.db")
DEFAULT_SOURCES = Path("data/sources.json")
DEFAULT_TAXONOMY = Path("data/taxonomy.json")
DEFAULT_REPORT = Path("reports/latest.md")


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
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "scan":
            sources = load_json(args.sources)
            taxonomy = load_json(args.taxonomy)
            records = scan_sources(sources, taxonomy)
            with connect(args.database) as connection:
                save_records(connection, records)
            print(f"Processed {len(records)} article records into {args.database}.")
            return 0
        with connect(args.database) as connection:
            write_report(connection, args.output)
        print(f"Wrote report to {args.output}.")
        return 0
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
