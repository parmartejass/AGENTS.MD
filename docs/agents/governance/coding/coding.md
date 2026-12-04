---
doc_type: policy
ssot_owner: docs/agents/governance/coding/coding.md
update_trigger: coding design authority, module boundary, native package mechanics, structural minimality, workflow registry, or coding-principles review obligations change
---

# Coding

Jurisdiction: implementation-code owner selection, SSOT mechanics, packaged-folder code mechanics, orchestration boundaries, dependency direction, structural minimality, adapters, runtime paths, comments, the workflow registry, post-diff purification, and coding witnesses.

## Jurisdiction mechanics

Applies whenever code is planned, added, reviewed, refactored, or wired across authority boundaries; config payloads, fixtures, schemas, and generated artifacts are packaged folders only when they own runtime behavior. Before non-trivial work, build a `jurisdiction_map` (fact, state, effect, lifecycle, output, or witness -> owner -> public contract), a `drift_ledger` (duplicate, stale, shadow, patch, compatibility, fallback, test-only, checker-specific, or wrong-owner surfaces), the `source_level_fix_point` (owner contract, schema, config, validator, registry, or entrypoint to strengthen), a `deletion_reroute_plan`, and a `witness_plan` (owner semantics, no stale references, no duplicate jurisdiction).

- Preserving drift through wrappers, compatibility branches, local predicates, test-only allowances, checker patches, duplicated constants, fallback paths, or caller-owned rule copies is prohibited; code compensating for a weak owner contract is deleted or replaced through the owner.
- Behavior changes update the owner's contract, registry, schema, config, validator, or entrypoint first; consumers never privately infer membership, routing, alternatives, ordering, predicates, allowed paths, or lifecycle. A missing or conflicting owner stops work.
- Capability modules accept validated plain-data intent and report the full work universe: planned, eligible, executed, skipped, failed, and reasons.
- A feature authority (policy, settings intent, required or optional semantics, success meaning) stays separate from a reusable mechanics authority when mechanics change or test independently; mechanics take plain-data instructions and return operation evidence, and a mechanics owner that changes with one feature's settings is a wrong-owner defect. Lifecycle, finalization, cleanup, and operation evidence forming one invariant stay in one stateful authority.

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
| Python | regular package (directory with `__init__.py`) | `__init__.py`; members in `__all__` | `_`-prefixed modules and names; `test*` modules are test internals | `__main__.py`, run as `python -m <package>` from the import root | governance-core folder-architecture check: entry presence, source-root containment, `__all__` declared once, complete and bound, module naming, thin launcher, no cross-package deep imports; member privacy and import direction stay manual review |

- A language absent from the table records its mechanism, entrypoint, privacy convention, launcher, and witness in the project architecture record before use, then adds a row here.
- A declared source root is a code-free directory below its import base holding only packaged folders, declared by the architecture record. A root launcher (code in a repository root outside every source root) only delegates to one package's public entry and needs a `<!-- governance-core-root-launcher: <file> -->` declaration beside the user decision and re-evaluation trigger; the check warns on each.
- Deep imports of another folder's private modules and child-to-sibling or child-to-parent imports are prohibited; outside callers use public members. Public contracts take and return plain data; live handles stay behind their boundary; entrypoints and launchers stay thin, import-safe, and orchestration-only.

## Orchestration and dependency direction

- Orchestration orders owner steps, passes plain data, enforces the state machine, records transitions and outcomes, and runs bounded cleanup; rules, predicates, defaults, backend selection, lifecycle, retry, and thread, COM, or subprocess safety come from their owners, and after failure it emits the terminal outcome and stops the branch.
- Config, constants, schema, and data shapes are leaves; workflows compose authorities; UI calls workflows and, like CLI and prompts, supplies intent only. Composition never transfers ownership; graphs stay acyclic. `shared/` holds only owner-neutral pure shapes, protocols, or utilities.
- Consumers use explicit injection. Extensible capabilities expose bounded discovery or registered handlers on the owning contract with recorded scope, ordering, validation, termination, cost, invalidation, and explicit unsupported outcomes; hardcoded open-world lists, service location, and eval wiring are prohibited.

## Structural minimality

code_decomposition_review_lines: 400

- That operative declaration is the sole code-size review value (fenced, indented, or quoted examples supply none); governance-core consumes it without a default, counts `str.splitlines()` records of Python files, and warns above it. Exceeding it triggers this whole doc for the responsibility.
- Choose the smallest authority-correct design; split inside the folder first and promote to a child folder only for independently owned behavior (distinct invariants, lifecycle, side effects, testability, or cadence). LOC reduction is closure evidence only with correctness, validation, outcomes, observability, witnesses, and routing intact.
- Before changing a public entrypoint, record current and proposed contracts, active callers, migration impact, and compatibility witnesses; private internals may change when witnesses prove preserved behavior.

## Adapters, duplicates, and runtime paths

- Adapters record justification, boundary, scope, and review witness; isolate external I/O, subprocess, GUI, COM, network, file, or platform APIs; translate representation only, preserving owner values exactly; report failures without substitutes; and stay private. Adapters choosing fallback, legacy, or substitute paths, duplicating rules, hiding missing owners, or adding a second entrypoint are prohibited, as are repeated same-meaning literals, repeated conditional rules, and copy-paste helpers.
- Runtime chooses one deterministic path from the current contract; unsupported, unavailable, or retired paths end `FAILED` or `SKIPPED + reason`, and history or migration records are never executable authority.
- Cleanup only releases resources, undoes or marks partial writes, records the outcome, and stops; it is bounded, records its own failure (such as `FAILED_CLEANUP`) without masking the original, and never turns failure into success.
- Comments are why-only (invariants, rationale, safety) and point to SSOT symbols.

## Workflow registry and purification

- Systems with more than one workflow entrypoint or jurisdiction, or with COM, database, or network resources, record the authority graph and module boundaries in the architecture project doc or a declared registry exposing workflow IDs, entrypoints, contracts, artifact locations, and rule, config, validation, lifecycle, and outcome owners; every workflow and stage is indexed, entries reference owners without restating rules, and missing, duplicate, or stale routes are registry findings.
- Before closure, review the diff for duplicated literals, predicates, or selectors; owner-bypassing wrappers; fallback or shadow paths; checker-specific semantics; contract drift; orphans; and stale references. Record the owner contract touched, pre- and postconditions, failure modes, invariants with witnesses, removed duplicates, kept adapters, the deletion-test result (deleting one packaged folder breaks only its parent's entrypoint), and README checks run.
