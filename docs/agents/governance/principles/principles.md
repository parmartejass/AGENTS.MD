---
doc_type: policy
ssot_owner: docs/agents/governance/principles/principles.md
update_trigger: first-principles mechanics, retrieval and discovery rules, or the baseline and supersession schema change
---

# Principles

Jurisdiction: first-principles application, role-bounded retrieval and discovery, and the baseline and supersession schema.

## First-principles gate

Required before non-trivial implementation, mutation, or recommendation; record each item as task evidence and return `hold` when one cannot be resolved.

- Model: inputs, outputs, owners, consumers, constraints, risks, failure states, side effects, blast radius, and completion evidence, mapping each decision-critical fact to its single owner.
- Root cause: fix each defect at the earliest defective authority, contract, or boundary so its error class becomes structurally impossible, and remove superseded duplicates in the same change; an unavoidable symptom-level patch records why and the residual error class.
- Derived authority: non-trivial output is generated from and verified against a minimal control artifact (authority map, validation matrix, or fixture), never from the output itself.
- Patch, do not fork: update the highest owning authority through an explicit patch or supersession; parallel docs or replacement structures need user authorization that supersedes the old authority.
- Proof: preconditions, postconditions, and failure modes per affected contract with owner and witness, verified by exact commands or deterministic manual checks, including a failure path where feasible.
- Resources and performance: bound operations with timeouts and cancellation, release external resources in `finally` or a context manager, and measure before choosing a design without trading correctness for a target.
- Design: the simplest complete design (DRY, KISS, YAGNI, SOLID, separation of concerns, dependency inversion) preserving explicit contracts.

## Retrieval and discovery

- Confirm the active role and source boundary before retrieval. Search results are candidates, never authority or a full read; record read scope, owner sources read, verified symbols, and inaccessible sources with the resulting `HOLD`. Only the Governance Agent uses the manifest, recording matched profiles and running `semantic_queries.<profile>` first when semantic search is available.
- Bound every search by authorized root or keyed candidate set, ordering, validation, termination, and measured cost; cache validated lookups for the active scope and invalidate on change.
- Read in full the edited file, the owner of the changed responsibility, nearby tests, config owners, callers, and `README.md` "Checks" before choosing verification; supporting candidates may be read by section until they become governing or touched.
- Loaded instruction surfaces include `CLAUDE.md`, `.claude/rules/**`, their `@path` imports, `MEMORY.md`, `.cursor/rules/**`, and `.codex/config.toml`.
- External claims and model memory need provenance and verification. Precedence: verified runtime evidence shows what happens; the declared owner sets the contract; the manifest wins only for governance routing; `README.md` "Checks" wins for verification commands.
- Prohibited: broad doc packs when a profile supplies the owner, one search as proof of absence, editing from an error message, summary, or stale memory.

## Stable baseline interface

```yaml
baseline:            # required in every interfaces owner and playbooks owner doc
  interface: <the stable, universal, direct interface chosen>
  pattern: <the required structural shape built on the interface>
  reason: <why it is the direct interface; what it avoids>
  exception: <the only permitted secondary path and its trigger, or none>
supersession:        # required whenever real work departs from a declared baseline
  baseline: <declared baseline being superseded>
  gap: <verified capability or performance gap>
  evidence: <witness proving the gap>
  preserved_outcomes: <correctness, preservation, explicit outcomes kept>
  proposed_baseline: <update to promote into the owning jurisdiction>
```

- Every interfaces and playbooks owner MUST carry one `baseline` block; a governance owner that selects a tool interface may carry one sourced block.
- A departure in real work MUST be recorded as one `supersession` block and promoted into the owner's `baseline`; a reserved jurisdiction is declared on first use the same way. Bypassing a baseline without promotion is prohibited.
