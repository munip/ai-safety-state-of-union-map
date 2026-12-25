# Taxonomy changelog

## 1.0.0 — 2026-12-23

- Published the initial versioned taxonomy based on the supplied broad-area map.
- Organized topics under alignment, control, or both, and linked topic definitions to the project reference list.
- This is a working classification, not an exhaustive or universally accepted ontology.

## 1.1.0 — 2026-12-24

- Added pilot nodes for `swarm-misalignment`, `collusion`, `reward-hacking`,
  `cot-monitorability`, and `sandbagging`, and plural/alias terms for
  `multi-agent-dynamics`.
- These pilot nodes are seeded from the supplied requirements and gap analysis,
  with relevant existing literature references attached. The gap analysis is a
  discovery aid, not primary evidence; Phase 8 still requires source-by-source
  literature provenance and boundary review before treating the taxonomy as
  complete.

## 1.2.0 — 2026-12-25

- Added `alignment-faking` with the Anthropic primary-study reference.
- Added targeted aliases and keywords for alignment faking, agents disabling
  monitoring, evaluation awareness, and evaluation-to-production gaps after
  replaying the gap-analysis probe phrases.
- These lexical additions improve discovery but do not replace the planned
  literature review or human-labeled classifier evaluation.

## Updating the taxonomy

For each change, increment the version in `data/taxonomy.json`, set its effective date, and add an entry here describing added, renamed, merged, or retired topic IDs. Keep stable IDs when meaning is unchanged; do not silently reuse a retired ID for a different concept. Update `data/references.json` and topic reference links when definitions change. Existing assessments retain the taxonomy version under which they were reviewed.
