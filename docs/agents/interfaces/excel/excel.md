---
doc_type: reference
ssot_owner: docs/agents/interfaces/excel/excel.md
update_trigger: Excel backend-selection, Excel data rule, or COM lifecycle evidence changes
---

# Excel

Jurisdiction: Excel backend selection, workbook evidence, Excel data rules, and COM automation lifecycle.

```yaml
baseline:
  interface: direct OOXML package parts and relationships
  pattern: "validated package parts and relationships mutated surgically; unowned parts preserved byte-for-byte except declared derived parts, which are recomputed or dropped with their content-type Override and relationship; selection recorded before execution"
  reason: stable, engine-independent package format; no drift from Excel and no external-library dependency
  exception: COM only for native-engine capability the package does not express, after the COM lifecycle below is satisfied
```

## Backend selection

- Direct OOXML part authoring or surgical mutation (ZIP and XML tools) MUST be selected whenever the operation is expressible through validated parts, preserving data, formulas, calculated values (or deferred `fullCalcOnLoad`), formatting, macros, relationships, external links, and metadata; general workbook-model libraries are prohibited as backends, and speed or convenience MUST NOT make a candidate failing a requirement viable.
- Unowned parts MUST stay byte-for-byte or carry an equivalence witness; derived parts (`xl/calcChain.xml`, shared-string `count` and `uniqueCount`) are recomputed or dropped with their Override and relationship. Writes MUST validate side-effect-free first and promote under the filesystem two-phase commit with changed-part, completeness, and preservation witnesses and explicit unsupported outcomes for unresolved features.
- COM may be selected only when authoritative discovery proves a native-capability gap (engine, UI, refresh, rendering, calculation, or macro behavior) and the COM lifecycle is satisfied; otherwise the outcome is explicitly unsupported.
- The selection record MUST list, before the backend is accepted, required operations, preservation criteria, the decision with witnesses, any COM gap, platforms and versions, workload bounds and full-operation timing (COM uses bulk calls, not per-cell automation), and failure-path witnesses; multi-backend pipelines declare stage contracts and plain-data boundaries.

## Data rules and witnesses

- Zeros are data; row-drop heuristics MUST NOT treat formulas or zeros as empty, and performance levers MUST NOT alter required data or workbook behavior. Table boundaries MUST come from the declared input, schema, header, or config owner; fixed ranges need that owner's contract and a representative-data witness.
- Required witnesses: row counts and key sets, ordered identities, promotion events, outcome parity, owned PID and cleanup records, and cache bounds; failure paths record a locked-output commit failure with the original preserved and COM quit failure with the PID cleanup witness.

## COM lifecycle

- Applies once COM is selected (`Excel.Application`, `win32com`, `xlwings`, `Dispatch`, `DispatchEx`, `CreateObject`, `GetObject`, `GetActiveObject`). The default MUST be a new workflow-owned `DispatchEx` instance closed on workflow exit; attaching to a user instance is permitted only when the task declares attach behavior. A separate instance is an ownership boundary, not isolation (profile, add-ins, clipboard, locks, and dialogs are shared), and COM is never selected for unattended or service-hosted execution.
- Required stages: initialize COM for the thread; record ownership and the owned PID before opening workbooks; open only declared workbooks with `Visible=False` and `DisplayAlerts=False`; process; close owned workbooks; release child references before the application; restore settings in `finally`; quit and verify PID exit (after verified failure, terminate only the containment object within a bounded timeout); uninitialize on the same thread on every path.
- Required witnesses: `instance_ownership`, `workbooks_owned`, `workbooks_closed`, `settings_restored`, `com_refs_released`, `quit_called`. Cleanup failure is `FAILED_CLEANUP`, never success.
- Prohibited: leaving owned `Excel.exe` running, `GetObject` as the default, closing workbooks without proven ownership, swallowed COM errors, success after failed cleanup, unpaired initialization, and unbounded waits.

## Scaffold

```
- workbooks, sheets, headers, outputs; backend decision record; derived-part disposition; preservation witness:
- COM only: PID tracking, quit + verify, settings restored in finally; acceptance: no orphan Excel.exe:
```
