# Evidence, Citation, and Data Policy

## Evidence streams

- **Frontier-lab claim:** a statement, result, evaluation summary, or policy commitment published by a developer or frontier lab. This label records who made the statement; it does not certify the statement.
- **Independent observation:** a measurement, evaluation, replication, or critique published by an independent research organization. Independence does not make a result ground truth; methods, scope, and limitations still matter.

Do not label either stream simply as "truth" or "actual." Reports must retain the stream label and link to the original source.

## Document metadata

Record the publisher, source, document type, canonical URL, publication date and its source/quality, listing-page link text/date, last-updated date, retrieval date, and model/system version when the source provides them. Use an exact listing date only as a fallback when the document has no date; retain month/year-only listing date text without fabricating a day. Unknown values stay null; do not substitute retrieval time or infer model versions or dates from surrounding context. Keep hashes of observed document contents to distinguish new, changed, and unchanged versions without retaining the full body.

For system cards, resolve a model identity only from an explicit card title or a curated URL alias, and retain that resolution provenance. A card's publication date is not a model-release date; leave release dates unassigned unless the source states them explicitly.

Expected-document manifests record the source index, scope, and either exact URLs or an explicitly count-based baseline. The health command reports found versus expected records and exits nonzero for unhealthy sources or coverage below the configured threshold; count-based baselines detect volume shortfalls but cannot identify which URLs are missing.

Current document types include research blog posts, research reports, model/system cards, policies, and other source documents. Add a new type only when a source requires it and document its meaning.

## Topic and evidence review

Automated keyword matches are candidates only. A reviewer may accept or reject a candidate, add a missed topic, or reclassify a candidate. Accepted entries require a concise summary and a short excerpt or source passage that supports the classification. Preserve the article URL and reviewer identity/date alongside the decision.

Review summaries describe what the source says; they must not turn a source's assertion into an independently established fact. A co-occurring phrase, keyword count, or article frequency is not a causal relationship or a severity score.

Sentence-level evidence candidates use deterministic rules to suggest one of four labels: publisher claim, observed measurement, external critique, or policy commitment. Candidate labels are not conclusions. Preserve exact source text and offsets, retain PDF page locators, and require a human decision before reporting a statement as an accepted finding. Reviewer-provided method, result, and limitation fields remain attributable to that review. The labeled evaluation set is a small regression check, not evidence that the extractor generalizes to all sources.

Relationships connect two accepted, current evidence statements and retain a source span, explanation, reviewer decision, and optional confidence. Record direction explicitly in interpretation; do not infer causal relationships from co-occurrence or treat a reviewed causal link as proof of causation. Model releases and lineage links also require accepted, current evidence. A link should remain a candidate until reviewed, and reports omit accepted links when their cited evidence comes from an outdated document version.

Publication counts, reviewer-assessed urgency, and source-stated Challenge Level are separate measures. The supplied `cl_v1` ontology uses **0–9 plus null** and derives scores deterministically from evidence stage (E), severity (S), prevalence (P), and mitigation (M); null means not addressed, while 0 means ruled out by strong testing. It records what a source says, not ground truth. The existing 1–5 urgency rubric remains a separate, time-bounded reviewer judgment and is not mapped to CL. Neither is derived from article counts. Human and LLM assessments are attributed separately; persisted machine scores retain the source quote, judge answers and model identities, rubric version, prompt version, calibration-example-set version, and null confidence. Calls use selected passages rather than stored document bodies. A scan may enqueue newly created candidates but does not call models; the Windows daily runner invokes a capped scoring batch only after a successful scan. Report generation never calls a model. Progress remains a separately cited state; never infer resolution or deterioration from publication-volume changes.

The optional `judge-passage` command sends only the user's selected passage and its topic/source metadata to the configured gateway. The direct `score-evidence` workflow requires an accepted, current statement; the capped `score-pending` workflow may score a new current candidate provisionally. Both require two recognized open-weight model families from different vendors and store both judge answers and returned model identifiers. A provisional observation does not accept its underlying evidence statement and is excluded from the explorer until evidence is separately accepted. Observation review can audit a provisional score without changing that evidence decision. Disagreement, judge uncertainty, or metadata mismatch requires audit; no majority or average is inferred, and a disputed parent observation has no consensus score. Machine confidence remains null until calibrated. Source locator, content hash, stream, taxonomy version, scoring rubric, prompt, and example-set versions remain attached to the observation. Before using a remote gateway, review its data retention and privacy terms. Gateway rate limits or errors must be visible; do not replace a failed response with a guessed score or persist a partial two-judge result.

Human observation reviews are append-only and record the reviewer, rationale, and before/after state. A correction must provide E/S/P/M labels, a direction, a mitigation basis, and a verbatim source quote; its Challenge Level is derived from those labels. The original judge answers remain unchanged. Rejected observations stay visible in the ledger but are excluded from the explorer's trend chart. A corrected observation becomes a future calibration example only after an explicit reviewer approval, and only if its evidence statement is separately accepted and current. Approval creates a new immutable example-set version; future prompts use at most three examples matching the topic and stream. Corrections and golden-set labels are never promoted automatically.

`data/golden-set.json` contains short, source-linked passages with human-provided E/S/P/M labels. The set is a small regression sample, not a calibrated quality estimate. `evaluate-golden` is explicit: it sends each passage, optionally the active reviewer-approved examples from SQLite, and topic/source metadata to the selected gateways; it never sends expected labels or writes scoring rows. Report prompt/example versions and per-model completion failures as well as accuracy; do not treat results from a tiny or incomplete set as a general model ranking.

The local HTML explorer is a visualization of persisted observations, not a new evidence source. It separates frontier claims from independent observations, keeps undated items out of the date axis while displaying them explicitly, and shows audit attention separately. Only current observations whose source hash matches the current article version and whose evidence statement is accepted are exported.

## Collection and retention

- Fetch public pages only; do not bypass authentication, access controls, or paywalls.
- Respect each source's robots policy and terms. The crawler uses a one-request-per-second per-host delay and bounded retries only for transient network failures, HTTP 429 responses, and server errors. A failed source scan is recorded and does not advance that source's checkpoint.
- Keep extracted HTML/PDF text transient for matching. Persist bibliographic metadata, content hashes, version observations, short excerpts, and reviewer-authored analytical summaries; do not store or republish full article bodies by default.
- Generated reports cite indexed article titles and links rather than reproducing publisher-written metadata descriptions; quoted evidence appears only as short reviewed excerpts.
- Preserve PDF page numbers in excerpts so reviewers can locate the source passage. Follow redirects only to configured hosts and check each destination's robots policy. Enforce bounded response sizes of 5 MB for HTML and 50 MB for PDFs, including PDFs served at URLs without a `.pdf` suffix.
- Annual topic plots include every taxonomy node and split frontier-lab claims from independent observations. They measure publication attention, not challenge size. Topic network maps distinguish dashed same-publication co-mentions from accepted, source-linked relationships; only the latter are reviewed edges, and neither implies causation without an explicit reviewed causal relationship.
- Store source checkpoints only after a complete source scan. Treat missing documents as removed only when the configured index is declared complete and neither the link nor page cap was reached; do not infer removal from a partial index.
- Generated databases and reports are local outputs and must remain out of source control unless deliberately reviewed for publication.
- Follow the publisher's terms and applicable copyright rules. Use links and brief, necessary excerpts rather than reproducing source material. This policy is operational guidance, not legal advice.

## Taxonomy provenance

The versioned taxonomy begins with the user-provided broad-area map and cites a small set of primary research and governance references in `data/references.json`. It is a working classification, not an exhaustive or universally accepted ontology. Taxonomy edits should update the version, rationale, and relevant references.
