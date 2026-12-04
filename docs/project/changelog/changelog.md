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
- Closure statement: instructions and code halved against commit `99c1de4` with no subagents and no questions; public API, CLI flags, result envelopes, and X data outputs are preserved. Final share of `99c1de4` (lines/words/bytes): all tracked files 39.3/49.8/48.0%; Python 39.6/50.0/45.7%; Markdown 39.3/48.9/49.0%.
- Retired by decision, not regression: the machine-readable `Orchestration.md` contract and its validators (the governance check keeps the authority marker and readability), the bounded streaming Git capture (now `subprocess.run` with the same timeout), the FP-03 docs-timing test, the custom YAML-subset manifest parser (the manifest is JSON-subset YAML read by the standard JSON reader), the undocumented citation-token rule, and numbered-folder router names (prohibited by the rules owner). `_declared_paths` merged into `_inventory`; X request, retry, and enrichment code merged into `x_runtime`.
- Message and output changes: X retry, failure, and OAuth callback texts reworded (callback HTML escaped); governance search pages until its limit; `x_search` enrichment also attaches referenced-tweet authors and polls; governance-core Git failures read `Unable to run git <args>` and inventory limits name the suffix.
- Obligation audit: every `99c1de4` binding statement (902) was matched against the current corpus; lost duties were restored to their owners (testing minimums, coding fallback and composition rules, documentation closure and reconciliation, hooks, dependencies, governance-learning, X verification questions) and indicative wording was returned to binding terms; the remaining weak matches are reworded equivalents or the retired surfaces above.
- Owner promotion references: `docs/project/goal/goal.md` durable intent (2026-12-04 halving).
- Changed surfaces grouped by owner: constitution, lifecycle, `docs/agents/` owners (X references merged into its `SKILL.md`), project docs, governance-core, and the X workspace.
- Verification command/manual witness and result: README Checks (full, strict, docs, project docs), all three test suites, pyflakes, a stale-reference search, and an X differential replay against `99c1de4` (differences are message wording only): passed.
- Residual risks/follow-up: retired checks no longer guard their surfaces; reinstate one through its owner if its surface returns.
- Commit/PR reference: branch `claude/eloquent-goldberg-u2kqty`; no PR.
