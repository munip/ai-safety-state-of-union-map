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
- The source list includes Anthropic's alignment blog, model system cards, and Responsible Scaling Policy versions; OpenAI's safety/alignment and Deployment Safety hubs; METR research; and Redwood Research's blog and research index.
- PDF matches retain page numbers in their supporting excerpts. Extracted document bodies are not persisted.
- Challenge weights and causal relationships are not inferred from article counts or keyword frequency.
- Publications without reliable dates remain explicitly undated; retrieval time is never used as a publication date.
- Listing link text and dates are retained alongside each article. A full date from the listing is used only when the article page supplies no date; month-only listing text is preserved without inventing a day.
- System-card model identities are resolved only from explicit card titles or curated URL aliases, with the resolution source stored separately. Unknown identities remain null; publication dates are not reused as model-release dates.
- Index discovery follows standard `rel="next"` links up to 20 pages per source by default and supports validated supplemental URLs for official sitemap entries. Source completion checkpoints are stored after each successful index scan; an incomplete source is safely retried from its index on the next run. A document is marked removed only for an explicitly complete index that was fetched below its configured caps.
- `health` compares configured expected documents with current records and exits unsuccessfully when any source is unhealthy or coverage falls below the manifest's 95% threshold. The manifests identify their index and scope; count-based baselines are explicitly labeled where an exact URL list is not yet available.
- Collection fetches public pages only. Review source terms and robots policies before expanding collection.

## Requirements

- Python 3.11 or newer
- Internet access for `scan`; `report` works offline. Model judging needs an
  available open-weight model gateway.

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
ai-safety-map scan
ai-safety-map report
```

By default, the database is `data/state.db`; report writes `reports/latest.md`, a date-stamped report, and matching SVG chart files. The database and working outputs are ignored by Git; publish selected dated reports, charts, and explorer snapshots under `docs/reports/` so they are versioned. Filter reports by topic, evidence stream, source ID, model/version, or publication date:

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

### Passage-level taxonomy classification

The open-weight multi-label classifier runs on current evidence passages and
stores provisional topic labels, model identity, and novel-topic suggestions in
SQLite. It does not accept the evidence or replace reviewed topic tags. The
first invocation queues eligible current statements for the selected taxonomy
version; `--limit` caps model calls, and failed requests require an explicit
retry:

```powershell
ai-safety-map classify-pending --model groq/qwen/qwen3.8-27b --limit 10
ai-safety-map classify-pending --model nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b `
  --limit 50 --workers 5
ai-safety-map classification-list --status pending
ai-safety-map classification-list --status classified --novel-only
ai-safety-map classify-pending --model groq/qwen/qwen3.8-27b `
  --limit 10 --retry-failed
```

Novel suggestions and classified passages with no suitable topic can be
inspected with `--novel-only`; pending and failed items are available through
the corresponding `--status`. The CLI defaults to five workers; `--workers`
accepts 1–5 concurrent passages. Provider request-rate limits still apply
across those workers. The limiter is process-local, so do not run multiple
classification processes against the same rate-limited provider
simultaneously. Each invocation processes at most 50 passages; a long-running
queue-draining command remains pending. The classifier never creates taxonomy
nodes automatically. Human evaluation files use this shape:

```json
[
  {
    "evidence_statement_id": 12,
    "expected_topic_ids": ["agent-oversight", "scheming-deception-evals"]
  }
]
```

Run `ai-safety-map evaluate-classification --dataset <labeled-cases.json>` to
report coverage and per-topic precision/recall for stored labels. Missing
predictions count as empty labels. The 100-passage acceptance target remains
dependent on human annotations; model-produced labels are not gold data.

### Optional open-weight model judging

The `score-evidence` command scores a human-accepted, current evidence statement
with two distinct open-weight model vendors. It persists the
individual validated answers, source locator/hash, returned model identities,
rubric and prompt versions, calibration-example-set version, agreement, and
audit flags in SQLite. Disagreements retain both
answers and leave the consensus CL null. When both judges return a valid CL,
their mean is shown as a separate, potentially fractional provisional estimate;
both individual scores and audit flags remain visible. Machine confidence
remains null and uncalibrated. The rubric is `cl_v1` (0–9 plus null), distinct
from the existing 1–5 reviewer-urgency scale.

Judge quotes are matched to a contiguous sequence of source words and stored
using the exact original passage excerpt; whitespace, capitalization, and
punctuation differences are tolerated, but paraphrases or omitted words are
not. Invalid enum errors report the allowed values to make failed calls easier
to diagnose.

The selected NIM judge pair for the current-evidence pilot is Nemotron
(`nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b`) and Laguna
(`nvidia/poolside/laguna-xs-2.1`). The pilot status, exact bounded commands,
remaining full-backfill implementation, and report-generation steps are tracked
in [ROADMAP.md](./ROADMAP.md). Do not treat the bounded `score-pending` command
as a full historical backfill: it scores only evidence already in its queue.

```powershell
ai-safety-map evidence list --status accepted
ai-safety-map score-evidence --database data/state.db --id 18 `
  --topic multi-agent-dynamics `
  --judge groq/qwen/qwen3.8-27b `
  --judge groq/openai/gpt-oss-120b
ai-safety-map explorer --database data/state.db --output reports/explorer.html
```

The Groq routes above were live-tested with the scoring prompt; gateway
availability, rate limits, and retention policies still apply. They are
different model families (Qwen/Alibaba and GPT-OSS/OpenAI) even though they use
the same gateway. Credentials may be supplied through the provider's environment
variable or imported in memory from the user's `~\.free-coding-models.json`;
values are never logged or written to this project's database. The local `fcm`
route still requires the free-coding-models daemon. The scorer verifies that the
two requested and returned model identifiers belong to different recognized
open-weight families. It sends only the accepted evidence passage and
topic/source metadata, not the stored document body. This direct command refuses
stale or unaccepted statements, and gateway failures do not create partial
observations.

For a human-in-the-loop batch, `scan` queues only newly inserted, current
evidence candidates that have a current non-rejected topic match; it does not
backfill the existing evidence backlog. It makes no model calls. After a
successful scan, `scripts/run_daily.ps1` runs `score-pending` with a default cap
of 10 statements and the two Groq models shown above. Override the pair and cap
with `-Judge` and `-ScoringLimit`, or disable daily judging with
`-SkipScoring`. A pending batch can also be run directly:

```powershell
ai-safety-map score-pending --limit 10 `
  --judge groq/qwen/qwen3.8-27b `
  --judge groq/openai/gpt-oss-120b

# Requeue failed items once for a bounded retry pass.
ai-safety-map score-pending --limit 10 --retry-failed `
  --judge groq/qwen/qwen3.8-27b `
  --judge groq/openai/gpt-oss-120b
```

Candidate scores are provisional: observation review does not accept the
underlying evidence, and provisional observations are excluded from the public
explorer/trend data until the separate evidence-review acceptance. Provider,
validation, and rate-limit failures are reported; an incomplete judge pair is
never persisted. Failed queue rows are retried only with `--retry-failed`.
Use that flag once at the start of a retry pass; repeating it in every loop
batch can requeue the same failures indefinitely.
List provisional scores, including agreements that do not need an audit, with
`ai-safety-map observation list --status provisional`.

The local HTML explorer keeps frontier claims and independent observations
separate, plots only dated consensus scores, and displays undated, disputed, and
audit-required records explicitly. It has no external runtime dependencies.
`judge-passage` remains available for non-persistent one-off judging.

### Human review and golden-set evaluation

Machine observations can be reviewed without changing the saved vendor answers.
Accepting or rejecting records the reviewer, rationale, and before/after state;
correcting an observation requires E/S/P/M labels, direction, mitigation basis,
and a verbatim source quote. The Challenge Level is derived from the corrected
labels. Judge responses remain available in the audit history.

```powershell
ai-safety-map observation list --database data/state.db --status needs-audit
ai-safety-map observation review --database data/state.db --id 23 `
  --decision accept --reviewer "reviewer-name" `
  --summary "Reviewed the source and judge responses."
ai-safety-map observation review --database data/state.db --id 24 `
  --decision correct --reviewer "reviewer-name" `
  --summary "The source supports the corrected labels." `
  --evidence-stage E5 --severity S2 --prevalence P1 --mitigation M2 `
  --mitigation-basis tested --direction worse --quote "<verbatim source quote>"
ai-safety-map observation history --database data/state.db --id 24
```

Human-rejected observations remain visible in the ledger but are excluded from
the explorer's trend chart. Candidate observations can be reviewed without
changing their separate evidence-review status. Only a human-corrected
observation on separately accepted, current evidence can be explicitly
promoted as a calibration example:

```powershell
ai-safety-map observation promote-example --database data/state.db --id 24 `
  --reviewer "reviewer-name" --summary "Approved for future judge calibration."
```

Each approval creates an immutable example-set version; future prompts include
at most three approved examples matching the topic and evidence stream. Scores
record the prompt and example-set versions used. Corrections are not promoted
automatically, and the human-labeled golden set is not automatically used as
prompt material. `data/golden-set.json` is a small, user-labeled
starter set; its three cases are a regression seed, not a quality guarantee.
The labeled cases do not accept their source statements in `data/state.db`;
direct `score-evidence` still requires a separate human acceptance decision.
Evaluate two different open-weight model vendors explicitly with:

```powershell
ai-safety-map evaluate-golden `
  --database data/state.db `
  --judge groq/qwen/qwen3.8-27b `
  --judge groq/openai/gpt-oss-120b
```

Evaluation sends only each listed passage, matching active approved examples,
and topic/source metadata to the gateways; it does not send expected labels. It
compares returned E/S/P/M labels and derived Challenge Levels with the human
labels, writes no scoring rows, and reports prompt/example versions,
per-model accuracy, and failures.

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

The SQLite database stores normalized source metadata, versioned taxonomy nodes, article records and versions, topic-match candidates, sentence-level evidence candidates, reviewed topic assessments, persisted observations and per-judge results, append-only human observation reviews, evidence relationships, model releases and lineage, review history, and per-source scan checkpoints. Article records include publisher, document type, canonical URL, publication/update/retrieval dates, content hashes, and a model/system version when explicitly available. Evidence candidates retain exact source text, character offsets, PDF page locators, evidence stream, and taxonomy version.

The project distinguishes source type from evidence quality. Frontier-lab publications may contain claims, results, policy commitments, or descriptions of evaluations. Independent research publications may contain measurements or critiques, but are not automatically ground truth. Reports must preserve that distinction and cite the original article.

See [docs/evidence-and-data-policy.md](docs/evidence-and-data-policy.md) for collection, citation, review, and retention rules. Taxonomy references are listed in [data/references.json](data/references.json).

## Operations

Validate source configuration before adding an organization or changing an index; this command does not fetch the network:

```powershell
ai-safety-map validate-sources --sources data/sources.json
ai-safety-map health --database data/state.db
```

Network fetches keep the one-request-per-second per-host limit and retry transient network failures, HTTP 429 responses, and server errors up to three attempts. A scan continues to later sources after a known per-source failure, records the error, and exits nonzero; failed sources do not advance their checkpoints. Inspect `health` and the report's collection-wide health/change sections before treating a run as complete. Successful sources reset their consecutive-failure count.

On Windows, `scripts/run_daily.ps1` runs a scan, then bounded classification,
relationship extraction, and scoring batches. It writes current and dated
findings reports plus the provisional baseline report/explorer under
`docs/reports/`, persists a reproducible graph snapshot, and checks source
health; it appends a transcript under the ignored `logs/` directory. Each
machine queue is resumable, and failures remain visible in SQLite. The configured
remote gateways are rate-limited and HTTP 429 responses honor retry delays.
Score batches target the current taxonomy version; pending work from older
versions remains visible as historical queue state rather than blocking current
scores.
Processing failure does not prevent report/health generation, but makes the
script exit nonzero. To schedule it, create a daily task in Windows Task
Scheduler with:

- **Program:** `powershell.exe`
- **Arguments:** `-NoProfile -File "C:\path\to\AISafetyClaimsMap\scripts\run_daily.ps1"`
- **Start in:** the repository root

Review the source terms, machine availability, account permissions, and your organization's PowerShell execution policy before enabling a task. The repository does not create or activate a scheduled task automatically. No external notification credentials are required; failures and pending review counts are printed and included in generated reports.

The current taxonomy version and change procedure are recorded in [docs/taxonomy-changelog.md](docs/taxonomy-changelog.md). The extractor evaluation command remains a small regression check, not a production accuracy guarantee.

Generate a one-off, clearly labeled machine-only baseline without changing
evidence acceptance or observation review status:

```powershell
ai-safety-map baseline-report `
  --database data/state.db `
  --output docs/reports/baseline.md `
  --explorer-output docs/reports/baseline-explorer.html
```

The baseline command also persists a graph snapshot in SQLite. The default
`explorer` remains acceptance-gated; use `--include-provisional` only for an
explicit machine-only view. `extract-relationships` creates source-quoted
provisional candidates separately from the reviewed relationship ledger.

## Development

Run the focused test suite:

```powershell
python -m unittest discover -s tests -v
```

## Security

Never commit tokens, `.env` files, API keys, or private credentials. Scanning and reporting require no LLM API key; the optional judge uses a configured free gateway or a local open-weight model.
