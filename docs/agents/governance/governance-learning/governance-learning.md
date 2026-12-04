---
doc_type: runbook
ssot_owner: docs/agents/governance/governance-learning/governance-learning.md
update_trigger: promotion gate, evidence output shape, or acquisition contract changes
---

# Governance Learning

Jurisdiction: session-evidenced governance-learning candidates, their promotion gate, evidence output, and bounded session-log evidence acquisition.

## Applicability

- This owner applies only when explicitly invoked for a session-evidenced reusable governance gap; a missing observation returns `UNVERIFIED` with the missing source, and missing evidence MUST NOT justify inventing a policy.
- Candidates, including drafts using MUST, stay proposed until adopted through their owner, and candidate wording MUST separate existing obligation, proposal, and illustrative text; priority labels rank proposals and MUST NOT imply authority. Policy from popularity, self-authorized edits, and raw transcripts in the repository are prohibited.
- A learning is an evidenced recurring pitfall, missing invariant, witness, owner, or routing or template defect with a concrete prevention point; it is governance-level when it changes reusable behavior across tasks or repositories.

## Promotion gate

Required before drafting, and before de-duplication, backlog, or edits: promotion requires a reusable governance gap; repetition alone is insufficient, but one verified critical failure qualifies. Each candidate gets exactly one status: `PROMOTE_FOR_DEDUP` (resolve existing coverage and owner), `DEFER_EVIDENCE_GAP` (named missing source and next action), or one of `REJECT_TASK_LOCAL`, `REJECT_TOOL_BUDGET`, `REJECT_TEMPORARY_EXECUTION_PREFERENCE`, `REJECT_WEAK_EVIDENCE`, `REJECT_CONFLICTS_WITH_SSOT`, `REJECT_NON_GOVERNANCE` with evidence and reason. Promoted candidates record `ALREADY_COVERED`, `PARTIAL`, or `MISSING` against the highest owning jurisdiction.

## Evidence output

Required in order: a decision brief (scope, SSOT map, verification status); candidate records `GL-DDMMYYYY-###` (gate and coverage status, evidence, prevention point, target, draft delta, witness, priority `P1`-`P3` with `VERIFIED` or `UNVERIFIED`); and a summary by priority and owner. Unknown fields keep `Unknown` or `N/A + reason`; `P1` requires verified evidence and a concrete witness, discovery-only evidence MUST NOT reach high confidence before source-system confirmation, and truncation is reported as pending.

## Session-log acquisition

- Acquisition is evidence only, ending at handoff to the promotion gate; the run supplies the concept query, and storing concept-specific search terms here is prohibited.
- Timeframes MUST normalize to absolute timestamps or stop with `AMBIGUOUS_TIMEFRAME`; only user-provided or user-approved roots, resolved to absolute paths, may be scanned, and broad `{HOME}` or unapproved sources are prohibited. Each run MUST record terms, ordering, files and bytes, elapsed cost, termination, and coverage; expanded scope requires an explicit contract.
- Each source is `available_authorized`, `unavailable`, `skipped_unauthorized`, or `partial`; authorized sources not fully searched MUST yield `PARTIAL_SEARCH` or an explicit `unknowns` entry; `terminal_state` is exactly one of `FOUND`, `NOT_FOUND_AFTER_COMPLETE_SEARCH`, `PARTIAL_SEARCH`, `INACCESSIBLE`, `UNPARSEABLE`, or `AMBIGUOUS_TIMEFRAME`.
- Packaging form per candidate: `skill`, `extend_existing`, `hook`, `subagent`, `skip`, or `defer`.
- Every snippet, path, and handoff value MUST be redacted, and only short proving snippets may be quoted; storing raw logs, transcripts, memories, rollout summaries, personal details, or path inventories is prohibited, and tracked evidence files require an explicit user request.
