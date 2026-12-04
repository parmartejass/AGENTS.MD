# AGENTS.MD (Repo) - Canonical Governance Pack

Reusable, repo-agnostic governance pack for autonomous coding agents.

## Canonical SSOT

- Fundamental Principles, constitution, and conflict precedence: `AGENTS.md` (constitutional owner here; loader stub in consuming repos)
- Agent roles, finite workflow, and foundation loading: `Orchestration.md`
- Governance Agent authority routing: `agents-manifest.yaml`
- Cross-project authority decisions: `docs/agents/governance/ssot/authority-decisions/authority-decisions.md`
- Supporting docs: `docs/agents/agents_index.md` (governance, interfaces, playbooks layers); docs root: `docs/docs_index.md`
- Project docs: `docs/project/project_index.md` (goal, rules, architecture, data-truth, changelog, learning); durable intent: `docs/project/goal/goal.md`
- Repo-owned agent assets: skills `docs/agents/governance/skills/`, settings `docs/agents/governance/settings/`, MCP `docs/agents/governance/mcp/`
- `CLAUDE.md`: required Claude Code loader stub
- Governance-core checks: the `scripts/check_governance_core/` package (public members in `__init__.py`, launcher `__main__.py`); `scripts/` is the declared Python source root and holds packages only
- `X-Bookmarks Import/`: non-owner workspace exception (`SSOT-DEC-001`)

Start with `AGENTS.md` Mandatory Foundations, then follow `Orchestration.md`.

## Use in other repos (submodule)

```powershell
git submodule add -b main https://github.com/parmartejass/AGENTS.MD.git .governance
```

Create both `AGENTS.md` (required) and `CLAUDE.md` (required for Claude Code; `@` lines are Claude Code imports) at the project root:

```md
# <loader title>

@.governance/AGENTS.md
@.governance/Orchestration.md

If `.governance/` is missing or empty, run `git submodule update --init --recursive`.
```

Governance-root declarations resolve inside `.governance/`; project docs stay under the project's own `docs/project/` (do not copy `docs/agents`). Edits to `.governance/` are committed in the pack repo (`AGENTS.md` Submodule Workflow Rules); the parent updates only the pointer:

```powershell
git -C .governance pull --ff-only origin main   # update the pack
git add .governance; if ($?) { git commit -m "Update governance pack" }  # commit the pointer
git clone --recurse-submodules <repo-url>       # clone with the pack
```

Setup commands are examples; repository mutations stay within the authorization resolved through `AGENTS.md` and `Orchestration.md`.

## Checks

Python 3.11+, run from the repository root (the governance root and package import root) with `-B` and `PYTHONDONTWRITEBYTECODE=1`; use `python` when that is the verified executable name.

- Full governance checks (governance, manifest, docs, project docs, repository hygiene, folder architecture, Python safety): `python3 -B -m scripts.check_governance_core`
  - Strict safety mode: `python3 -B -m scripts.check_governance_core --fail-on-safety-warnings`
  - Docs checks only: `python3 -B -m scripts.check_governance_core --only-docs-ssot`
  - Project docs checks only: `python3 -B -m scripts.check_governance_core --only-project-docs`
- Governance-core regression tests: `python3 -B -m unittest discover -s scripts/check_governance_core -p "test*.py" -v`
- X workspace tests (`SSOT-DEC-001`): `python3 -B -m unittest discover -s "X-Bookmarks Import/skills/governance-autoresearch/scripts" -p "test*.py" -v` and `python3 -B -m unittest discover -s "X-Bookmarks Import/skills/x-research/scripts" -p "test*.py" -v`
- Vendored (run from `.governance/`): add `--repo-root ..` to any governance-core command. Packaged-folder enforcement reads Python roots, root launchers, and exceptions from the pack's and the host's `docs/project/architecture/architecture.md`.
- Changed repository `SKILL.md`: run the installed skill-creator format validator, `python3 -B "<resolved-skill-creator>/scripts/quick_validate.py" "<changed-skill-folder>"` (format only, not semantic review).

## Governance-core programmatic API

`scripts.check_governance_core` is the only supported programmatic boundary (`__all__`: `run_checks`, `resolve_documents`, `main`; private modules are not consumer contracts).

- `run_checks(request)` accepts optional `repo_root`, `governance_root`, `mode` (`full`, `docs`, `project_docs`), and `fail_on_safety_warnings`, and returns a plain mapping with `api_version`, terminal `status` (`PASSED`, `FAILED`, or `FAILED_VALIDATION` for invalid input), ordered per-check records, reconciled `planned`/`eligible`/`executed`/`skipped`/`failed` check IDs, `errors`, and `warnings`.
- `resolve_documents(request)` accepts contained roots and returns `AGENTS.md`, `Orchestration.md`, then the depth-first terminal Markdown leaves reachable from `docs/agents/agents_index.md`; invalid, escaped, aliased, missing, cyclic, or duplicate topology fails with an empty list.
- The API is read-only, uses one cached bounded inventory, and runs bounded `git ls-files -z` only for tracked-state rules. New request fields, modes, check IDs, or output fields are a public-contract change with regression coverage.
