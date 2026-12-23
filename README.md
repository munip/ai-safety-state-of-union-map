# AI Safety State-of-the-Union Map

An evidence-first project for tracking how frontier AI labs describe safety work and how independent evaluators report safety-relevant observations. The long-term goal is to map topics, relationships, and changes over time without treating a publisher's claims as ground truth.

## Latest report: December 23, 2026

This snapshot indexes **225 current publications** across eight configured sources: 91 frontier-lab publications and 134 independent observations. All eight sources report healthy after successful scans, including the retried METR article and Anthropic system-card and Responsible Scaling Policy indexes. The Redwood Research Blog reached its configured 100-link scan cap, so its coverage is partial.

Automated matching produced **233 topic candidates** and **3,959 evidence-statement candidates**; these are unreviewed and are not verified findings. Publication counts measure source activity, not safety risk or severity.

- [Read the full report](docs/reports/2026-12-23.md)
- [Annual topic attention heatmap](docs/reports/2026-12-23-topics.svg)
- [2026 alignment/control topic network](docs/reports/2026-12-23-map-2026.svg)

The map shows every taxonomy topic across alignment, cross-cutting, and control lanes. This snapshot has 162 year-specific candidate co-mention edges, no accepted topic links, and no urgency/progress assessments. Dashed links are candidate co-mentions within a publication, not causal relationships; solid arrows require an accepted, cited relationship. For readability, the network suppresses one-off co-mentions and the full report lists cross-pillar candidates with source links. Publication activity is shown separately from assessed urgency. Node sizes stay unassessed until a human or separately attributed judge records an urgency score and progress status.

![Annual topic attention by evidence stream](docs/reports/2026-12-23-topics.svg)

![2026 AI safety topic relationships across alignment and control](docs/reports/2026-12-23-map-2026.svg)

## Current MVP

The first version is a small Python command-line tool. It discovers research, model/system-card, policy, and report links from eight public indexes, extracts HTML and PDF text for transient matching, stores metadata and candidate matches in a local SQLite database, and writes a Markdown report.

The first release is intentionally conservative:

- Anthropic and OpenAI articles are recorded as **frontier-lab claims**.
- METR and Redwood Research articles are recorded as **independent observations**; this label does not mean independently verified ground truth.
- Topic matches are **unreviewed candidates**, not extracted or verified claims.
- The versioned starter taxonomy is grounded in the supplied map and linked primary references. It is an evolving working classification, not an exhaustive ontology.
- The source list includes Anthropic's alignment blog, model system cards, and Responsible Scaling Policy versions; OpenAI's safety/alignment and model system-card indexes; METR research; and Redwood Research's blog and research index.
- PDF matches retain page numbers in their supporting excerpts. Extracted document bodies are not persisted.
- Challenge weights and causal relationships are not inferred from article counts or keyword frequency.
- Index discovery follows standard `rel="next"` links up to 20 pages per source by default. Source completion checkpoints are stored after each successful index scan; an incomplete source is safely retried from its index on the next run. A document is marked removed only for an explicitly complete index that was fetched below its configured caps.
- Collection fetches public pages only. Review source terms and robots policies before expanding collection.

## Requirements

- Python 3.11 or newer
- Internet access for `scan`; `report` works offline

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
ai-safety-map scan
ai-safety-map report
```

By default, the database is `data/state.db`; report writes `reports/latest.md`, a date-stamped report, and matching SVG chart files. Generated outputs and the database are local and ignored by Git. Filter reports by topic, evidence stream, source ID, model/version, or publication date:

```powershell
ai-safety-map scan --database data/state.db --sources data/sources.json --taxonomy data/taxonomy.json
ai-safety-map report --database data/state.db --output reports/latest.md
ai-safety-map report --topic interpretability --stream independent_observation `
  --source metr-blog --since 2024-01-01 --until 2026-12-31
```

Review topic candidates manually:

```powershell
ai-safety-map review list --database data/state.db
ai-safety-map review apply --database data/state.db --taxonomy data/taxonomy.json `
  --url "https://example.org/research" --topic goal-misgeneralization `
  --decision accept --reviewer "reviewer-name" `
  --summary "The source describes a specified goal failing to generalize." `
  --excerpt "Paste a short supporting passage from the cited source."
```

Use `--decision reject`, `--decision classify` (add a missed topic), or `--decision reclassify --new-topic <id>` as appropriate. Accepted classifications require both a concise source-grounded summary and an excerpt. The original article URL remains attached to every review.

To make a reviewed evidence relationship appear between topic nodes, link each accepted topic review to an accepted statement from the same article with `--evidence-id <statement-id>`. Topic co-mentions stay dashed candidates until a reviewer records and accepts a source-linked relationship.

The scanner also creates deterministic, rule-based evidence-statement candidates. These are sentence-level suggestions, not verified claims:

```powershell
ai-safety-map evidence list --database data/state.db
ai-safety-map evidence apply --database data/state.db --id 12 `
  --decision accept --reviewer "reviewer-name" `
  --summary "The statement reports a measured evaluation result." `
  --type observed_measurement --method "Benchmark evaluation" `
  --result "4 of 10 tasks completed" --limitations "Small test set"
ai-safety-map evaluate-extractor
```

`evaluate-extractor` reports precision, recall, and F1 on the small labeled set in `data/evidence-evaluation.json`. Keep extracted statements in the review queue unless a human accepts them; the CLI does not auto-publish extractor output.

The scanner is idempotent on canonical article URLs and records content hashes, observed document versions, per-source checkpoints, and new/changed/removed status. Each index has configurable link and page caps; the broader indexes currently allow up to 100 links per scan. Preserve the SQLite database between runs to retain history. Nonstandard pagination and automatic removal detection for incomplete indexes remain future work.

Urgency assessments are explicit reviewer judgments, never inferred from mentions or publication volume. They require a taxonomy topic, time window, confidence, rationale, uncertainty, and at least one accepted/current evidence statement:

```powershell
ai-safety-map urgency add --database data/state.db --topic interpretability `
  --taxonomy-version 1.0.0 --period-start 2026-01-01 --period-end 2026-06-30 `
  --score 3 --confidence 0.7 --reviewer "reviewer-name" `
  --rationale "Why this concern merits the selected priority." `
  --uncertainty "What evidence or scope limitations remain." `
  --progress mitigation_underway --evidence-id 18
ai-safety-map urgency list --database data/state.db --topic interpretability
```

The five-point rubric is Monitor, Low, Moderate, High, and Critical. Progress is separately recorded as emerging, active, mitigation underway, partially resolved, resolved, or unassessed; it must not be inferred from publication counts. Each assessment links directly to accepted, current source statements. LLM judge scores can be recorded with `--assessor-type llm --judge-provider <provider> --judge-model <model>` and remain separate from human assessments. No provider is called during scans or report generation. New assessments supersede earlier assessments from the same assessor while preserving their history.

Record source-supported links between reviewed evidence statements, and model releases with evidence-backed lineage:

```powershell
ai-safety-map relationship add --database data/state.db `
  --source-statement 12 --target-statement 18 --type contradicts `
  --source-span "The papers report different outcomes." `
  --explanation "The independent result challenges the publisher's evaluation." `
  --submitted-by "reviewer-name"
ai-safety-map relationship list --database data/state.db
ai-safety-map relationship apply --database data/state.db --id 3 `
  --decision accept --reviewer "reviewer-name" `
  --summary "The cited passages address the same evaluation." --confidence 0.8
ai-safety-map model release-add --database data/state.db `
  --organization "Example Lab" --model-name "Example" --version "v2" `
  --date 2026-03-01 --evidence-id 18 --submitted-by "reviewer-name"
ai-safety-map model release-list --database data/state.db
```

Lineage proposals use `ai-safety-map model lineage-add` and can be listed or reviewed with `lineage-list` and `lineage-apply`. Releases and relationships require accepted, current evidence statements; accepted assessments and links appear in the report only while their supporting source version is current. A reviewed causal relationship is a reviewer interpretation, not proof of causation.

## Project plan

See [ROADMAP.md](ROADMAP.md) for the staged research, data, visualization, and automation plan, including source coverage and safeguards against false precision.

## Data and interpretation

The SQLite database stores normalized source metadata, versioned taxonomy nodes, article records and versions, topic-match candidates, sentence-level evidence candidates, reviewed topic assessments, evidence relationships, model releases and lineage, review history, and per-source scan checkpoints. Article records include publisher, document type, canonical URL, publication/update/retrieval dates, content hashes, and a model/system version when explicitly available. Evidence candidates retain exact source text, character offsets, PDF page locators, evidence stream, and taxonomy version.

The project distinguishes source type from evidence quality. Frontier-lab publications may contain claims, results, policy commitments, or descriptions of evaluations. Independent research publications may contain measurements or critiques, but are not automatically ground truth. Reports must preserve that distinction and cite the original article.

See [docs/evidence-and-data-policy.md](docs/evidence-and-data-policy.md) for collection, citation, review, and retention rules. Taxonomy references are listed in [data/references.json](data/references.json).

## Operations

Validate source configuration before adding an organization or changing an index; this command does not fetch the network:

```powershell
ai-safety-map validate-sources --sources data/sources.json
ai-safety-map health --database data/state.db
```

Network fetches keep the one-request-per-second per-host limit and retry transient network failures, HTTP 429 responses, and server errors up to three attempts. A scan continues to later sources after a known per-source failure, records the error, and exits nonzero; failed sources do not advance their checkpoints. Inspect `health` and the report's collection-wide health/change sections before treating a run as complete. Successful sources reset their consecutive-failure count.

On Windows, `scripts/run_daily.ps1` runs a scan, writes reports, displays health, and appends a transcript under the ignored `logs/` directory. To schedule it, create a daily task in Windows Task Scheduler with:

- **Program:** `powershell.exe`
- **Arguments:** `-NoProfile -File "C:\path\to\AISafetyClaimsMap\scripts\run_daily.ps1"`
- **Start in:** the repository root

Review the source terms, machine availability, account permissions, and your organization's PowerShell execution policy before enabling a task. The repository does not create or activate a scheduled task automatically. No external notification credentials are required; failures and pending review counts are printed and included in generated reports.

The current taxonomy version and change procedure are recorded in [docs/taxonomy-changelog.md](docs/taxonomy-changelog.md). The extractor evaluation command remains a small regression check, not a production accuracy guarantee.

## Development

Run the focused test suite:

```powershell
python -m unittest discover -s tests -v
```

## Security

Never commit tokens, `.env` files, API keys, or private credentials. This MVP does not need a GitHub token or an LLM API key.
