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

- Inputs are ordered source PDFs plus owner-asserted identifiers; duplicate handling and normalization come from the source owner before ordering; outputs are the merged PDF plus log and report entries; temp artifacts are cleaned up. Record the selection owner before execution.
- Invariants: every source contributes its full page set (D1); output is readable by the chosen readers (D2); merge order is deterministic, never directory iteration (O1); re-merging identical inputs never drifts in page count, identifier coverage, or size ratio (I1); `/ID` and dates derive from declared inputs, with a fixed `/ID` only in fixtures (I2); outlines, destinations, links, and form fields are counted before and after, and colliding field names fail or are namespaced (D3); the output declares the maximum source version with a recorded object-stream mode (D4); logs record backend, page counts, validation outcomes, and attempt number (OBS1).
- Expected witnesses (pages, bytes, identifiers, backend, attempt) are captured before merge. A page-count mismatch or missing asserted identifier returns `FAILED` (size never passes it); missing or duplicate inputs keep identity and return the owner's `FAILED` or `SKIPPED + reason`. Size is a heuristic paired with content witnesses.
- A proven heuristic defect is fixed at its validation or config owner with regression evidence and never turns the failed run into success; observed backend drift changes the selected backend before the next run. Text extraction can fail on scanned or oddly encoded pages, so it is never the only content witness.
