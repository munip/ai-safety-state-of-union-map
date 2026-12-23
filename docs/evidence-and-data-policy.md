# Evidence, Citation, and Data Policy

## Evidence streams

- **Frontier-lab claim:** a statement, result, evaluation summary, or policy commitment published by a developer or frontier lab. This label records who made the statement; it does not certify the statement.
- **Independent observation:** a measurement, evaluation, replication, or critique published by an independent research organization. Independence does not make a result ground truth; methods, scope, and limitations still matter.

Do not label either stream simply as "truth" or "actual." Reports must retain the stream label and link to the original source.

## Document metadata

Record the publisher, source, document type, canonical URL, publication date, last-updated date, retrieval date, and model/system version when the source explicitly provides them. Unknown values stay null; do not infer model versions or dates from surrounding context. Keep hashes of observed document contents to distinguish new, changed, and unchanged versions without retaining the full body.

Current document types include research blog posts, research reports, model/system cards, policies, and other source documents. Add a new type only when a source requires it and document its meaning.

## Topic and evidence review

Automated keyword matches are candidates only. A reviewer may accept or reject a candidate, add a missed topic, or reclassify a candidate. Accepted entries require a concise summary and a short excerpt or source passage that supports the classification. Preserve the article URL and reviewer identity/date alongside the decision.

Review summaries describe what the source says; they must not turn a source's assertion into an independently established fact. A co-occurring phrase, keyword count, or article frequency is not a causal relationship or a severity score.

Sentence-level evidence candidates use deterministic rules to suggest one of four labels: publisher claim, observed measurement, external critique, or policy commitment. Candidate labels are not conclusions. Preserve exact source text and offsets, retain PDF page locators, and require a human decision before reporting a statement as an accepted finding. Reviewer-provided method, result, and limitation fields remain attributable to that review. The labeled evaluation set is a small regression check, not evidence that the extractor generalizes to all sources.

Relationships connect two accepted, current evidence statements and retain a source span, explanation, reviewer decision, and optional confidence. Record direction explicitly in interpretation; do not infer causal relationships from co-occurrence or treat a reviewed causal link as proof of causation. Model releases and lineage links also require accepted, current evidence. A link should remain a candidate until reviewed, and reports omit accepted links when their cited evidence comes from an outdated document version.

Publication counts and reviewer-assessed urgency are separate measures. The report's urgency rubric is explicit and ordinal: **1 Monitor** (no near-term mitigation change indicated), **2 Low** (targeted monitoring or investigation), **3 Moderate** (documented mitigation work during the period), **4 High** (prioritized mitigation, testing, or oversight), and **5 Critical** (immediate mitigation or governance action recommended by the reviewer). The score is a time-bounded expert judgment, not a calibrated probability or severity derived from article counts. Every entry requires rationale, uncertainty, assessor confidence, a taxonomy version, an assessment period, and links to accepted/current evidence. Human and LLM judge assessments are attributed and retained separately; LLM provider/model identity is recorded, and no provider is called automatically. Progress is an independent, cited state: emerging, active, mitigation underway, partially resolved, resolved, or unassessed. Never infer resolution or deterioration from publication-volume changes. Replacing an assessment preserves the superseded record.

## Collection and retention

- Fetch public pages only; do not bypass authentication, access controls, or paywalls.
- Respect each source's robots policy and terms. The crawler uses a one-request-per-second per-host delay and bounded retries only for transient network failures, HTTP 429 responses, and server errors. A failed source scan is recorded and does not advance that source's checkpoint.
- Keep extracted HTML/PDF text transient for matching. Persist bibliographic metadata, content hashes, version observations, short excerpts, and reviewer-authored analytical summaries; do not store or republish full article bodies by default.
- Generated reports cite indexed article titles and links rather than reproducing publisher-written metadata descriptions; quoted evidence appears only as short reviewed excerpts.
- Preserve PDF page numbers in excerpts so reviewers can locate the source passage. Follow redirects only to configured hosts and check each destination's robots policy. Enforce bounded response sizes for HTML and PDF documents, including PDFs served at URLs without a `.pdf` suffix.
- Annual topic plots include every taxonomy node and split frontier-lab claims from independent observations. They measure publication attention, not challenge size. Topic network maps distinguish dashed same-publication co-mentions from accepted, source-linked relationships; only the latter are reviewed edges, and neither implies causation without an explicit reviewed causal relationship.
- Store source checkpoints only after a complete source scan. Treat missing documents as removed only when the configured index is declared complete and neither the link nor page cap was reached; do not infer removal from a partial index.
- Generated databases and reports are local outputs and must remain out of source control unless deliberately reviewed for publication.
- Follow the publisher's terms and applicable copyright rules. Use links and brief, necessary excerpts rather than reproducing source material. This policy is operational guidance, not legal advice.

## Taxonomy provenance

The versioned taxonomy begins with the user-provided broad-area map and cites a small set of primary research and governance references in `data/references.json`. It is a working classification, not an exhaustive or universally accepted ontology. Taxonomy edits should update the version, rationale, and relevant references.
