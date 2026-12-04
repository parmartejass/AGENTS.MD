---
doc_type: reference
ssot_owner: docs/project/architecture/architecture.md
update_trigger: repo layout, authority-routing profiles, or validation scripts change
---

# Architecture

## Boundary
- This root doc owns architecture pointers, responsibility splits, authority graph summaries, and structural relationships; it does not own project goal, reusable policy, data truth, closure records, learnings, payloads, or work status.

## Current Summary
- The repo is a governance-pack source: reusable policy and assets under `docs/agents/`, project authority docs under `docs/project/`, validation under `scripts/`.
- `docs/agents/` has three layers: `governance/` (task jurisdictions, including the skills, settings, and MCP standards), `interfaces/` (external systems), and `playbooks/` (internal design choices); each jurisdiction is one packaged folder `<name>/<name>.md` plus `<name>_index.md`, without numeric prefixes.

## Entrypoints
- Constitution `AGENTS.md`; lifecycle `Orchestration.md`; Governance Agent routing `agents-manifest.yaml`; docs root `docs/docs_index.md`; governance docs `docs/agents/agents_index.md`; governance-core package `scripts/check_governance_core/` (commands: README Checks).

## SSOT pointers (concept -> owner)
- Cross-doc relations under `docs/agents/`: `docs/agents/governance/ssot/ssot.md`; owner docs carry no route lines.
- Docs placement, headers, project-doc scaffold, durable-record mechanics: `docs/agents/governance/documentation/documentation.md`.
- Project truth, closure records, non-owner evidence: `SSOT-DEC-004` in `docs/agents/governance/ssot/authority-decisions/authority-decisions.md`; closure facts in `docs/project/changelog/changelog.md` with the field order owned by `docs/agents/governance/evidence/evidence.md`.
- Durable intent: `docs/project/goal/goal.md`; data truth: `docs/project/data-truth/data-truth.md`; learnings: `docs/project/learning/learning.md`; protected behavior: a branch-local architecture subdoc when concrete protected behavior exists.
- Governance-core validation: the package public API (`scripts/check_governance_core/__init__.py`); check IDs, order, and reconciliation are private engine facts.

## Authority graph (owner -> dependents)
- `AGENTS.md` -> sole principle text and precedence, plus the structural declarations (FP block shape, Mandatory Foundations membership, orchestration-authority marker) consumed by lower owners, loaders, and the governance check; no Python or project doc copies principle text or a hash.
- `Orchestration.md` -> sole lifecycle authority; the check validates only that it is the declared, readable, canonical file; live agent behavior needs agent evidence and independent review.
- `agents-manifest.yaml` -> Governance Agent profile and fallback routing only; never selects task sources or the research corpus.
- `documentation.md` -> sole line-limit, doc-type, and required-project-branch declarations; `coding.md` -> sole `code_decomposition_review_lines` value for the Python size warning; both fail explicitly when missing.
- `scripts/check_governance_core/` -> one plain-data public API (`__init__.py` re-exports `__all__`; `__main__.py` only delegates to `main`). Private modules: `_api` (request validation, failure envelopes), `_cli` (argument parsing, one `dictConfig`, rendering), `_engine` (registry, modes, roots), `_results` (envelopes), `_inventory` (one cached bounded tree walk rejecting aliases, hardlinks, and noncanonical paths, plus bounded `git ls-files`), `_documents` (Markdown parsing, markers, routed corpus), `_declared_paths`, `_manifest`, `_governance_checks` (constitution, principles shape, foundations), `_docs_checks`, `_repository_checks`, `_folder_architecture` with `_package_interface`, `_python_modules` (one parse per file, shared), and `_python_safety`.
- Root authority order plus `docs/agents/agents_index.md` topology -> the ordered corpus from `resolve_documents`: `AGENTS.md`, `Orchestration.md`, then routed leaves.

## Modularity witness boundary
- Enforced: native-package structure below each Python source root declared in the pack's record at the governance root and, when it differs, the host's record at the repository root (`__init__.py` in every Python folder, no module directly in a root, no nested or overlapping roots, no host root inside the governance root); `__all__` declared once, complete and bound; non-entry modules `_`-prefixed or `test*`; thin `__main__.py`; no cross-package `_` imports. Declared exceptions and root launchers are reported as warnings; other Python files outside every root fail.
- Not claimed: launcher bodies, member-level privacy, import direction, imports through other bases, annotated or computed `__all__`, conditional-only bindings, semantic hardcoding scans, or that README commands run from the governance root. Re-verify through README Checks when the coding table, folder rule, root markers, or package layout change.

## Packaged-folder adoption (agent decisions implementing the 2026-10-03 and 2026-10-04 user decisions)
- `scripts/` is a declared source root holding only packages; the package runs as `python -m scripts.check_governance_core` without import-path manipulation, and the superseded custom entry file was removed without a shim.
- The folder-architecture check receives both roots from the engine: the pack record must declare at least one root; a differing host record declares its own roots and exceptions and may declare none.
- Tests mirror private-module jurisdictions (`test_docs_policy`, `test_inventory`, `test_folder_architecture`, `test_foundations`, `test_public_api`, and others); `_test_support` validates the unchanged live repository once per process and reuses the memo while the constitution and declared foundations keep their file state.
- `X-Bookmarks Import/` is the `SSOT-DEC-001` non-owner workspace and the deferred packaged-folder exception below; its tests live beside the scripts they load.

## Reserved jurisdictions
- Reserved, not created: `interfaces/printer`, `interfaces/web-api`, `interfaces/database`, `playbooks/naming`; each is declared on first use through a `supersession` record.

## Governance source roots
<!-- governance-core-python-root: scripts -->
<!-- governance-core-python-root: X-Bookmarks Import -->
<!-- governance-core-python-package-exception: X-Bookmarks Import -->
- These markers declare the Python source roots the folder-architecture check enforces and the roots exempt from it; a vendored host's own record supplies only the host's roots (user decisions 2026-10-03 and 2026-10-04).

## Outputs
- A vendored pack under `.governance/` in downstream repos (`.governance/AGENTS.md`, `.governance/Orchestration.md`, `.governance/docs/agents/`), with project docs under the host's `docs/project/`; repo-owned assets under `docs/agents/governance/skills/`, `settings/`, and `mcp/`. Retired change-record checker surfaces stay governed by `SSOT-DEC-004`.
