# AI Safety State-of-the-Union Map

An evidence-first project for tracking how frontier AI labs describe safety work and how independent evaluators report safety-relevant observations. The long-term goal is to map topics, relationships, and changes over time without treating a publisher's claims as ground truth.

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

By default, the database is `data/state.db` and the report is `reports/latest.md`. Both are local/generated and ignored by Git. Options:

```powershell
ai-safety-map scan --database data/state.db --sources data/sources.json --taxonomy data/taxonomy.json
ai-safety-map report --database data/state.db --output reports/latest.md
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

## Project plan

See [ROADMAP.md](ROADMAP.md) for the staged research, data, visualization, and automation plan, including source coverage and safeguards against false precision.

## Data and interpretation

The SQLite database stores source metadata, article records and versions, topic-match candidates, sentence-level evidence candidates, review decisions, and per-source scan checkpoints. Article records include publisher, document type, canonical URL, publication/update/retrieval dates, content hashes, and a model/system version when explicitly available. Evidence candidates retain exact source text, character offsets, PDF page locators, evidence stream, and taxonomy version.

The project distinguishes source type from evidence quality. Frontier-lab publications may contain claims, results, policy commitments, or descriptions of evaluations. Independent research publications may contain measurements or critiques, but are not automatically ground truth. Reports must preserve that distinction and cite the original article.

See [docs/evidence-and-data-policy.md](docs/evidence-and-data-policy.md) for collection, citation, review, and retention rules. Taxonomy references are listed in [data/references.json](data/references.json).

## Development

Run the focused test suite:

```powershell
python -m unittest discover -s tests -v
```

## Security

Never commit tokens, `.env` files, API keys, or private credentials. This MVP does not need a GitHub token or an LLM API key.
