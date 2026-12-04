---
doc_type: reference
ssot_owner: docs/project/changelog/changelog.md
update_trigger: non-trivial work closes OR closure-record field contract changes
---

# Changelog

## Boundary
- This branch owns tracked closure-record facts for completed non-trivial work; it does not own behavior, invariants, goals, rules, data truth, architecture, rationale, active work, raw prompts, transcripts, or unpromoted evidence.

## Invariant
- Each record references the owning authority for its durable facts or records `N/A + reason`, never substitutes for owner promotion, and stores no secrets, credentials, PII, customer data, or oversized artifacts.

## Field Contract
- Field template and order are owned by `docs/agents/governance/evidence/evidence.md`; independent review and Main's acceptance are lifecycle evidence under `Orchestration.md`, not fields here. Earlier records `CH-20260621-001` through `CH-20261024-001` are read in git history: `changelog.md` at commit `99c1de4` from `CH-20261002-001`, older ones in `docs/project/changelog/history.md` at commit `ad38a4b`; their superseded roles, paths, and commands are not active instructions.

## Entries
- Change ID/date/status: CH-20261204-001 / 2026-12-04 / closed.
- Closure statement: instructions and code halved against commit `99c1de4` with no subagents and no questions; public API, CLI flags, result envelopes, and X outputs and messages are preserved. Share of `99c1de4` (lines/words/bytes): all tracked files 39.3/49.7/48.2%; Python 39.7/49.6/46.0%; Markdown 39.4/49.0/49.1%.
  - Retired by decision: only the machine-readable `Orchestration.md` contract and its validators. Its 9 roles, 9 states, 15 transitions, 18 plan fields, 5 correction classes, and 4 intake outcomes all remain in the prose, it had no other consumer, and the governance check keeps the authority marker, readability, and foundation role.
  - Replaced: the YAML-subset manifest parser by the standard JSON reader; PyYAML, as witness only, parses the current manifest equal to the JSON reader and the `99c1de4` manifest equal to its parser, and every removed detection signal stays covered.
  - Restored after review: citation-token guard, numbered-folder router names, bounded Git capture and tree time bound, cached-file revalidation on reuse, the FP-03 docs timing test, single-request governance search, the `x_search` enrichment shape, and all X message wording.
  - Remaining output change: governance-core path, alias, and Git failure diagnostics are consolidated; statuses and envelopes are unchanged.
  - Obligation audit: every `99c1de4` binding statement (902) was matched against the current corpus and lost duties were restored to their owners; remaining weak matches are reworded equivalents or the retired contract.
- Owner promotion references: `docs/project/goal/goal.md` durable intent (2026-12-04 halving).
- Changed surfaces grouped by owner: constitution, lifecycle, `docs/agents/` owners (X references merged into its `SKILL.md`), project docs, governance-core, and the X workspace.
- Verification command/manual witness and result: README Checks (full, strict, docs, project docs), all three test suites, pyflakes, a stale-reference search, the principles block hash against `99c1de4`, and an X differential replay against `99c1de4` covering retry, failure, OAuth, help, and enrichment paths (identical): passed.
- Residual risks/follow-up: `Orchestration.md` workflow-graph invariants are guarded by review only; CLI runs take 109-240 ms (`99c1de4`: 142-395 ms), above the FP-03 100 ms target because of interpreter start, while the in-process docs check meets it.
- Commit/PR reference: branch `claude/eloquent-goldberg-u2kqty`; no PR.
