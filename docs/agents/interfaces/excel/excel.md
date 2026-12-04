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

- Direct OOXML part authoring or surgical mutation (ZIP and XML tools) is the first candidate and is selected whenever the operation is expressible through validated parts, preserving data, formulas, calculated values (or deferred `fullCalcOnLoad`), formatting, macros, relationships, external links, metadata, and conformance class. General workbook-model libraries are prohibited as backends, and speed, convenience, or API familiarity never changes the selection.
- Updates preserve unowned parts byte-for-byte or record an equivalence witness; derived parts (`xl/calcChain.xml`, shared-string `count` and `uniqueCount`) are recomputed or dropped with their Override and relationship. Evidence: side-effect-free validation before write, promotion under the filesystem two-phase commit, changed-part identities and package completeness, preservation witnesses, and explicit unsupported outcomes.
- COM is selected only when authoritative discovery proves a native-capability gap (engine, UI, refresh, rendering, calculation, or macro behavior unavailable through the package) and the COM lifecycle is satisfied; when neither path satisfies the contract, return an explicit unsupported outcome.
- The selection record lists required operations and preservation criteria, the decision with witnesses, any COM gap, supported platforms and versions, capabilities verified from current sources, workload bounds and measured timing, safety and failure-path witnesses, and the selected owner entry with superseded selections removed. Multi-backend pipelines declare stage contracts and plain-data boundaries.
- Performance evidence records bounds source, row and column counts, round trips, and full-operation timing; COM carries bulk-call evidence instead of per-cell automation.

## Data rules and witnesses

- Zeros are data; row-drop heuristics never treat formulas or zeros as empty. Table boundaries resolve from the declared input, schema, header, or config owner; fixed ranges need that owner's contract and a representative-data witness.
- Witnesses: row counts and key sets (preservation), ordered identities (ordering), validation and promotion events (atomicity), output and outcome parity (idempotency), owned PID, workbook, and cleanup records (COM), and bounds, keys, and invalidation (range and cache). Failure paths record a locked-output commit failure with the original preserved, and COM quit failure with the PID cleanup witness.

## COM lifecycle

- Applies once COM is selected (`Excel.Application`, `win32com`, `xlwings`, `Dispatch`, `DispatchEx`, `CreateObject`, `GetObject`, `GetActiveObject`). The default is a new workflow-owned instance through `DispatchEx`; attaching to a user instance requires declared attach behavior. A separate instance is an ownership boundary, not isolation (profile, add-ins, clipboard, locks, and dialogs are shared). COM is never selected for unattended or service-hosted execution.
- Stages: initialize COM for the thread; create or attach and record ownership; capture the owned PID before opening workbooks; record and open only declared workbooks with `Visible=False` and `DisplayAlerts=False`; process; save or close owned workbooks; release child references before the application; restore changed settings in `finally`; quit gracefully; verify PID exit; after verified quit failure terminate only the containment object holding the validated PID within a bounded timeout; uninitialize on the same thread on every path; log each stage.
- Witnesses: `instance_ownership`, `workbooks_owned`, `workbooks_closed`, `settings_restored`, `com_refs_released`, `quit_called`. Cleanup failure is `FAILED_CLEANUP`, never success.
- Prohibited: leaving owned `Excel.exe` running, `GetObject` as the default when cleanup authority is needed, closing workbooks in an attached instance without proven ownership, swallowed COM errors, success after failed cleanup, unpaired initialization, unbounded waits, and prompts that hang instead of terminalizing.

## Scaffold

```
- workbooks, sheets, headers; outputs; backend decision record; derived-part disposition and recalculation:
- preservation witness; open method, PID tracking, quit + verify, bounded containment-scoped termination:
- setting toggles restored in finally; range and cache witness; acceptance: no orphan Excel.exe:
```
