---
doc_type: policy
ssot_owner: docs/agents/governance/evidence/evidence.md
update_trigger: truth layers, witnesses, verification floors, testing minimums, release evidence, performance, or scaffold fields change
---

# Evidence

Jurisdiction: truth layers, witnesses, authority-application evidence, verification and testing floors, performance, release evidence, and the change-contract and changelog scaffolds.

## Truth layers and witnesses

- Runtime truth (R) is what happens, semantic truth (S) what must happen, recorded truth (D) what artifacts claim; first principles define S, SSOT governs authority in D, and instrumentation binds R to S and D. SSOT guarantees one authority wins, not correctness.
- Every invariant a change affects or relies on (data, ordering, atomicity, idempotency, lifecycle, observability) MUST declare what is measured, where it is recorded, and pass criteria, checked by tool or explicit manual step; an invariant without a recorded witness fails.

## Authority-application witness

Authority inputs are binding minimum constraints; changing future behavior requires an owner update. Every non-trivial plan, implementation, review, or final decision MUST record:

| Field | Content |
|---|---|
| `authority_inputs` | Owners and obligations consulted, by path. |
| `applied_obligations` | Which obligations bound this decision. |
| `decision_basis` | The rule that decided the outcome. |
| `evidence` | Measured witness or command output proving application. |

Each decision-critical move MUST be classified as `authority_required`, `authority_preserving`, `owner_update_required`, `authority_conflict`, or `unsupported`; missing inputs, `unsupported`, `authority_conflict`, or unresolved `owner_update_required` return `hold`. Acknowledgment is never a witness.

Non-trivial plans, reviews, implementation records, prompt scaffolds, and reports MUST use task-derived scannable structure that makes inputs, owners, decisions, evidence, risks, status, and gaps visually detectable; undifferentiated prose for them is prohibited, while tiny conversational replies with none of those in scope stay prose.

## Verification floors and testing

- `README.md` Checks is the single command SSOT: a repeatable command MUST be added there before it runs, else deterministic manual steps are recorded; inventing commands is prohibited.
- Required floors: docs-only, doc checks or a deterministic manual check; behavior-neutral code, baseline checks plus one smoke test; behavior change, baseline checks, targeted tests, and one failure-path check.
- I/O changes MUST include a happy path on a copied representative real input (a real-file replay), one I/O failure path (missing file, header or sheet, permission denied), confirmation through the existing log and report locations that stages, outcomes, and cleanup are recorded and no owned external process remains, and timing with its storage location when performance is an acceptance criterion; when real input is infeasible, the reason, a deterministic surrogate, and the failure-path witness MUST be recorded. Mutating source files or inventing new log locations is prohibited; fixture paths are recorded and outputs cleaned up.
- Disconfirming tests MUST include one property or randomized case where feasible.
- Fixtures MUST be deterministic and sanitized of secrets, PII, and licensed data; production-derived fixtures MUST be labeled masked, never synthetic, with recorded origin. Golden comparison MUST normalize only generator nondeterminism and compare the full remaining payload; regenerating a golden in the change that broke it without recorded intent is prohibited.
- A bugfix requires a stored regression fixture; a new feature requires a representative fixture where feasible, else a recorded reason. Existing coverage thresholds MUST hold on the changed lines; lowering them is prohibited, and without thresholds the fixture rules are the coverage floor.
- Bugfix, performance, and behavior work MUST end with one guard run of the full or declared smoke suite, recording command and result; a missing guard run leaves the change unverified. The smoke suite MUST run the shipped public entry point exactly as a user does, in one non-interactive call, and MUST NOT own logic, paths, or expected values.
- Durable bug truth MUST go to the highest owning project doc; executable evidence stays in tests and fixtures.

```yaml
baseline:
  interface: the repeatable commands in the repository README Checks section
  pattern: copied real input happy path, one failure path, one guard run, deterministic seeded fixtures, runner version pinned in the lockfile
  reason: "one runner behind README Checks keeps every witness reproducible; it avoids ad hoc scripts and invented commands"
  exception: none
```

## Rewrite risk and performance

- A large rewrite discards proven invariants and is prohibited unless it has enumerated preserved invariants, old-versus-new comparison on frozen fixtures, staged rollout, and rollback.
- Performance work MUST record workload bounds, the bottleneck hypothesis (CPU, I/O, round-trips), cache, batch, or queue strategy with invalidation, memory and concurrency limits, ordering, cancellation, and cleanup; measure the complete operation against the near-instant target with output-equivalence and failure-path witnesses, and report uninstrumented work as unverified. Structural checks MUST NOT be claimed as performance proof.
- Hotspots (manifest profile `perf_hotspots`) MUST be measured and located first, then recorded with the hotspot, size model, minimal levers, timing, a correctness witness on frozen fixtures, and a guard check.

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

- Release evidence MUST name each owning jurisdiction and witness, and rollback MUST be exercised once against the release artifact, verifying no inconsistent data state; an asserted-only path is unverified.
- After non-trivial work promotes durable facts, closure MUST be recorded in the project changelog owner (`SSOT-DEC-004`) with this field order:

```
- Change ID/date/status:
- Closure statement:
- Owner promotion references for durable facts or `N/A + reason`:
- Changed surfaces grouped by owner:
- Verification command/manual witness and result:
- Residual risks/follow-up:
- Commit/PR reference or `N/A + reason`:
```
