---
doc_type: policy
ssot_owner: docs/agents/governance/evidence/evidence.md
update_trigger: truth layers, witnesses, verification floors, testing minimums, release evidence, performance, or scaffold fields change
---

# Evidence

Jurisdiction: truth layers, invariant witnesses, authority-application evidence, verification floors, testing minimums, rewrite risk, performance measurement, release and rollback evidence, and the change-contract and changelog scaffolds.

## Truth layers and witnesses

- Runtime truth (R) is what happens; semantic truth (S) is what must happen (invariants, contracts, rules); recorded truth (D) is what artifacts claim. First principles define S, SSOT governs authority in D, and instrumentation binds R to S and D. SSOT guarantees one authority wins, not correctness.
- List every invariant a change affects or relies on (data, ordering, atomicity, idempotency, lifecycle, observability). Each declares what is measured, where it is recorded, and pass criteria, verifiable by tool or explicit manual check; an invariant without a recorded witness is invalid.

## Authority-application witness

Authority inputs are binding minimum constraints; a stronger design is allowed only when authority-preserving, and changing future behavior needs an owner update. Every non-trivial plan, implementation, review, remediation, or final decision records:

| Field | Content |
|---|---|
| `authority_inputs` | Owners and obligations consulted, by path. |
| `applied_obligations` | Which obligations bound this decision. |
| `decision_basis` | The rule that decided the outcome. |
| `evidence` | Measured witness or command output proving application. |

Classify each decision-critical move as `authority_required`, `authority_preserving`, `owner_update_required`, `authority_conflict`, or `unsupported`; missing inputs, decision-critical `unsupported` or `authority_conflict`, or unresolved `owner_update_required` return `hold`. Acknowledgment ("read and followed docs") is never a witness. Non-trivial outputs use task-derived scannable structure that exposes inputs, owners, decisions, evidence, risks, status, and gaps.

## Verification floors and testing

- `README.md` Checks is the single command SSOT; add a repeatable command there before running it, otherwise record deterministic manual steps. Inventing commands is prohibited.
- Docs-only: doc checks or a deterministic manual check. Behavior-neutral code: baseline checks for the area plus one targeted smoke test. Behavior change or feature: baseline checks, targeted tests, and one failure-path check, test-first where feasible.
- I/O changes: one happy path on a copied representative real input, one I/O failure path (missing file, header or sheet, permission denied), confirmation in existing log and report locations that key stages, outcomes, and process cleanup are recorded, timing when performance is an acceptance criterion, and one real-file replay. When real input is infeasible, record why and use a deterministic surrogate plus an explicit failure-path witness. Source files are never mutated.
- Fixtures are deterministic and sanitized of secrets, PII, and licensed data; production-derived fixtures are labeled masked with their origin. Golden comparisons normalize only generator nondeterminism; regenerating a golden file in the change that broke it needs recorded intent. A bugfix stores a regression fixture; changed lines meet existing coverage thresholds, which are never lowered.
- Bugfix, performance, and behavior work ends with one recorded guard run of the full or declared smoke suite; the smoke suite runs the shipped public entry point non-interactively and owns no logic or expected values.
- Durable bug truth goes to the highest owning project doc; executable evidence stays in tests, fixtures, and output.

```yaml
baseline:
  interface: the repeatable commands in the repository README Checks section
  pattern: copied real input happy path, one failure path, one guard run, deterministic seeded fixtures, runner version pinned in the lockfile
  reason: "one runner behind README Checks keeps every witness reproducible; it avoids ad hoc scripts and invented commands"
  exception: none
```

## Rewrite risk and performance

- A large rewrite is prohibited unless pre-existing invariants are enumerated and preserved, old and new outputs compare on frozen fixtures, staged rollout and rollback exist, and performance and resource invariants are measured.
- Record workload bounds, the bottleneck hypothesis (CPU, I/O, round-trips), cache, batch, chunk, or queue strategy with invalidation, memory and concurrency limits, ordering, cancellation, and cleanup. Measure the complete operation with component timings, classify it against the near-instant target, preserve output-equivalence and failure-path witnesses, and report uninstrumented work as unverified. Structural checks never prove performance.
- Hotspot scaffold (manifest profile `perf_hotspots`): measure and locate first, then record `goal`, `preservation_constraints`, `slow_class`, `hotspot_location`, `size_model`, the minimal levers used (bulk, cache, scan, batch, concurrency), `timing_capture`, `bounds_witness`, `correctness_witness` on frozen fixtures, one `disconfirming_check`, and a `guard_check`.

## Change contract scaffold

Required for behavior changes and bugfixes; each filled field cites its owner or records scoped non-applicability.

```
- A_observed / A_expected / A_scope / A_blast_radius
- B_invariants: data, ordering, atomicity (two-phase commit), idempotency, lifecycle, observability (INV-*)
- C_witnesses: one row per invariant (ID | signal | where recorded | pass criteria)
- D_authority_impacted: config / parser / writer / lifecycle / logger / reporting (Y or N each), canonical key location, no-duplication proof
- G_rollout_owner / G_rollback_plan / G_data_safety (atomic writes, backups, temp plus rename)
```

Closure: every listed invariant has a passing witness and the applicable floor is met.

## Release and closure record

- Release evidence names each owning jurisdiction and witness. Exercise the rollback path once against the release artifact (prior commit, feature flag, or deploy revert); an asserted-only path is unverified, and behavior changes verify rollback leaves consistent data.
- After non-trivial work promotes durable facts, record closure in the project changelog owner (`SSOT-DEC-004`) with this field order:

```
- Change ID/date/status:
- Closure statement:
- Owner promotion references for durable facts or `N/A + reason`:
- Changed surfaces grouped by owner:
- Verification command/manual witness and result:
- Residual risks/follow-up:
- Commit/PR reference or `N/A + reason`:
```
