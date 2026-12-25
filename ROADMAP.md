# Gap-Closure Roadmap

Revised 2026-12-24 against the state-of-the-union requirements, gap analysis, and
scoring ontology supplied with this project. The earlier phases remain the
collection and review foundation; this roadmap replaces their old follow-up plan.

## Product outcome

For any AI alignment or control sub-area, show what frontier labs claim and what
independent researchers observe over time, tied to source passages and model
releases. Show uncertainty, disagreements, publication attention, and coverage
separately; do not treat a source's claim or an independent result as ground truth.

## Decisions and interpretation

- **Storage:** keep SQLite as the system of record. It fits this local daily
  workload; project graph views from persisted observations rather than introducing
  Cassandra or JanusGraph.
- **Scoring:** use the supplied `SCORING_ONTOLOGY.md` semantics: Challenge Level
  **0–9 plus null**, derived in code from E/S/P/M answers. This supersedes the
  conflicting 0–4 scale in the requirements and earlier roadmap. The existing
  reviewer urgency scale (1–5) is a separate legacy measure and must not be
  translated into Challenge Level.
- **LLM access:** use open-weight models through free gateways. Reuse the
  OpenAI-compatible provider/gateway pattern in
  `C:\EverythingAI\apart-sprint-swarm\apart-sprint-swarm`, especially its
  free-coding-models (FCM) Smart Router. This project uses a small standard-library
  HTTP client rather than importing that project's Inspect-dependent stack.
  Provider keys are optional, supplied through environment variables, and never
  required for scans or reports. A successful daily scan may invoke a separately
  capped provisional scoring step; scan itself does not call models.
- **Human oversight:** machine judgments are visibly labeled and auditable; do
  not block the map on human review. Conflicts and low-confidence items enter an
  audit queue.
- **Time:** retrieval time is operational metadata only. Undated publications
  belong in an explicit `undated` bucket and never in a year or date-filter range.

## Delivered foundation (former phases 1–6)

The repository has source configuration, polite HTML/PDF collection, checkpoints
and health records, content hashes and document versions, a starter taxonomy,
sentence candidates, human review workflows, SQLite persistence, annual attention
charts, cited reports, and a Windows daily-run script. These are infrastructure,
not completion of the requested claims-versus-observations product.

## Implementation order

### Phase 7 — Dates, identity, and expected coverage

**Implementation complete for the defined date and coverage requirements.**
Publication dates retain provenance and quality; full dates embedded in URLs
are parsed, page metadata and visible text are fallbacks, PDF creation metadata
is low-quality, and unknown dates remain undated. Time filters and annual chart
buckets no longer substitute retrieval time.

Listing link text and explicit dates are now retained alongside article
metadata. A full listing date is used only when the document page supplies no
date; month/year-only text remains recorded without fabricating a day.

Listing metadata capture is complete. Anthropic alignment discovery accepts
year/slug, `index.html`, and linked `anthropic.com/research` pages. OpenAI card
discovery combines the Deployment Safety Hub with validated URLs from the
official publication sitemap, including the GPT-4 system-card PDF. The Anthropic
system-card list excludes model-card PDFs from the RSP source when their link
labels identify a Claude model, preventing cross-source misclassification.

System-card model identities are resolved from explicit titles or curated card
URL aliases; each value records whether it came from source configuration, a
card title, or a URL mapping. Unknown identities remain null. Publication date
is not substituted for model-release date. Canonical duplicates in the live
production corpus were checked and none remain.

Expected-document health checks cover count baselines for Anthropic alignment,
the Anthropic responsible-scaling policy, METR, Redwood, OpenAI Safety &
Alignment, and Redwood Research, plus exact Anthropic/OpenAI card URLs.
Following the 2026-12-25 production crawl, all eight configured sources were
healthy and every coverage baseline passed at 100%. `health` exits nonzero for
source failures or coverage below 95%.

The explorer displays explicit model-release markers only when an accepted
source statement supports the release date. Model-release dates remain separate
from publication dates; no date is inferred when the source does not state one.
Keep the expected OpenAI list synchronized as the official sitemap changes.

**Acceptance:** no publication is bucketed by retrieval time; undated items are
visible; configured coverage shortfalls are reported and fail health checks.

### Phase 8 — Taxonomy v2 and literature provenance

Taxonomy 1.2.0 has 52 versioned nodes, including the pilot topics
`swarm-misalignment`, `collusion`, `reward-hacking`, `cot-monitorability`, and
`sandbagging`, plus the remaining seed sub-areas. Preserve stable IDs,
definitions, aliases, pillar/parent, canonical sources, and what worsening or
improvement means. The supplied broad-area image is preserved in `docs/` with a
label-to-ID table in `docs/taxonomy-image-map.md`. Keep governance/bio/cyber
policy in an out-of-scope lane by default. Supplied gap-analysis references are
provisional discovery provenance, not a substitute for verifying primary
literature anchors.

Replace keyword-only tagging with passage-level multi-label classification,
including an unclassified/novel queue. Version taxonomy changes and record
merge/split mappings.

**Implementation update (2026-12-25):** taxonomy 1.2.0 adds a literature-linked
`alignment-faking` topic and targeted matching for monitoring disablement,
evaluation awareness, and evaluation-to-production gaps. All nine gap-analysis
probe phrases now match relevant taxonomy topics in regression tests. The
open-weight passage classifier, bounded queue, explicit failed-call retry,
stored novel-topic suggestions, and per-topic precision/recall evaluation
against human-labeled evidence IDs are implemented. A one-passage production
smoke test under taxonomy 1.1.0 produced two provisional labels and three novel
suggestions. After the 1.2.0 refresh, GPT-OSS classified one current passage
under `distribution-shift` and suggested three novel topics; the initial Qwen
request hit HTTP 429 and was explicitly retried through the alternate model.
Neither model output is accepted evidence or a reviewed topic tag. Broader
literature-anchor verification and the 100 human-labeled cases remain
outstanding; the latter is deferred per the user's instruction. Production
classification processes a bounded resumable queue and keeps failed calls
visible for explicit retry.

**Production refresh (2026-12-25):** the taxonomy 1.2.0 scan processed 339
records and 4,646 statement candidates with zero source failures. All eight
configured source coverage baselines pass. Machine score/classification
outputs remain distinct from human evidence acceptance.

**Acceptance:** all nine gap-analysis probe phrases match taxonomy topics in
regression tests. The human-labeled 100-passage quality evaluation remains
deferred; no accuracy claim is made from the provisional production sample.

### Phase 9 — Attributed observations and Challenge Level scoring

The first persistent scoring slice is implemented. `judge-passage` remains a
one-off; `score-evidence` requires an accepted/current statement and persists
two validated open-weight judgments, returned model identities, source locator
and hash, taxonomy/rubric versions, agreement, and audit state. The cache key
includes statement, topic, subject model, taxonomy, and rubric; a different
judge pair requires explicit `--force`, and audited observations cannot be
overwritten. Different vendors are required and their returned model families
are verified. Disagreement or judge uncertainty is retained without averaging;
machine confidence is null and uncalibrated. FCM credentials can be imported
in-memory from the user's local config, but are never stored here.

Human observation reviews now support accept, correct, and reject decisions.
Reviews are append-only; corrections derive CL from the human E/S/P/M labels,
require an exact source quote, and preserve original judge responses. Rejected
records remain in the ledger but are excluded from trend charts. A versioned
three-case golden set was created from user-labeled passages, with explicit
per-model evaluation and failure reporting.

New scan candidates are queued only above the scan-start evidence ID high-water
mark and only when a current non-rejected topic match exists. `score-pending`
processes a default maximum of ten per batch using two distinct open-weight
vendors. Candidate scores remain provisional: human observation review does
not accept the evidence statement, and the default explorer excludes unaccepted
evidence. The explicit baseline exporter can include such observations with a
provisional label. Failed model calls are recorded without partial judge pairs
and require an explicit retry. Provider request rates are capped and HTTP 429
responses honor bounded retry delays. The daily runner scores only after
successful scans and continues report/health generation when scoring fails.

Only a corrected observation on separately accepted, current evidence can be
explicitly approved as a judge calibration example. Approvals create immutable
versioned example snapshots; future prompts include at most three examples
matching the topic and stream. Each observation records its prompt and example
set versions. Corrections are not promoted automatically, and the gold set is
not automatically included. `evaluate-golden --database ...` can test the
active example set before future use.

**Live smoke test (2026-12-24, synthetic passage and temporary SQLite database):**
Groq `qwen/qwen3.8-27b` and `openai/gpt-oss-120b` both returned validated
judgments and were persisted; each derived CL 3. Their five scored dimensions
agreed 3/5 (0.6), so the parent consensus remained null and was flagged for
human audit. The generated explorer contained the source locator and both
judge records. No production database or evidence was used. With the original
800-token output cap, Qwen returned `finish_reason=length`; increasing it to
4096 produced valid JSON. In this bounded trial, NVIDIA Nemotron returned no
usable completion, OpenRouter Gemma was rate-limited (429), NVIDIA Gemma was
unavailable (404), and NVIDIA Bolt timed out. These are route/model outcomes,
not credential failures.

**Golden-set trial (2026-12-24, three user-labeled public passages; no database
writes):** Qwen completed 2/3 cases (one HTTP 429); GPT-OSS completed 1/3 (two
responses failed verbatim-quote validation after repair). Among completed
responses, E/S/P/M accuracy was 1/8 for Qwen and 1/4 for GPT-OSS; derived-CL
accuracy was 1/2 and 1/1 respectively. On the first case both judges derived
the expected CL while matching only one of four human dimensions, demonstrating
why the evaluator reports component accuracy as well as CL. This tiny,
incomplete smoke sample is not a quality ranking; expand and review the set and
retry with an alternative vendor route after rate limits permit. The three
source statements remain candidates in `data/state.db`; the golden labels did
not change production review status, and no persistent observations were added.

**Current-taxonomy production smoke test (2026-12-25):** three candidate
passages were scored with NVIDIA Nemotron and Groq-hosted Qwen (returned model
family Alibaba). All six judge calls succeeded and were vendor-identified. The
three observations were persisted provisionally, but all need audit and have
null consensus CL because the passages did not support complete, source-aligned
rubric outputs. No evidence was accepted. The daily scorer now targets the
current taxonomy so older queued work cannot starve current-version scores.

Remaining work:

1. Expand the human-labeled set across topics, streams, and evidence stages;
   review ambiguous labels and evaluate approved example-set versions with
   reliable alternate routes before treating them as quality improvements.
2. Build time-window aggregation only after the underlying observations are
   curated; keep publication attention separate from CL.

**Acceptance:** the five-topic pilot is extracted across indexed documents;
every stored score has exact source provenance, a subject model or `none`, and
auditable answers; judge agreement and golden-set quality are reported.

### Phase 10 — Directed, typed relationships

The bounded `extract-relationships` workflow selects adjacent current passages
sharing a machine-classified topic, asks an open-weight model for a typed
relationship or an explicit no-relation result, validates a verbatim source
span, and stores provider/model, direction, sign, mechanism, source/target
publication dates, and uncalibrated confidence in a separate provisional
ledger. It does not relax the reviewed relationship workflow's accepted-source
gate. Failed pairs can be explicitly retried; unsupported pairs are retained as
completed no-relation results. `relationship-candidates` exposes the queue.

The current classified production sample yielded no eligible cross-document
pairs, so no live relationship extraction result is claimed yet.

**Remaining:** broaden and curate pair selection; add reviewed fixtures for
swarm/collusion and reward/RL; do not claim these examples are supported until
their source spans are verified.

### Phase 11 — Topic explorer and map

The dependency-free HTML export separates claim/observation streams, plots dated
consensus CL points, retains source links and passage locators, and calls out
audit, contested, and undated records. It now includes a year slider, recent
topic/stream score movements, explicit release-date markers, sparse-stream gap
summaries, and a clearly labeled opt-in provisional baseline mode. Confidence is
explicitly uncalibrated and not visualized as a band. Missing evidence is never
interpolated.

**Acceptance:** `swarm-misalignment` shows both streams or a clear no-claims
state, dated points, hover summaries, model context, and working links.

### Phase 12 — Reproducible graph snapshots

`graph-snapshot create` builds a deterministic projection of SQLite-backed
topics, articles, evidence, machine scores/classifications, provisional and
reviewed relationships, and source-supported model-release lineage. It persists
queryable nodes/edges, a content hash, taxonomy version, and optional date
window. Repeated identical projections have the same content hash; SQLite
remains the system of record.

**Acceptance:** two runs produce queryable snapshots, and historical topic
neighborhoods reproduce at either run date.

### Phase 13 — Findings report and operations

`report` leads with findings, descriptive score movers, gaps, contradiction
counts, new/changed document takeaways, expected coverage, extraction/audit
quality, and source health. `baseline-report` also writes a machine-only report,
provisional-capable explorer, and graph snapshot. The Windows daily runner
processes capped, resumable classifier/scorer/relationship queues and continues
reporting/health checks after model failures. Provider calls are rate-limited;
adding a source remains configuration-led.

**Production baseline (2026-12-25):** all eight expected-document coverage
baselines passed at 100%. The committed report and explorer include three
current-taxonomy observations, all explicitly audit-required with null consensus
CL, and exclude seven observations tied to the older taxonomy from current
score coverage. The graph snapshot is persisted in SQLite; machine outputs do
not change evidence acceptance or review status.

**Acceptance:** runs with new documents cite title/link/summary; runs without
new documents say so and still report coverage and health. A partial or
unhealthy source cannot look like a successful empty scan. Human score and
classification evaluation remains a separately deferred review pass.

## Current next steps

1. Continue recording model-release dates only where primary sources state them
   explicitly; keep publication and release dates distinct.
2. Verify pilot-topic literature anchors and curate relationship fixtures.
3. The 100-passage human classification evaluation and human scoring/review
   pass remain deferred by user request; provisional vendor outputs are not
   accepted automatically.
