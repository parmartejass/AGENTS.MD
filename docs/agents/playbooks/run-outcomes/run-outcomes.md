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

- Each item MUST reach exactly one terminal outcome (`EXECUTED`, `SKIPPED`, `FAILED`) with reason and identifier; silent skips are prohibited. Run results are the log-schema `result` values, user cancellation and an expired declared deadline being `CANCELLED` and `TIMEOUT`, never `FAILURE`; reason codes belong to the application's enum owner, and no scaffold here creates one.
- Runs MUST reconcile `planned`, `eligible`, `executed`, `skipped`, and `failed` at `run_end`, asserting the identity in code, a mismatch being a recorded `FAILURE`; an unknowable item universe MUST fail validation (`UNKNOWN_ITEM_UNIVERSE`) unless the workflow contract declares the uncertainty. Zero eligible work MUST be `SKIPPED + reason` (`SKIPPED + VALID_NOOP` when declared) or `FAILED`, never `SUCCESS`; best-effort loops MUST surface partial failure at run level.

## User-facing summary

User feedback MUST stay concise and actionable, showing scope, progress for long work, the terminal outcome, output or artifact paths, skip or failure reasons, required user action, and the run, report, or log pointer, without stack traces, raw payloads, or per-item floods (deep diagnostics stay in structured logs). A degraded or unavailable log or report sink MUST be stated, keeping the workflow outcome separate.

## Log schema

Required whenever logs are emitted; `run_end` MUST be emitted from `finally` so an unhandled exception still records the result.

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
- A new reason code MUST record its enum owner, meaning, affected emitters and consumers, and a validation witness (examples: `MISSING_REQUIRED_HEADER`, `SAVE_FAILED`).
- Required witnesses: per-item outcome records, the visible terminal summary, and the reconciled run summary.
