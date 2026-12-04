---
doc_type: policy
ssot_owner: docs/agents/governance/coding/coding.md
update_trigger: coding design authority, module boundary, native package mechanics, structural minimality, workflow registry, or coding-principles review obligations change
---

# Coding

Jurisdiction: implementation-code owner selection, SSOT jurisdiction mechanics, packaged-folder code mechanics, orchestration boundaries, dependency direction, structural minimality, adapters, runtime-path rules, comments, the workflow registry view, post-diff purification, and coding witnesses.

## Scope and jurisdiction mechanics

Applies whenever implementation code is planned, added, reviewed, refactored, or wired across authority boundaries. Config payloads, fixtures, schemas, and generated artifacts are not packaged folders unless they own runtime behavior. Before non-trivial code work, build:

- `jurisdiction_map`: decision-critical fact, state, effect, lifecycle, output, or witness -> owner -> public contract;
- `drift_ledger`: duplicate, stale, shadow, patch, compatibility, fallback, test-only, checker-specific, or wrong-owner surfaces;
- `source_level_fix_point`: the owner contract, schema, config, validator, registry, or entrypoint to strengthen;
- `deletion_reroute_plan`: non-owner code, docs, tests, or checker logic to delete or reroute;
- `witness_plan`: checks proving owner semantics, no stale references, and no duplicate jurisdiction.

Rules:

- Preserving drift with wrappers, compatibility branches, local predicates, test-only allowances, checker patches, duplicated constants, fallback paths, or caller-owned copies of owner rules is prohibited; code that only compensates for a weak owner contract is deleted or replaced through the owner.
- Behavior changes update the owner's contract, registry, schema, config, validator, or entrypoint first; consumers never privately infer membership, routing, alternatives, ordering, predicates, allowed paths, or lifecycle.
- Capability modules accept validated plain-data intent and report the full work universe: planned, eligible, executed, skipped, failed, and reasons.
- Split a feature into its feature authority (policy, settings intent, required or optional semantics, success meaning) and a reusable mechanics authority when mechanics can be reused, tested, or changed independently. Mechanics take mechanics-shaped plain-data instructions and return operation evidence without caller-feature policy; a mechanics owner that changes with one feature's settings is a wrong-owner defect.
- Lifecycle, finalization, cleanup, and operation evidence forming one invariant stay inside one stateful authority.
- Before code changes, identify the behavior to preserve, each responsibility's owner and public contract, consumed config, schema, logging, and path owners, affected invariants and witnesses, and logic to remove. A missing or conflicting owner stops work; patching around it is prohibited.

## Packaged-folder code mechanics

The constitutional packaged-folder contract owns the rule; this section owns its code mechanics.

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

- A language absent from the table records its mechanism, entrypoint, privacy convention, launcher, source, and witness in the project architecture record before use; adopting it here adds a row.
- A declared source root is a code-free directory directly below its import base holding only packaged folders, declared by the project architecture record.
- A root launcher (a code file in a repository root outside every source root) only delegates to one package's public entry and is allowed only when the architecture record declares it with `<!-- governance-core-root-launcher: <file> -->` beside the user decision and re-evaluation trigger; the check reports each as a warning.
- Deep imports of another folder's private modules and child-to-sibling or child-to-parent imports are prohibited; a package's own tests are internals, every outside caller uses public members.
- Public contracts accept and return plain data; live handles stay behind the owning boundary. Entrypoints and launchers stay thin, import-safe, and orchestration-only.

## Orchestration and dependency direction

- Orchestration orders authoritative steps, passes plain data, enforces the state machine, records transitions and outcomes, and invokes bounded cleanup. Business rules, predicates, defaults, backend selection, lifecycle, retry, and thread, COM, or subprocess safety come from their owners; each decision-critical branch calls a named owner rule and records the path. After failure it emits the terminal outcome and stops the branch.
- Config, constants, schema, and data shapes are leaves; workflows compose authorities; UI calls workflows. UI, CLI, prompts, and checkboxes supply intent only. Composition never transfers ownership, and graphs stay acyclic.
- `shared/` holds only owner-neutral pure shapes, protocols, or utilities; feature policy, mechanics, config interpretation, predicates, lifecycle, and outcome meanings belong elsewhere.
- Consumers use explicit parameter or constructor injection. Extensible capabilities expose bounded discovery or registered handlers on the owning composition contract with recorded scope, ordering, validation, termination, cost, invalidation, and explicit unsupported outcomes; hardcoded open-world lists, service location, and eval wiring are prohibited.

## Structural minimality

code_decomposition_review_lines: 400

- That operative declaration is the sole code-size review value (a positive integer; fenced, indented, or quoted examples supply none). Governance-core consumes it without a default, counts `str.splitlines()` records of Python files, and warns above it.
- Default to the smallest authority-correct design using existing owner contracts. Split inside the same folder first and promote to a child folder only when behavior becomes independently owned; boundary signals are distinct invariants, lifecycle, I/O or side effects, independent testability, or separate update cadence.
- A file exceeding the value triggers this whole doc for the affected responsibility. LOC reduction counts as closure evidence only when correctness, validation, outcomes, observability, witnesses, and routing remain intact.
- Before changing a public entrypoint, record current and proposed contracts (inputs, outputs, actions, side effects, errors, compatibility, versioning, extension), active callers, migration impact, and compatibility witnesses. Private internals may change within an assignment when witnesses prove preserved behavior.

## Adapters, duplicates, and runtime paths

- Valid adapters record justification, boundary, scope, and review witness; isolate external I/O, subprocess, GUI, COM, network, file, or platform APIs; translate representation only, preserving owner-issued values exactly; report failures without substitute behavior; and stay private unless they are the declared entrypoint.
- Prohibited: adapters that pick fallback, legacy, or substitute paths, duplicate defaults or rules, hide missing owners, add a second public entrypoint, or make cleanup run alternate logic; repeated same-meaning literals, repeated conditional rules, and copy-paste helper variants.
- Runtime code chooses one deterministic path from the current contract. Unsupported, unavailable, or retired paths produce terminal `FAILED` or `SKIPPED + reason`, never substitute execution; history and migration records are never executable authority.
- Cleanup after failure only releases resources, undoes or marks partial writes, records the outcome, and stops; it is bounded, records its own failure (for example `FAILED_CLEANUP`) without masking the original, and never converts failure into success. Defaults and JSON repair belong to the config playbook.
- Comments are why-only (invariants, rationale, safety) and point to SSOT symbols; restating logic or constants is prohibited.

## Workflow registry and authority graph

- Non-trivial systems (more than one workflow entrypoint or jurisdiction, or external resources such as COM, database, or network) record the authority graph and module boundaries in the architecture project doc or the declared workflow registry, citing any adopted authority-decision ID.
- The registry exposes workflow IDs, public entrypoints, input and output contracts, artifact locations, and rule, config, validation, lifecycle, and outcome owners. Every declared workflow and selectable stage is indexed; missing, duplicate, or stale routes are findings against the registry owner. Entries reference contract owners and never restate defaults, predicates, or rules.

## Purification and witnesses

After implementation and before closure, review the diff for duplicated literals, predicates, or selectors; owner-bypassing wrappers; fallback or shadow paths; checker-specific semantics; unauthorized contract drift; orphan code or docs; and stale references. Record: the owner and public contract touched and whether it changed; preconditions, postconditions, and failure modes; invariants with witnesses; the feature/mechanics composition witness when in scope; duplicate or fallback logic removed; adapters kept; the deletion-test result (deleting one packaged folder breaks only its parent's entrypoint); and README checks run with outcomes.
