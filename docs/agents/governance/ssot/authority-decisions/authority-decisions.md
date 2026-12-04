---
doc_type: decision
ssot_owner: docs/agents/governance/ssot/authority-decisions/authority-decisions.md
update_trigger: cross-project SSOT authority decisions change OR migration contracts are added or updated
---

# Authority Decisions

Jurisdiction: cross-repo governance authority decisions and their migration contracts; content is limited to decision records.

- Each active record carries: Decision ID, Status, Scope, Canonical owner, Allowed non-owner locations, Forbidden duplicates, Coordinated update set, Verification witness, Review trigger.
- Secret-bearing, generated-data, or machine-local roots never parent reusable governance assets. A mixed domain may hold a non-owner workspace only when a record here names its owner, allowed paths, and forbidden duplicates; that is hierarchical, never parallel, authority.
- A canonical-owner change updates its coordinated set in one change; migrating docs first and tooling later is prohibited.

## SSOT-DEC-001 - Reusable X skill authority vs X workspace

- Status: active. Scope: reusable X API skill guidance versus the adjacent X research, data, and import workspace.
- Canonical owner: `docs/agents/governance/skills/x-api-data-access/`.
- Allowed non-owner: `X-Bookmarks Import/` for bookmark exports, research notes, fetch scripts, and experiments; workspace skill experiments stay non-canonical until migrated under `docs/agents/governance/skills/<skill-name>/`; secret files such as `.x_token.json` stay untracked.
- Forbidden: a tracked second `x-api-data-access/SKILL.md`, or docs or tooling treating `X-Bookmarks Import/` as the canonical skill root.
- Coordinated set: `docs/agents/governance/skills/skills.md`, `docs/agents/agents_index.md`, `README.md`, `agents-manifest.yaml`, `scripts/check_governance_core/`.
- Witness: the full governance-core check passes; `README.md` and the agents index name `docs/agents/governance/skills/` as the skill root; the canonical bundle exists.
- Review trigger: moving canonical X skill ownership, or treating `X-Bookmarks Import/` as a governance asset root.

## SSOT-DEC-003 - Docs router authority vs canonical narrative leaf docs

- Status: active. Scope: packaged-folder public entrypoints for code (the native package entry) and docs (the folder router).
- Canonical owner: `AGENTS.md` Jurisdictional Decomposition for the contract; the coding and documentation owners for mechanics; the governance-core public contract for validation.
- Allowed non-owner: router-linked public leaves in the same folder; router-only payload folders (JSON, TOML, generated outputs, dated evidence); runtime identity files such as `SKILL.md` and `mcp.json` owned by their authorities.
- Forbidden: `index.md` as the universal router; leaf-name registries such as `scripts/migrated_router_leaves.json`; contract filenames hardcoded outside the public contract; competing public files in one folder; custom entry files over a native package mechanism (including the superseded `scripts/<feature>/<feature>_main.py`).
- Coordinated set: the constitution, coding and documentation owners, the project architecture record, `agents-manifest.yaml`, `README.md`, and the governance-core package with its tests and consumers.
- Witness: the full check and regression tests pass, including negative router, structure, and Python-safety cases.
- Review trigger: changing router, leaf, or Python packaged-folder rules without updating the public contract, tests, and the coding table; revisiting the `<authority>_index.md` router name (the custom entry-file exception retained by the 2026-10-03 user decision in this repository's `docs/project/goal/goal.md`); reintroducing `index.md`; repurposing `SKILL.md` or `mcp.json`.

## SSOT-DEC-004 - Project truth authority, closure records, and non-owner evidence

- Status: active. Scope: project-doc truth ownership, tracked changelog closure records, evidence boundaries, and mirror surfaces.
- Canonical owner: this record for the boundary; `AGENTS.md` for required-doc maintenance; `docs/agents/governance/documentation/documentation.md` for admission, placement, supersession, and the project-doc scaffold; `docs/project/changelog/changelog.md` for closure records; `docs/agents/governance/evidence/evidence.md` for the closure field order.
- Allowed non-owner: `goal.md` owns durable intent and other project owner docs their declared truth; the changelog holds closure facts only; planning notes, PR evidence, git history, and working evidence are evidence until promoted; final reports, PR or release descriptions, and checklists may mirror closure after the tracked changelog is updated or marked `N/A + reason`.
- Forbidden: a project truth owner outside the declared owner-doc path; the changelog as owner of behavior, intent, architecture, rules, data, policy, rationale, prompts, or unpromoted evidence; per-change changelog files, `docs/project/learning/changelog.md`, restored `docs/project/change-records/` or their schemas and checker flags; secret-bearing raw prompts in docs; working evidence treated as truth.
- Coordinated set: the constitution, documentation and evidence owners, project owner docs, `README.md`, `agents-manifest.yaml`, and the governance-core project-doc validator with tests.
- Witness: the project-docs check passes; changelog records cite promotion targets or `N/A + reason`; retired change-record surfaces stay absent; review finds no duplicate project-truth authority.
- Review trigger: a new project truth owner, moving intent out of `goal.md`, weakening promotion, changelog storage outside the owner and mirror set, copying the field template into non-owner docs, or restoring retired change records.
