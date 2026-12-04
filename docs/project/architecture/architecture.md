---
doc_type: reference
ssot_owner: docs/project/architecture/architecture.md
update_trigger: repo layout, authority-routing profiles, or validation scripts change
---

# Architecture

## Boundary
- This root doc owns architecture pointers, responsibility splits, authority graph summaries, and structural relationships; other project facts, reusable policy, payloads, and work status keep their owners.

## Current Summary
- A governance-pack source: reusable policy and assets under `docs/agents/` in three layers (`governance/` task jurisdictions including the skills, settings, and MCP standards; `interfaces/` external systems; `playbooks/` internal design choices), each jurisdiction one packaged folder `<name>/<name>.md` plus `<name>_index.md`; project docs under `docs/project/`; validation under `scripts/`.

## Entrypoints
- Constitution `AGENTS.md` (`CLAUDE.md` is the Claude Code loader stub); lifecycle `Orchestration.md`; Governance Agent routing `agents-manifest.yaml`; docs root `docs/docs_index.md`; governance docs `docs/agents/agents_index.md`; governance-core package `scripts/check_governance_core/` (commands: README Checks).

## SSOT pointers (concept -> owner)
- Cross-doc relations under `docs/agents/`: `docs/agents/governance/ssot/ssot.md`; owner docs carry no route lines.
- Docs placement, headers, project-doc scaffold, durable-record mechanics: `docs/agents/governance/documentation/documentation.md`.
- Cross-project decisions: `docs/agents/governance/ssot/authority-decisions/authority-decisions.md` (project truth, closure records, non-owner evidence: `SSOT-DEC-004`); closure facts in `docs/project/changelog/changelog.md` with the field order owned by `docs/agents/governance/evidence/evidence.md`.
- Durable intent: `docs/project/goal/goal.md`; data truth: `docs/project/data-truth/data-truth.md`; learnings: `docs/project/learning/learning.md`; protected behavior: a branch-local architecture subdoc when concrete protected behavior exists.
- Governance-core validation: the package public API (`scripts/check_governance_core/__init__.py`); check IDs, order, and reconciliation are private engine facts.

## Authority graph (owner -> dependents)
- `AGENTS.md` -> sole principle text and precedence, plus the structural declarations (FP block shape, foundation membership, orchestration-authority marker) the governance check consumes; nothing copies principle text or a hash.
- `Orchestration.md` -> sole lifecycle authority; its checker-readable contract block is structurally validated behind the public API; live agent behavior requires agent evidence and review.
- `agents-manifest.yaml` -> Governance Agent profile and fallback routing only, never task sources or the research corpus; parsed by the private strict YAML-subset reader, which rejects unsupported syntax and duplicate keys.
- `documentation.md` -> sole line-limit, doc-type, and required-project-branch declarations; `coding.md` -> sole `code_decomposition_review_lines` value for the Python size warning; both fail explicitly when missing.
- `scripts/check_governance_core/` -> one plain-data public API (`__init__.py` re-exports `__all__`; `__main__.py` only delegates to `main`). Private modules: `_api` (request validation, failure envelopes), `_cli`, `_engine` (registry, modes, roots, result envelopes), `_inventory` (one cached bounded tree walk, the sole path validator rejecting aliases, noncanonical paths, and files changed since first validation), `_git_capture` (bounded `git ls-files`), `_declared_paths`, `_documents` (Markdown parsing, markers, routed corpus, one shared Python parse per file), `_manifest`, `_governance_checks` with `_orchestration`, `_docs_checks`, `_repository_checks`, `_folder_architecture` with `_package_interface`, and `_python_safety`.
- Root authority order plus `docs/agents/agents_index.md` topology -> the ordered `resolve_documents` corpus (`README.md` Programmatic API).

## Modularity witness boundary
- Enforced below each Python source root declared in the pack's and, when different, the host's record: `__init__.py` in every Python folder, no module directly in a root, no nested roots, `__all__` declared once, complete and bound, `_`-prefixed or `test*` non-entry modules, thin `__main__.py`, no cross-package `_` imports. Declared exceptions and root launchers warn; other Python files outside every root fail.
- Not claimed: launcher bodies, member privacy, import direction, annotated or computed `__all__`, conditional-only bindings, or semantic hardcoding scans. Re-verify through README Checks when the coding table, folder rule, root markers, or package layout change.

## Packaged-folder adoption (agent decisions implementing the 2026-10-03 and 2026-10-04 user decisions)
- `scripts/` is a declared source root holding only packages; the package runs as `python -m scripts.check_governance_core` without import-path manipulation. A differing host record declares its own roots and exceptions, possibly none.
- Tests exercise the public API by jurisdiction through shared `_test_support` fixtures.
- `X-Bookmarks Import/` is the `SSOT-DEC-001` non-owner workspace and the deferred packaged-folder exception below; its tests live beside the scripts they load.

## Reserved jurisdictions
- Reserved, not created: `interfaces/printer`, `interfaces/web-api`, `interfaces/database`, `playbooks/naming`; each is declared on first use through a `supersession` record.

## Governance source roots
<!-- governance-core-python-root: scripts -->
<!-- governance-core-python-root: X-Bookmarks Import -->
<!-- governance-core-python-package-exception: X-Bookmarks Import -->
- These markers declare the enforced and the exempt Python source roots (user decisions 2026-10-03 and 2026-10-04).

## Outputs
- A vendored pack under `.governance/` in downstream repos, with project docs under the host's `docs/project/`.
