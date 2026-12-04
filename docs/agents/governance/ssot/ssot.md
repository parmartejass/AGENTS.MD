---
doc_type: reference
ssot_owner: docs/agents/governance/ssot/ssot.md
update_trigger: governance responsibilities change, a jurisdiction is added or declared, OR the repo adopts a new SSOT layout
---

# SSOT

Jurisdiction: concept -> owner -> path routing for every cross-jurisdiction dependency; no concept policy is defined here.

- Owner docs name a dependency only by its jurisdiction noun; this table resolves the noun. A concrete project owner resolves through the project architecture record and its public contract; when this map is too abstract, the authority-decisions register is the next authority.
- `AGENTS.md` "Resolve once before fan-out" is the sole rule owner for canonical values: documentation defines meaning, config maps roles to owners, the domain package owns the resolver and projection that every surface consumes (coding, project architecture), validation replays the owner and asserts equality (evidence), and raw evidence stays audit-only (evidence, security).

| Concept | Jurisdiction | Route |
| --- | --- | --- |
| Prompt decomposition, packaged-folder contract, intake dispositions, precedence | constitution | `AGENTS.md` |
| Roles, intake sequencing, phases, terminal decisions | orchestration | `Orchestration.md` |
| Task-signal routing to governance authorities | manifest | `agents-manifest.yaml` |
| First-principles gate, root-cause uplift, retrieval and discovery, baseline and supersession schema | principles | `docs/agents/governance/principles/principles.md` |
| Truth layers, witnesses, verification floors, real-file testing, fixtures, guard runs, rewrite risk, performance, change contract, release, rollback, changelog field order | evidence | `docs/agents/governance/evidence/evidence.md` |
| Defect vocabulary, RCA workflow and methods, bugfix scaffold | bugfix | `docs/agents/governance/bugfix/bugfix.md` |
| Code authority mechanics, native-package code mechanics, dependency direction, adapters, no fallback paths, comments, workflow registry, purification | coding | `docs/agents/governance/coding/coding.md` |
| Logging channels, error taxonomy, catching policy, silent failures | logging | `docs/agents/governance/coding/logging/logging.md` |
| Docs admission, supersession, placement, headers, routers, project-doc scaffold, line limit, permitted fact owners | documentation | `docs/agents/governance/documentation/documentation.md` |
| Secrets, redaction, injection, transport, permissions, dependency admission, lockfile, upgrade, scan | security | `docs/agents/governance/security/security.md` |
| Governance-learning candidates, promotion gate, session-log evidence | governance-learning | `docs/agents/governance/governance-learning/governance-learning.md` |
| Prompt scaffolds | prompt-authoring | `docs/agents/governance/prompt-authoring/prompt-authoring.md` |
| Skill bundles and platform adapters | skills | `docs/agents/governance/skills/skills.md` |
| Shared settings payloads and runtime hooks | settings | `docs/agents/governance/settings/settings.md` |
| Shared MCP payloads | mcp | `docs/agents/governance/mcp/mcp.md` |
| Cross-project authority decisions | decisions register | `docs/agents/governance/ssot/authority-decisions/authority-decisions.md` |
| Repository structure, docs, and Python packaged-folder validation | governance-core public contract | `scripts/check_governance_core/` |
| Constants, config keys, defaults, schema, loader, repair, config-driven selection, backend-selection rules | config | `docs/agents/playbooks/config/config.md` |
| Item and run outcomes, work reconciliation, user-facing summary, log schema, output locations | run-outcomes | `docs/agents/playbooks/run-outcomes/run-outcomes.md` |
| Transformation authorization, bounded processing, merge integrity | io-batch | `docs/agents/playbooks/io-batch/io-batch.md` |
| Design tokens, states, keyboard, accessibility, feedback presentation | design-system | `docs/agents/playbooks/design-system/design-system.md` |
| Artifact build, version identity, signing, provenance | packaging | `docs/agents/playbooks/packaging/packaging.md` |
| Excel backend selection, data rules, COM lifecycle | excel | `docs/agents/interfaces/excel/excel.md` |
| PDF merge invariants and witnesses | pdf | `docs/agents/interfaces/pdf/pdf.md` |
| Path validation, write state machine, two-phase commit | filesystem | `docs/agents/interfaces/filesystem/filesystem.md` |
| Subprocess bounds, containment, owned-process termination | os-processes | `docs/agents/interfaces/os-processes/os-processes.md` |
| UI-thread safety, queue drain, cancellation | gui-toolkit | `docs/agents/interfaces/gui-toolkit/gui-toolkit.md` |
| Workbook, header, portal, mapping, and source truth; `is_*`, `require_*`, `validate_*` rules; module contracts; selected runtime path | declared data, rule, or entrypoint owner | the declared owner |
| Project intent, rules, architecture and authority graph, data-truth provenance, closure records, learnings | project docs | `docs/project/project_index.md` |
| Reserved: printer, web-api, database (interfaces); naming (playbooks) | declared on first use through a supersession record | none until declared |
