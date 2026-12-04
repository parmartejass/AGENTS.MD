---
doc_type: policy
ssot_owner: docs/agents/governance/evidence/evidence.md
update_trigger: truth layers, witnesses, verification floors, testing minimums, release evidence, performance, or scaffold fields change
---

# Evidence

Jurisdiction: truth layers, witnesses, authority-application evidence, verification and testing floors, performance, release evidence, and the change-contract and changelog scaffolds.

## Truth layers and witnesses

- Runtime truth (R) is what happens, semantic truth (S) what must happen, recorded truth (D) what artifacts claim; first principles define S, SSOT governs authority in D, and instrumentation binds R to S and D. SSOT guarantees one authority wins, not correctness.
- Every invariant a change affects or relies on (data, ordering, atomicity, idempotency, lifecycle, observability) declares what is measured, where it is recorded, and pass criteria, checked by tool or explicit manual step; an invariant without a recorded witness is invalid.

## Authority-application witness

Authority inputs are binding minimum constraints; changing future behavior needs an owner update. Every non-trivial plan, implementation, review, or final decision records:

| Field | Content |
|---|---|
| `authority_inputs` | Owners and obligations consulted, by path. |
| `applied_obligations` | Which obligations bound this decision. |
| `decision_basis` | The rule that decided the outcome. |
| `evidence` | Measured witness or command output proving application. |

Classify each decision-critical move as `authority_required`, `authority_preserving`, `owner_update_required`, `authority_conflict`, or `unsupported`; missing inputs, `unsupported`, `authority_conflict`, or unresolved `owner_update_required` return `hold`. Acknowledgment is never a witness.

## Verification floors and testing

- `README.md` Checks is the single command SSOT; add a repeatable command there before running it, else record deterministic manual steps; inventing commands is prohibited.
- Floors: docs-only, doc checks or a deterministic manual check; behavior-neutral code, baseline checks plus one smoke test; behavior change, baseline checks, targeted tests, and one failure-path check.
- I/O changes: a happy path on a copied representative real input, one I/O failure path (missing file, header or sheet, permission denied), confirmation that logs and reports record stages, outcomes, and cleanup, and timing when performance is an acceptance criterion; when real input is infeasible, record why and use a deterministic surrogate. Source files are never mutated.
- Fixtures are deterministic and sanitized of secrets, PII, and licensed data; goldens normalize only generator nondeterminism, and regenerating one in the breaking change needs recorded intent. A bugfix stores a regression fixture; coverage thresholds are never lowered.
- Bugfix, performance, and behavior work ends with one recorded guard run of the full or declared smoke suite through the shipped public entry point. Durable bug truth goes to the highest owning project doc; executable evidence stays in tests and fixtures.

```yaml
baseline:
  interface: the repeatable commands in the repository README Checks section
  pattern: copied real input happy path, one failure path, one guard run, deterministic seeded fixtures, runner version pinned in the lockfile
  reason: "one runner behind README Checks keeps every witness reproducible; it avoids ad hoc scripts and invented commands"
  exception: none
```

## Rewrite risk and performance

- A large rewrite needs enumerated preserved invariants, old-versus-new comparison on frozen fixtures, and staged rollout and rollback.
- Record workload bounds, the bottleneck hypothesis (CPU, I/O, round-trips), cache, batch, or queue strategy with invalidation, memory and concurrency limits, ordering, cancellation, and cleanup; measure the complete operation against the near-instant target with output-equivalence and failure-path witnesses, and report uninstrumented work as unverified. Structural checks never prove performance.
- Hotspots (manifest profile `perf_hotspots`): measure and locate first, then record the hotspot, size model, minimal levers, timing, a correctness witness on frozen fixtures, and a guard check.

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

- Release evidence names each owning jurisdiction and witness; exercise rollback once against the release artifact, verifying consistent data; an asserted-only path is unverified.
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
