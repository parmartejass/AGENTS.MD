---
doc_type: policy
ssot_owner: docs/agents/governance/coding/coding.md
update_trigger: coding design authority, module boundary, native package mechanics, structural minimality, workflow registry, or coding-principles review obligations change
---

# Coding

Jurisdiction: implementation-code ownership, SSOT and packaged-folder mechanics, orchestration boundaries, dependency direction, structural minimality, adapters, runtime paths, comments, the workflow registry, and purification.

## Jurisdiction mechanics

Before non-trivial code work, build a `jurisdiction_map` (fact, state, effect, or witness -> owner -> public contract), a `drift_ledger` (duplicate, stale, shadow, fallback, test-only, or wrong-owner surfaces), the `source_level_fix_point`, a `deletion_reroute_plan`, and a `witness_plan`.

- Preserving drift through wrappers, compatibility branches, local predicates, test-only allowances, checker patches, duplicated constants, fallback paths, or caller-owned rule copies is prohibited; code compensating for a weak owner contract is replaced through the owner.
- Behavior changes update the owner's contract, registry, schema, config, validator, or entrypoint first; consumers never privately infer membership, routing, ordering, predicates, allowed paths, or lifecycle. A missing or conflicting owner stops work.
- Capability modules accept validated plain-data intent and report the full work universe with reasons.
- Feature authority (policy, settings intent, success meaning) stays separate from reusable mechanics that change or test independently; mechanics take plain-data instructions and return operation evidence. Lifecycle, finalization, cleanup, and operation evidence forming one invariant stay in one stateful authority.

## Packaged-folder code mechanics

```yaml
baseline:
  interface: the language's native package and module system
  pattern: "per language, one row of the table below: the native package mechanism, its public-entry file and member declaration, its private-name convention, its launcher form, and the deterministic witness that enforces them"
  reason: "interpreters, import systems, packaging tools, and test runners resolve the native mechanism directly; a custom entry-file convention is a wrapper that needs import-path manipulation and a private checker rule"
  exception: none
```

| Language | Packaged folder | Public entrypoint and members | Private internals | Launcher | Witness |
| --- | --- | --- | --- | --- | --- |
| Python | regular package (directory with `__init__.py`) | `__init__.py`; members in `__all__` | `_`-prefixed modules and names; `test*` modules are test internals | `__main__.py`, run as `python -m <package>` from the import root | governance-core folder-architecture check (entry, containment, `__all__`, naming, thin launcher, no cross-package deep imports); privacy and import direction stay manual review |

- A language absent from the table records its mechanism, entrypoint, privacy convention, launcher, and witness in the project architecture record before use, then adds a row here.
- A declared source root is a code-free directory below its import base holding only packaged folders. A root launcher (code in a repository root outside every source root) only delegates to one package's public entry and needs a `<!-- governance-core-root-launcher: <file> -->` declaration beside the user decision and re-evaluation trigger; the check warns on each.
- Deep imports of another folder's private modules and child-to-sibling or child-to-parent imports are prohibited. Public contracts take and return plain data; live handles stay behind their boundary; entrypoints and launchers stay thin, import-safe, and orchestration-only.

## Orchestration and dependency direction

- Orchestration orders owner steps, passes plain data, enforces the state machine, records outcomes, and runs bounded cleanup; rules, defaults, backend selection, lifecycle, retry, and thread, COM, or subprocess safety come from their owners, and after failure it emits the terminal outcome and stops the branch.
- Config, constants, and data shapes are leaves; workflows compose authorities; UI, CLI, and prompts supply intent only; graphs stay acyclic; `shared/` holds only owner-neutral pure utilities.
- Consumers use explicit injection. Extensible capabilities expose bounded discovery or registered handlers on the owning contract with explicit unsupported outcomes; hardcoded open-world lists, service location, and eval wiring are prohibited.

## Structural minimality

code_decomposition_review_lines: 400

- That operative declaration is the sole code-size review value (fenced, indented, or quoted examples supply none); governance-core consumes it without a default, counts `str.splitlines()` records of Python files, and warns above it, triggering this whole doc for the responsibility.
- Choose the smallest authority-correct design; split inside the folder first and promote to a child folder only for independently owned behavior. LOC reduction is closure evidence only with correctness, outcomes, observability, witnesses, and routing intact.
- Before changing a public entrypoint, record the contract change, active callers, and compatibility witnesses; private internals change freely under witnesses.

## Adapters, duplicates, and runtime paths

- Adapters record justification, boundary, and review witness; isolate external I/O, subprocess, GUI, COM, network, file, or platform APIs; translate representation only, preserving owner values exactly; report failures without substitutes; and stay private. Adapters choosing fallback or substitute paths, duplicating rules, or adding a second entrypoint are prohibited, as are repeated same-meaning literals, conditional rules, and copy-paste helpers.
- Runtime chooses one deterministic path; unsupported or retired paths end `FAILED` or `SKIPPED + reason`.
- Cleanup only releases resources, undoes or marks partial writes, records the outcome, and stops; it is bounded, records its own failure (such as `FAILED_CLEANUP`) without masking the original, and never turns failure into success.
- Comments are why-only (invariants, rationale, safety) and point to SSOT symbols.

## Workflow registry and purification

- Systems with more than one workflow entrypoint, or with COM, database, or network resources, record the authority graph in the architecture project doc or a declared registry exposing workflow IDs, entrypoints, contracts, artifact locations, and rule, config, lifecycle, and outcome owners; entries reference owners without restating rules, and missing, duplicate, or stale routes are findings.
- Before closure, review the diff for duplicated literals, owner-bypassing wrappers, fallback paths, contract drift, orphans, and stale references; record removed duplicates, kept adapters, the deletion-test result (deleting one packaged folder breaks only its parent's entrypoint), and README checks run.
