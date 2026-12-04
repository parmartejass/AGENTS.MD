---
doc_type: policy
ssot_owner: docs/project/rules/rules.md
update_trigger: governance rules change OR new recurring maintenance pitfalls emerge
---

# Rules (Do / Don't)

## Boundary
- This root doc owns project-local do/don't constraints that supplement `AGENTS.md`; duplicating its rules here is prohibited; other facts keep their owners.

## Do
- Repository checks MUST remain deterministic and dependency-minimal.
- Reusable source-asset placement MUST follow the authority-decisions register; workspace exceptions remain non-owner locations; repo-owned skill content and packaging MUST follow the skills owner.

## Don't
- Generated artifacts (bytecode, caches, local outputs) MUST NOT be tracked.
- Numeric prefixes in folder names or titles are prohibited.
- Retired root runtime copies, projection helpers, and reference-application templates MUST NOT be reintroduced.
- External-service setup and local runtime configuration MUST remain with their consumer or source owner under the settings standard.
