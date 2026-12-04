---
doc_type: playbook
ssot_owner: docs/agents/playbooks/run-outcomes/run-outcomes.md
update_trigger: outcome vocabulary, work reconciliation, user-facing summary content, or log schema fields change
---

# Run Outcomes

Jurisdiction: the outcome vocabulary, work reconciliation, user-facing summary content, and the log schema for every run.

```yaml
baseline:
  interface: run, phase, and item event records emitted through the standard logging facility
  pattern: "low-cardinality event name plus fields; per-item terminal outcome; run summary with reconciled work counts; user-facing summary from the same vocabulary"
  reason: one outcome vocabulary for logs, reports, and UI; a second vocabulary drifts from the recorded run
  exception: none
```

## Outcomes and reconciliation

- Every item reaches exactly one terminal outcome, `EXECUTED`, `SKIPPED`, or `FAILED`, with a reason and identifier, recorded once; silent skips are prohibited. Run results are `SUCCESS`, `PARTIAL_SUCCESS`, `FAILURE`, `CANCELLED`, or `TIMEOUT`; cancellation and a declared deadline are never `FAILURE`. Reason codes belong to the application's declared runtime enum owner.
- Runs reconcile `planned`, `eligible`, `executed`, `skipped`, and `failed`, asserted in code at `run_end`; a mismatch is a recorded `FAILURE`. An unknowable item universe returns `FAILED_VALIDATION` (`UNKNOWN_ITEM_UNIVERSE`) unless the contract declares the uncertainty.
- Zero eligible work returns `SKIPPED + reason` or `FAILED` unless a valid no-op is declared and visible (`SKIPPED + VALID_NOOP`); all-zero work is never `SUCCESS`. Best-effort loops record per-item outcomes and surface partial failure at run level, with artifacts and paths per item.

## User-facing summary

Show input and scope confirmation, progress or phase for long work, the terminal outcome, output paths, skip or failure reasons, the required user action, and the run, report, or log pointer. Keep it concise, without stack traces, raw payloads, or per-item floods; state a degraded log or report sink separately from the workflow outcome.

## Log schema

Required whenever logs are emitted; `run_end` is emitted from `finally`.

```
run_start | run_end: ts (ISO 8601 UTC with offset), event, run_id, app, version, mode, inputs, outputs,
  result (SUCCESS | PARTIAL_SUCCESS | FAILURE | CANCELLED | TIMEOUT),
  summary {by_outcome, failed_by_phase {validation, commit, cleanup}, work_counts {planned, eligible, executed, skipped, failed}},
  timings_ms (monotonic), errors [{type, message, where, fatal}],
  resources {pids_before/after, handles_closed, quit_called, pid_forced_termination_used}  # when the lifecycle owner selects it, with a cleanup witness
phase_transition: ts, event, run_id, phase, phase_seq, notes
row_event | file_event (once per item at terminal state): ts, event, run_id, phase, item_id, outcome,
  final_phase (VALIDATED | COMMITTED | FAILED_VALIDATION | FAILED_COMMIT | FAILED_CLEANUP),
  reason_code, reason_detail, evidence, write_effects, duration_ms
```

- Knowable-universe identity: `planned == executed + skipped + failed`.
- A new reason code records its runtime enum owner and contract, existing or proposed identifier and meaning, extension entrypoint and authorization, affected emitters and consumers, and a validation witness; this scaffold never creates an enum owner. Example codes (non-normative): `MISSING_REQUIRED_HEADER`, `MISSING_INPUT_FILE`, `DUPLICATE_KEY_IN_INPUT`, `COM_WRITE_FAILED`, `SAVE_FAILED`, `PID_VALIDATION_FAILED`, `UNKNOWN_ITEM_UNIVERSE`, `VALID_NOOP`.
- Witnesses: per-item outcome records, the visible terminal summary, and the reconciled run summary.
