---
doc_type: decision
ssot_owner: docs/agents/governance/ssot/authority-decisions/authority-decisions.md
update_trigger: cross-project SSOT authority decisions change OR migration contracts are added or updated
---

# Authority Decisions

Jurisdiction: cross-repo governance authority decisions and their migration contracts.

- Each active record carries: Status, Scope, Canonical owner, Allowed non-owner locations, Forbidden duplicates, Coordinated update set, Witness, Review trigger.
- Secret-bearing, generated-data, or machine-local roots never parent reusable governance assets; a mixed domain holds a non-owner workspace only when a record here names its owner, allowed paths, and forbidden duplicates.
- A canonical-owner change updates its coordinated set in one change; migrating docs first and tooling later is prohibited.

## SSOT-DEC-001 - Reusable X skill authority vs X workspace

- Status: active. Scope: reusable X API skill guidance versus the adjacent X research, data, and import workspace.
- Canonical owner: `docs/agents/governance/skills/x-api-data-access/`.
- Allowed non-owner: `X-Bookmarks Import/` for bookmark exports, research notes, fetch scripts, and non-canonical skill experiments; secret files such as `.x_token.json` stay untracked.
- Forbidden: a tracked second `x-api-data-access/SKILL.md`, or treating `X-Bookmarks Import/` as the canonical skill root.
- Coordinated set: `docs/agents/governance/skills/skills.md`, `docs/agents/agents_index.md`, `README.md`, `agents-manifest.yaml`, `scripts/check_governance_core/`.
- Witness: the full check passes; `README.md` and the agents index name `docs/agents/governance/skills/` as the skill root.
- Review trigger: moving canonical X skill ownership, or treating `X-Bookmarks Import/` as a governance asset root.

## SSOT-DEC-003 - Docs router authority vs canonical narrative leaf docs

- Status: active. Scope: packaged-folder public entrypoints for code (the native package entry) and docs (the folder router).
- Canonical owner: `AGENTS.md` Jurisdictional Decomposition for the contract; the coding and documentation owners for mechanics; the governance-core public contract for validation.
- Allowed non-owner: router-linked public leaves in the same folder; router-only payload folders; runtime identity files such as `SKILL.md` and `mcp.json`.
- Forbidden: `index.md` as the universal router; leaf-name registries; contract filenames hardcoded outside the public contract; competing public files in one folder; custom entry files over a native package mechanism (including the superseded `scripts/<feature>/<feature>_main.py`).
- Coordinated set: the constitution, coding and documentation owners, the architecture record, `README.md`, and the governance-core package with tests.
- Witness: the full check and regression tests pass, including negative router, structure, and Python-safety cases.
- Review trigger: changing router or packaged-folder rules without the public contract, tests, and the coding table; revisiting the `<authority>_index.md` router name (the custom entry-file exception retained by the 2026-10-03 user decision in `docs/project/goal/goal.md`); reintroducing `index.md`.

## SSOT-DEC-004 - Project truth authority, closure records, and non-owner evidence

- Status: active. Scope: project-doc truth ownership, tracked changelog closure records, evidence boundaries, and mirror surfaces.
- Canonical owner: this record for the boundary; the documentation owner for admission, placement, and the project-doc scaffold; `docs/project/changelog/changelog.md` for closure records; the evidence owner for the closure field order.
- Allowed non-owner: project owner docs own their declared truth (`goal.md` durable intent); planning notes, PR evidence, and git history are evidence until promoted; reports may mirror closure after the changelog is updated.
- Forbidden: a project truth owner outside the declared owner-doc path; the changelog as owner of behavior, intent, architecture, rules, data, or unpromoted evidence; per-change changelog files or restored `docs/project/change-records/` surfaces; secret-bearing raw prompts in docs.
- Coordinated set: the constitution, documentation and evidence owners, project owner docs, `README.md`, `agents-manifest.yaml`, and the governance-core project-doc validator with tests.
- Witness: the project-docs check passes; changelog records cite promotion targets or `N/A + reason`; retired change-record surfaces stay absent.
- Review trigger: a new project truth owner, moving intent out of `goal.md`, weakening promotion, or restoring retired change records.
