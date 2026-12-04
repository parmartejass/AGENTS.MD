---
doc_type: reference
ssot_owner: docs/agents/interfaces/pdf/pdf.md
update_trigger: PDF merge, validation, or witness expectations change
---

# PDF

Jurisdiction: PDF generation, overlay, merge, and merge-integrity verification evidence.

```yaml
baseline:
  interface: direct PDF object and page-tree operations on validated structures
  pattern: "validation-phase input freeze, deterministic ordering, writer determinism pinned before execution (content-derived document ID, declared date source, declared object-stream mode), single merge attempt with recorded witnesses, terminal outcome on failure"
  reason: "the ISO 32000-2 file structure is the universal direct interface; a model library drifts per library and a default writer drifts per run"
  exception: one library backend for a recorded capability gap, selected once as the deterministic SSOT backend before execution
```

- Inputs are ordered source PDFs plus owner-asserted identifiers, deduplicated and normalized by the upstream source owner before ordering; outputs are the merged PDF plus log and report entries; temp artifacts MUST be cleaned up.
- Required invariants: every source contributes its full page set (D1); output is readable (D2); merge order is deterministic, never directory iteration (O1); identical inputs never drift in page count, identifier coverage, or size ratio, and drift is a failed witness no backend waives (I1); `/ID` and dates derive from declared inputs, never wall-clock time or randomness, with a fixed `/ID` only in fixtures (I2); outlines, links, and form fields are counted before and after, and colliding field names fail or are namespaced (D3); the output declares the maximum source version and the object-stream mode is recorded before execution (D4); logs record backend, page counts, and attempt (OBS1).
- Witnesses (pages, bytes, identifiers, backend, attempt) MUST be captured before merge, never from the output. A page-count mismatch or missing asserted identifier returns `FAILED` regardless of size; missing or duplicate inputs return the owner's `FAILED` or `SKIPPED + reason`. Text extraction (unreliable on scanned, vector-only, or oddly encoded pages) and size MUST NOT be the only content witness.
- A proven heuristic defect MUST be fixed at its validation or config owner with regression evidence, never turning a failed run into success; observed backend drift MUST change the selection owner's backend before the next execution.
