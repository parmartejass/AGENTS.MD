# AGENTS.MD (Repo) - Canonical Governance Pack

Reusable, repo-agnostic governance pack for autonomous coding agents. Start with `AGENTS.md` Mandatory Foundations, then follow `Orchestration.md`.

## Canonical SSOT

- Constitution, Fundamental Principles, and precedence: `AGENTS.md` (a loader stub in consuming repos); lifecycle and foundation loading: `Orchestration.md`; Governance Agent routing: `agents-manifest.yaml`; `CLAUDE.md`: the Claude Code loader stub.
- Docs: `docs/docs_index.md`; governance, interfaces, and playbooks: `docs/agents/agents_index.md`; cross-project decisions: `docs/agents/governance/ssot/authority-decisions/authority-decisions.md`; project docs: `docs/project/project_index.md` (durable intent in `docs/project/goal/goal.md`).
- Repo-owned agent assets: skills `docs/agents/governance/skills/`, settings `docs/agents/governance/settings/`, MCP `docs/agents/governance/mcp/`.
- Checks: the `scripts/check_governance_core/` package in the declared source root `scripts/`; `X-Bookmarks Import/` is the non-owner workspace exception (`SSOT-DEC-001`).

## Use in other repos (submodule)

```powershell
git submodule add -b main https://github.com/parmartejass/AGENTS.MD.git .governance
git -C .governance pull --ff-only origin main   # update the pack, then commit only the pointer
git clone --recurse-submodules <repo-url>       # clone with the pack
```

Create `AGENTS.md` and, for Claude Code, `CLAUDE.md` at the project root containing `@.governance/AGENTS.md` and `@.governance/Orchestration.md` (run `git submodule update --init --recursive` when `.governance/` is empty). Governance-root declarations resolve inside `.governance/`; project docs stay under the project's own `docs/project/`. Edits to `.governance/` are committed in the pack repo (`AGENTS.md` Submodule Workflow Rules). Setup commands are examples; mutations stay within the authorization resolved through `AGENTS.md` and `Orchestration.md`.

## Checks

Python 3.11+, from the repository root (the governance and import root) with `-B` and `PYTHONDONTWRITEBYTECODE=1`; use `python` when that is the verified executable.

- Full checks (governance, manifest, docs, project docs, repository hygiene, folder architecture, Python safety): `python3 -B -m scripts.check_governance_core`; add `--fail-on-safety-warnings` for strict safety, or run `--only-docs-ssot` or `--only-project-docs` alone.
- Regression tests: `python3 -B -m unittest discover -s scripts/check_governance_core -p "test*.py" -v`
- X workspace tests (`SSOT-DEC-001`): `python3 -B -m unittest discover -s "X-Bookmarks Import/skills/governance-autoresearch/scripts" -p "test*.py" -v` and `python3 -B -m unittest discover -s "X-Bookmarks Import/skills/x-research/scripts" -p "test*.py" -v`
- Vendored (from `.governance/`): add `--repo-root ..`; packaged-folder enforcement reads Python roots, root launchers, and exceptions from the pack's and the host's `docs/project/architecture/architecture.md`.
- Changed `SKILL.md`: `python3 -B "<resolved-skill-creator>/scripts/quick_validate.py" "<changed-skill-folder>"` (format only).

## Programmatic API

`scripts.check_governance_core` is the only supported boundary (`__all__`: `run_checks`, `resolve_documents`, `main`); it is read-only, uses one cached bounded inventory, and runs bounded `git ls-files -z` only for tracked-state rules.

- `run_checks(request)`: optional `repo_root`, `governance_root`, `mode` (`full`, `docs`, `project_docs`), and `fail_on_safety_warnings`; returns `api_version`, `status` (`PASSED`, `FAILED`, or `FAILED_VALIDATION`), ordered check records, reconciled `planned`/`eligible`/`executed`/`skipped`/`failed` IDs, `errors`, and `warnings`.
- `resolve_documents(request)`: `AGENTS.md`, `Orchestration.md`, then the depth-first Markdown leaves reachable from `docs/agents/agents_index.md`; invalid, escaped, aliased, missing, cyclic, or duplicate topology fails with an empty list.
- New request fields, modes, check IDs, or output fields are a public-contract change with regression coverage.
