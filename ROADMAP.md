# Build Plan

## Product goal

Maintain a dated, source-linked map of AI safety topics, relationships, and reported changes. The system should help researchers notice shifts in attention, new concerns, and changes in evidence while making provenance and uncertainty visible.

## Core principles

1. **Traceability:** Every stored statement or topic candidate links to a source URL and publication date where available.
2. **Claim/observation separation:** Frontier-lab claims and independent research observations remain distinct in storage, charts, and reports. Neither label implies truth.
3. **Human review before assertion:** Automated topic matches are suggestions. Do not present an inferred classification, severity, trend, or causal edge as a verified finding without review.
4. **No popularity-as-risk proxy:** Article volume and keyword counts may describe publication activity, but cannot stand in for challenge size or urgency.
5. **Incremental, extensible sources:** Source configuration and taxonomy should allow new labs and categories without changing the storage model.
6. **Respectful collection:** Prefer public indexes and feeds, rate-limit requests, identify the client, honor source terms and robots policies, and retain links/short analytical excerpts rather than republishing whole articles.

## MVP delivered in this repository

- Four configured indexes: Anthropic Alignment, OpenAI Safety & Alignment, METR, and Redwood Research.
- Python CLI for scanning those indexes and producing an offline Markdown report.
- SQLite persistence for article metadata, candidate taxonomy matches, and run timestamps.
- Starter taxonomy based on the supplied broad-area map, with alignment and control topics.
- Tests using local HTML fixtures; no network access is required for tests.
- No model/system-card PDF extraction, LLM claim extraction, graph database, dashboard, daily scheduler, or severity scoring yet.

## Phased implementation plan

### Phase 1 — Evidence and taxonomy foundations

**Status: Complete.** The repository now includes a versioned taxonomy and cited references, explicit evidence/citation/retention policy, document provenance metadata, and a human review workflow that preserves decisions across rescans and database upgrades.

- Refine a versioned taxonomy from the supplied map and literature review. Start with interpretability, evaluations, agent safety/control, alignment theory, robustness, governance, security/cyber, and biosecurity where technically relevant.
- Define labels for the two evidence streams and record publisher, document type, model/system version, publication date, retrieval date, and canonical URL.
- Add a review workflow for accepting, rejecting, or editing candidate topic tags and for capturing concise, source-grounded summaries.
- Establish citation, copyright, retention, and source-collection rules.

The next planned phase is source coverage and document extraction, including system cards, policy versions, linked PDFs, and resumable crawl checkpoints.

### Phase 2 — Source coverage and document extraction

**Status: Complete.** Added configured indexes for Anthropic and OpenAI model system cards, Anthropic Responsible Scaling Policy versions, and broader OpenAI/METR/Redwood research; added bounded HTML/PDF extraction with page references, content hashes, version history, standard next-link pagination, per-source checkpoints, and conservative removal detection. Incomplete indexes are never treated as authoritative removal lists.

- Add source-specific discovery for Anthropic and OpenAI system/model cards published since 2023, Anthropic RSP versions and Alignment blog posts, OpenAI safety/alignment articles, METR reports/blogs, and Redwood Research work.
- Handle HTML, linked PDFs, publication-date variations, standard next-link pagination, canonical URLs, edits, and duplicate versions.
- Track crawl checkpoints per source; resume safely and distinguish new, changed, and removed documents.
- Keep extraction deterministic and auditable; store extracted text only where permitted and preserve document/page references.

The next planned phase is structured extraction of attributable evidence statements from the collected sources, with review gates and source spans.

### Phase 3 — Claim and observation extraction

**Status: Complete.** Added deterministic sentence-level candidates for publisher claims, measurements, external critiques, and policy commitments. Candidates retain exact offsets/page locations, evidence stream, source date, model version, and taxonomy version; reviewers can accept/reject and annotate method, result, and limitations. A labeled evaluation set reports precision/recall/F1; extracted statements remain unpublished until reviewed.

- Extract atomic, attributable statements with source spans, dates, subject/model/version, method, result, limitations, and evidence stream.
- Initially present machine-generated extraction for human review; store reviewer decision and taxonomy version.
- Separate a publisher's assertion, an observed measurement, an external critique, and a policy commitment. Do not merge conflicting sources into one unqualified fact.
- Add focused evaluation sets and measure extraction precision/recall before allowing automatic publication.

The next planned phase is to normalize evidence, taxonomy tags, model lineage, and reviewed relationships in the relational store.

### Phase 4 — Temporal data and relationships

**Status: Complete.** Added normalized source and taxonomy records, reviewed topic assessments with content hashes, append-only review events, source-linked evidence relationships, evidence-backed model releases and lineage, and report/CLI workflows. Accepted relationships and lineage links are excluded when their cited evidence is no longer current.

- Keep the initial relational store (SQLite for local MVP; PostgreSQL for a shared service) as the system of record.
- Add normalized tables for sources, documents/versions, evidence statements, taxonomy nodes, reviewed tags, relationships, and review history.
- Represent each relationship with direction/type, date, source span, explanation, confidence, and reviewer status. Keep causal edges separate from association or co-occurrence.
- Add model/release lineage and compare successive versions only when evidence supports the comparison.
- Introduce a graph database only if measured query needs justify duplicating graph data; generate graph views from the relational source of truth.

The next planned phase is analysis and reporting, including filters, trends, and explicit reviewer assessments without false precision.

### Phase 5 — Analysis and reporting

**Status: Complete for the local, review-gated map.** Added report filters for topic, evidence stream, source, model/version, and publication dates; an annual all-topic attention heatmap split by evidence stream; year-by-year alignment/cross-cutting/control topic networks; and date-stamped reports. Network nodes use explicit urgency assessments for size, and progress is separately recorded. Dashed co-mention edges remain candidate associations; solid directed topic links require accepted evidence relationships. Human and LLM judge scores retain separate attribution; this release records LLM assessments but does not call providers.

- Build filters and plots by topic, evidence stream, source, model/version, and time. Keep every taxonomy topic visible over the annual timeline rather than restricting the map to the most-mentioned topics.
- Draw alignment, control, and cross-cutting topics as linked nodes over time. Distinguish co-mention candidates from reviewed relationships and causal edges.
- Show publication attention separately from assessed challenge severity and confidence.
- Allow expert-reviewed or separately attributed LLM urgency and progress assessments with rationale, source links, uncertainty, confidence, provider/model identity, and an explicit state (`emerging`, `active`, `mitigation_underway`, `partially_resolved`, `resolved`, or `unassessed`). Never infer severity or resolution from mention counts.
- Generate a dated report per run containing new/changed documents, reviewed findings, unresolved candidates, trend caveats, and direct citations.

The next planned phase is operational reliability and source expansion, with scheduling gated on observability, retries, and review notifications.

### Phase 6 — Operations and expansion

**Status: Complete.** Added strict source-configuration validation, bounded retries for transient fetch failures, persistent per-source health and failure history, nonzero scan results when any source fails, review-queue notices, taxonomy change guidance, and a Windows daily-run script with transcript logging. Scheduling remains an operator action; no multi-user service or external notification integration is enabled without an access-control and deployment specification.

- Add scheduled daily discovery after reliable per-source checkpoints, retries, rate limits, monitoring, and review notifications are in place.
- Add new labs and AI-safety organizations through source configuration and validation, not source-specific assumptions in core code.
- Deploy a multi-user API/UI only after access control, database migration, backup, and data-retention needs are specified.
- Maintain source health checks, taxonomy changelog, extraction quality metrics, and reproducible report snapshots.

Daily discovery can be enabled using the documented Windows Task Scheduler setup after operators review source terms and runtime requirements. Failures are visible through `ai-safety-map health`, scan exit codes, and dated reports; pending review counts are emitted for local notification/logging.

### Follow-up — Optional independent LLM judge

Add a separate, explicitly invoked provider integration for scoring urgency and progress from compact summaries and accepted evidence excerpts only. Require provider/model attribution and confidence, retain each judge's assessment separately from human review, display disagreement, and never call a provider from scheduled scans or report generation.

## Data model (target)

| Entity | Important fields |
|---|---|
| Source | id, organization, evidence stream, source type, index URL, collection policy |
| Document | canonical URL, source, title, publication/updated/retrieved dates, document type, model/version, content hash |
| Evidence statement | document, exact source span/page, concise summary, statement type, extraction/review status |
| Topic | stable id, parent, definition, aliases, taxonomy version |
| Topic assessment | evidence statement, topic, reviewer, confidence, rationale |
| Urgency assessment | topic, reviewer, time window, explicit rubric score, confidence, rationale, uncertainty, evidence links |
| Progress assessment | topic, assessor type, reviewer or LLM provider/model, period, explicit status, confidence, rationale, uncertainty, evidence links |
| Relationship | source/target topics, relation type, direction, time/model scope, evidence span, confidence, review status; co-mentions stay candidate-only |
| Run | source, start/end time, checkpoint, counts, errors, software/taxonomy versions |

Weights should be assessments attached to a topic and time window, with a stated rubric and reviewer—not an intrinsic property of a mention. A null/unassessed value is preferable to a fabricated score.

## Risks and mitigations

- **Source changes or incomplete indexes:** use per-source adapters, checkpoints, and crawl-health reporting; do not silently treat an empty scan as no new research.
- **False topic matches:** label keyword matches as candidates, include context, and require review for published findings.
- **False trend or causal claims:** distinguish article volume, evidence, assessment, and causal relationships; show data gaps and uncertainty. A drop in publication attention is not evidence that a challenge is solved.
- **Version confusion:** track publication and update dates, document versions, model releases, and canonical links separately.
- **Content rights and availability:** store metadata and minimal analytical excerpts; link to and respect the original publisher's policies.
- **Credential leakage:** public repo excludes local environment files and databases; public ingestion does not require credentials.

## Definition of MVP success

- A clean install can scan configured indexes, persist idempotent article records, and generate a cited report.
- Offline tests cover URL filtering, parsing, duplicate handling, taxonomy candidates, and report generation.
- Every displayed topic is marked as a candidate or reviewed assessment, and every record has a source link.
- Every taxonomy node is visible on the temporal topic map; node size and progress state are unassessed until an attributable, evidence-linked assessment exists.
- A partial/failed source scan is surfaced as an error rather than reported as a successful empty result.
