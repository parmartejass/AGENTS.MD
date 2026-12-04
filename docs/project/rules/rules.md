---
doc_type: policy
ssot_owner: docs/project/rules/rules.md
update_trigger: governance rules change OR new recurring maintenance pitfalls emerge
---

# Rules (Do / Don't)

## Boundary
- This root doc owns project-local do/don't constraints that supplement, never duplicate, `AGENTS.md`; it does not own reusable policy, architecture, data truth, learnings, or task status.

## Do
- Keep repository checks deterministic and dependency-minimal.
- Place reusable source assets per the authority-decisions register; workspace exceptions stay non-owner locations; skills follow the skills owner.
- Keep cross-jurisdiction relations between `docs/agents/` owners only in the ssot jurisdiction; other owner docs name a jurisdiction by its noun.

## Don't
- Track generated artifacts (bytecode, caches, local outputs).
- Add route lines, cross-jurisdiction paths, or numeric prefixes to owner docs outside the ssot jurisdiction.
- Reintroduce retired root runtime copies, projection helpers, or reference-application templates.
- Move external-service setup or local runtime configuration out of its consumer or source owner under the settings standard.
