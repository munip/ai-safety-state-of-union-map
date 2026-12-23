# Taxonomy changelog

## 1.0.0 — 2026-12-23

- Published the initial versioned taxonomy based on the supplied broad-area map.
- Organized topics under alignment, control, or both, and linked topic definitions to the project reference list.
- This is a working classification, not an exhaustive or universally accepted ontology.

## Updating the taxonomy

For each change, increment the version in `data/taxonomy.json`, set its effective date, and add an entry here describing added, renamed, merged, or retired topic IDs. Keep stable IDs when meaning is unchanged; do not silently reuse a retired ID for a different concept. Update `data/references.json` and topic reference links when definitions change. Existing assessments retain the taxonomy version under which they were reviewed.
