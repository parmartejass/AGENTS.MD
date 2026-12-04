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
- 2026-10-03 agent-verified: a migration landing a structural rule must also satisfy it; a CLI moved verbatim into the package entry stayed green because only entry presence was checked, so verify changed artifacts against the full rule.
- 2026-09-27 user-reported: prompt-originated decisions were omitted from project docs and lost; validate through intake evidence and independent review.
- 2026-10-05 agent-verified: fixtures re-validated the unchanged live repository 152 times (64 of 70 suite seconds); validate once per process while files are unchanged.
- 2026-09-08 agent-verified: on Windows, directory-entry metadata omitted the hardlink count that direct path metadata reported; file safety resolves through the inventory owner.
- Ensure `python` resolves to Python 3.11+ (Windows Store aliases may not run); keep generated artifacts untracked per `docs/project/rules/rules.md` and `.gitignore`.
- Vocabulary scanning cannot prove fallback intent (2026-05-24); required-doc discovery from path examples creates shadow authority, so branches are declared explicitly (2026-09-08); cross-doc route lines drift, so relations live only in `ssot.md` (2026-09-20).

## User decision style
- The user decides at jurisdiction level (SSOT, SRP, stable interface, no hardcoding), not code level; success is subtraction, config over code, and one near-instant call per intent; verification MUST be demonstrable to an operator, not a review narrative.

## Verification tips
- When a repo adopts this pack, run the README Checks project-docs command early; keep external-service procedures in the owning skill or integration folder.
