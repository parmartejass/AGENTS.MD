---
doc_type: policy
ssot_owner: docs/agents/governance/coding/coding.md
update_trigger: coding design authority, module boundary, native package mechanics, structural minimality, workflow registry, or coding-principles review obligations change
---

# Coding

Jurisdiction: implementation-code ownership, SSOT and packaged-folder mechanics, orchestration boundaries, dependency direction, structural minimality, adapters, runtime paths, comments, the workflow registry, and purification.

## Jurisdiction mechanics

This doc MUST apply whenever implementation code is planned, added, reviewed, refactored, decomposed, purified, or wired across authority boundaries. Before non-trivial code work, agents MUST build a `jurisdiction_map` (fact, state, effect, or witness -> owner -> public contract), a `drift_ledger` (duplicate, stale, shadow, fallback, test-only, or wrong-owner surfaces), the `source_level_fix_point`, a `deletion_reroute_plan`, and a `witness_plan`.

- Preserving drift through wrappers, compatibility branches, local predicates, test-only allowances, checker patches, duplicated constants, fallback paths, or caller-owned rule copies is prohibited; code compensating for a missing, weak, or bypassed owner contract MUST be deleted or replaced through the owner.
- Behavior changes MUST update the owner's contract, registry, schema, config, validator, or entrypoint first; callers, wrappers, tests, docs, and checkers MUST NOT privately infer membership, routing, accepted alternatives, ordering, predicates, allowed paths, or lifecycle. A missing or conflicting owner is `hold`.
- Capability modules MUST accept validated plain-data intent and report the full work universe with reasons.
- Feature authority (policy, settings intent, required or optional semantics, success meaning) MUST stay separate from reusable mechanics that can be reused, tested, or changed independently; mechanics take plain-data instructions and return operation evidence, and a mechanics owner accepting caller-feature policy terms, config keys, defaults, or feature-shaped success meanings is prohibited. A mechanics owner that changes whenever one feature's settings change is a wrong-owner absorption defect; a feature duplicating mechanics bypasses the boundary. Lifecycle, finalization, cleanup, and operation evidence forming one invariant MUST stay in one stateful authority.
- Composing an authority never transfers ownership: a parent decides whether to call a child from a validated plan but MUST NOT inspect, duplicate, or reimplement the child's private logic.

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

- A language absent from the table MUST record its mechanism, entrypoint, privacy convention, launcher, and witness in the project architecture record before use, then adds a row here.
- A declared source root is a code-free directory below its import base holding only packaged folders; config payloads, fixtures, schemas, and generated artifacts MUST NOT become packaged folders unless they own runtime behavior. A root launcher (code in a repository root outside every source root) MUST only delegate to one package's public entry and requires a `<!-- governance-core-root-launcher: <file> -->` declaration beside the user decision and re-evaluation trigger; the check warns on each.
- Deep imports of another folder's private modules and child-to-sibling or child-to-parent imports are prohibited. Public contracts MUST take and return plain data; live handles stay behind their boundary; entrypoints and launchers MUST stay thin, import-safe, and orchestration-only, and a script owning runtime selection or validation exposes it through its owner contract, not a launcher.

## Orchestration and dependency direction

- Orchestration MUST only order owner steps, pass plain data, enforce the state machine, record outcomes, and run bounded cleanup; rules, defaults, backend selection, lifecycle, retry, and thread, COM, or subprocess safety come from their owners, every decision-critical branch calls a named owner contract and records the selected path before execution, and after failure it emits the terminal outcome and stops the branch.
- Config, constants, and data shapes are leaves; workflows compose authorities through parent public entrypoints only; UI, CLI, prompts, and checkboxes supply intent only and MUST NOT own rules, branching, constants, config meaning, or eligibility; dependency graphs across authorities MUST stay acyclic; `shared/` may hold only owner-neutral pure utilities whose semantics route to a declared owner.
- Consumers MUST use explicit parameter or constructor injection. Extensible capabilities expose bounded discovery or registered handlers on the owning contract with explicit unsupported outcomes; hardcoded open-world lists, service location, and eval wiring are prohibited.

## Structural minimality

code_decomposition_review_lines: 400

- That operative declaration is the sole code-size review value (fenced, indented, or quoted examples supply none); governance-core consumes it without a default, counts `str.splitlines()` records of Python files, and warns above it, triggering this whole doc for the responsibility.
- The default path MUST be the smallest authority-correct design that preserves or strengthens behavior through existing owner contracts. Before adding logic to an entrypoint, check boundary signals (distinct invariants, lifecycle or state, I/O or side effects, independent testability, separate update cadence): with any present, split into private files inside the folder first and promote to a child folder only for independently owned behavior; with none, the logic stays. LOC reduction is closure evidence only with correctness, outcomes, observability, witnesses, and routing intact; a remaining LOC increase MUST be justified by required behavior, validation, observability, or clearer boundaries.
- Before changing a public entrypoint, agents MUST record current and proposed contracts, active callers, migration and removal impact, and compatibility witnesses; private internals change freely under witnesses.

## Adapters, duplicates, and runtime paths

- Adapters MUST record justification, boundary, and review witness; isolate external I/O, subprocess, GUI, COM, network, file, or platform APIs; translate representation only, preserving owner values exactly; report failures without substitutes; and stay private. Adapters choosing fallback or substitute paths, duplicating rules, or adding a second entrypoint are prohibited, as are repeated same-meaning literals, conditional rules, and copy-paste helpers.
- Runtime MUST choose one deterministic path: fallback, legacy, compatibility, shadow, downgrade, or substitute branches for the same responsibility are prohibited, performance, cost, convenience, or environment differences MUST NOT select an alternate path, and unsupported, unavailable, or retired paths end `FAILED` or `SKIPPED + reason` without substitute continuation. Docs and history may record legacy behavior as recorded truth only, never as executable authority; compatibility projections and setup targets may exist only as owner-declared non-authoritative records and MUST NOT continue a failed primary workflow.
- Cleanup MUST only release resources, close handles, undo or mark partial writes, record the outcome, and stop, raise, or return; it is bounded, records its own failure (such as `FAILED_CLEANUP`) without masking the original, and MUST NOT run alternate rules, backends, or substitute steps or turn failure into success.
- Comments MUST be why-only (invariants, rationale, safety) and point to SSOT symbols; restating logic or duplicating constants and defaults in comments is prohibited.

## Workflow registry and purification

- Systems with more than one workflow entrypoint, or with COM, database, or network resources, MUST record the authority graph in the architecture project doc or a declared registry exposing workflow IDs, entrypoints, contracts, artifact locations, and rule, config, lifecycle, and outcome owners; entries reference owners without restating rules, and missing, duplicate, or stale routes are findings.
- Before closure, agents MUST review the diff for duplicated literals, owner-bypassing wrappers, fallback paths, contract drift, orphans, and stale references; record removed duplicates, kept adapters, the deletion-test result (deleting one packaged folder breaks only its parent's entrypoint), and README checks run.
