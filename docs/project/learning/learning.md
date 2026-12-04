---
doc_type: runbook
ssot_owner: docs/project/learning/learning.md
update_trigger: new operational learnings/pitfalls discovered in real use
---

# Learning Notes

## Boundary
- This root doc owns durable operational learnings and recurring pitfalls; it does not own change history, task status, reusable policy, goals, architecture, or data truth.

## Common pitfalls
- 2026-10-03 user-reported: agents "fail to comply" with packaged-folder instructions; one incidence agent-verified, cause unverified. Validate through the consolidated contract, its structural witness, and independent review.
- 2026-10-03 agent-verified: a migration landing a structural rule must also satisfy it; a 146-line CLI moved verbatim into the package entry stayed green because only entry presence was checked. Verify every changed artifact against the full rule, with a manual witness where the checker is silent.
- 2026-09-27 user-reported: prompt-originated decisions were omitted from project docs and lost; validate through intake evidence and independent review.
- 2026-10-05 agent-verified: fixtures re-validated the unchanged live repository 152 times (64 of 70 suite seconds); validate once per process and reuse only while the validated files are unchanged.
- 2026-09-08 agent-verified: on Windows, directory-entry metadata omitted the hardlink count that direct path metadata reported; file safety resolves through the inventory owner.
- Ensure `python` resolves to Python 3.11+ (Windows Store aliases may not run); keep generated artifacts untracked per `docs/project/rules/rules.md` and `.gitignore`.
- Broad vocabulary scanning cannot prove fallback intent and was rejected as the no-fallback witness (2026-05-24); required-doc discovery from `AGENTS.md` path examples creates shadow authority, so the docs policy declares branches explicitly (2026-09-08); cross-doc route lines in owner docs drift, so relations live only in `ssot.md` (2026-09-20).

## User decision style
- The user decides at jurisdiction level (SSOT, SRP, stable interface, no hardcoding), not at code level; success is subtraction, config over code, and one near-instant call per intent; replies are few words per line and verification is demonstrable to an operator.

## Verification tips
- When a repo adopts this pack, run the README Checks project-docs command early; keep external-service procedures in the owning skill or integration folder.
