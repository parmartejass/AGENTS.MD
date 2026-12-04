---
doc_type: runbook
ssot_owner: docs/agents/governance/governance-learning/governance-learning.md
update_trigger: promotion gate, evidence output shape, or acquisition contract changes
---

# Governance Learning

Jurisdiction: session-evidenced governance-learning candidates, their promotion gate, evidence output, and bounded session-log evidence acquisition.

## Applicability

- Used only when explicitly invoked for a session-evidenced reusable governance gap. A missing observation returns `UNVERIFIED` with the missing source; missing evidence never justifies a policy.
- Candidate wording separates existing obligation, proposal, and illustration; drafts stay proposed until adopted through their owner, and priority labels carry no authority. Policy from popularity, lifecycle replacement, self-authorized edits, and raw transcripts in the repository are prohibited.
- A learning is an evidenced recurring pitfall, missing invariant, witness, or owner, or a routing or template defect with a concrete prevention point; it is governance-level when it changes reusable behavior across tasks or repositories.

## Promotion gate

Applied before de-duplication or drafting. Promotion needs a reusable gap in the constitution or lifecycle, ownership, invariants, checks, routing, scaffolds, safety, or explicit outcomes; repetition alone is insufficient, but one verified critical failure qualifies. Each candidate gets exactly one status:

| Status | Disposition |
|---|---|
| `PROMOTE_FOR_DEDUP` | Verified governance-level gap; resolve existing coverage and owner. |
| `DEFER_EVIDENCE_GAP` | Plausible, with a named missing source and next action. |
| `REJECT_TASK_LOCAL`, `REJECT_TOOL_BUDGET`, `REJECT_TEMPORARY_EXECUTION_PREFERENCE`, `REJECT_WEAK_EVIDENCE`, `REJECT_CONFLICTS_WITH_SSOT`, `REJECT_NON_GOVERNANCE` | Recorded with evidence and reason; draft delta `N/A + rejected`. |

Resolve the highest owning jurisdiction, search the bounded scope (recording terms, ordering, cost, termination, coverage), and record `ALREADY_COVERED`, `PARTIAL`, or `MISSING` with the owner citation, gap, and matching duplicate removal.

## Evidence output

Ordered output: a decision brief (scope, SSOT map, authority uplift, proof obligations, blast radius, README Checks alignment, verification status, change-contract and authorization references); candidate records `GL-DDMMYYYY-###` (gate and coverage status, R/D evidence, failure prevented, prevention point, target, draft delta or citation, witness, risk, priority `P1`-`P3` with `VERIFIED` or `UNVERIFIED`, remaining action); and a summary (proposals by priority and owner, covered citations, rejected and deferred counts, routing changes, unknowns). Unknown fields keep `Unknown` or `N/A + reason`; `P1` needs verified evidence and a concrete witness; truncation is reported as pending. A user-supplied session recap may back an `UNVERIFIED` candidate.

## Session-log acquisition

- Evidence acquisition only, ending at handoff to the promotion gate; the run supplies the concept query.
- Timeframes normalize to absolute timestamps in the requested timezone (end exclusive by default) or stop with `AMBIGUOUS_TIMEFRAME`. Only user-provided or approved roots are scanned, resolved absolutely, with traversal rejected; broad `{HOME}` scans are prohibited.
- Each source is `available_authorized`, `unavailable`, `skipped_unauthorized`, or `partial`; incomplete search yields `PARTIAL_SEARCH` or an `unknowns` entry, and discovery-only evidence never reaches high confidence.
- `terminal_state` is exactly one of `FOUND`, `NOT_FOUND_AFTER_COMPLETE_SEARCH`, `PARTIAL_SEARCH`, `INACCESSIBLE`, `UNPARSEABLE`, or `AMBIGUOUS_TIMEFRAME`.
- Packaging form per candidate: `skill`, `extend_existing`, `hook`, `subagent`, `skip`, or `defer`.
- Redact every snippet, path, and handoff value; quote only short proving snippets; tracked evidence files need an explicit user request; raw logs, transcripts, memories, and path inventories are never stored.
