---
doc_type: reference
ssot_owner: docs/project/data-truth/data-truth.md
update_trigger: data-truth ownership, provenance, validation, or routing changes
---

# Data Truth

## Boundary
- This branch owns project-local data-truth routing and provenance when a project doc is the declared owner; it does not own reusable policy or values that code, config, schemas, or source assets already own.

## Purpose
- Record declared project data-truth owners and route consumers to them; non-owner copies of values, mappings, defaults, headers, thresholds, paths, or source data are prohibited.

## Current Summary
- No project-owned data-truth cluster is declared in this governance-pack repo; material observations follow `AGENTS.md` Instruction Derivation Gate and the documentation owner.

## Change Rule
- Add a branch-local owner subdoc only when a concrete data, config, default, or source-artifact truth must affect future behavior and no more specific owner holds it, recording owner and fact identifier, redacted provenance, verification status, validation expectation, and supersession trigger; unverified assertions stay labeled. Records added only to satisfy a checker, and fixed truth-kind taxonomies, are prohibited.

## Verification
- `data-truth_index.md` routes this branch; README Checks owns the project-doc and router commands.
