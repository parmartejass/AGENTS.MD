---
doc_type: policy
ssot_owner: docs/agents/governance/principles/principles.md
update_trigger: first-principles mechanics, retrieval and discovery rules, or the baseline and supersession schema change
---

# Principles

Jurisdiction: first-principles application, role-bounded retrieval and discovery, and the baseline and supersession schema.

## First-principles gate

Required before non-trivial implementation, mutation, or recommendation; each item MUST be recorded as task evidence, and an unresolvable item returns `hold`.

- Model: inputs, outputs, owners, consumers, constraints, risks, failure states, side effects, blast radius, and completion evidence, mapping each decision-critical fact to its single owner.
- Root cause: each defect MUST be fixed at the earliest defective authority, contract, or boundary so its error class becomes structurally impossible, removing superseded duplicates in the same change; creating a second owner for an owned rule is prohibited, and an unavoidable symptom-level patch records why and the residual error class.
- Derived authority: non-trivial output MUST be generated from and verified against a minimal control artifact (authority map, validation matrix, or fixture); treating the output itself as the authority is prohibited.
- Patch, do not fork: changes MUST update the highest owning authority through an explicit patch or supersession; parallel docs or replacement structures require user authorization that supersedes the old authority.
- Proof: preconditions, postconditions, and the failure modes the change must cover MUST be recorded per affected contract with owner and witness, verified by exact commands or deterministic manual checks, including a failure path where feasible.
- Resources and performance: operations MUST be bounded with timeouts and cancellation, external resources released in `finally` or a context manager, and designs measured before selection; weakening correctness, safety, or completeness to reach a target is prohibited.
- Design: required is the simplest complete design (DRY, KISS, YAGNI, SOLID, separation of concerns, dependency inversion) preserving explicit contracts.

## Retrieval and discovery

- The active role and source boundary MUST be confirmed before retrieval; retrieval never expands a role's permissions or defines lifecycle behavior, and role-separated agents MUST collectively cover required sources. Search results are candidates verified against their owner and consumers, never authority or a full read; each role MUST record, concisely for its parent, read scope, owner sources read, verified symbols, and inaccessible sources with the resulting `HOLD`, reporting the actual witness rather than generic search recipes. Only the Governance Agent uses the manifest, which alone holds detection lists, recording routing mode, matched profiles, and routed authorities read, and running `semantic_queries.<profile>` first when semantic search is available.
- Every search MUST be bounded by authorized root or keyed candidate set, ordering, validation, termination, and measured cost; cache validated lookups for the active scope and invalidate on change.
- Agents MUST read in full the edited file, the owner of the changed responsibility, nearby tests, config owners, callers, and `README.md` "Checks" before choosing verification, and verify that each decision-critical symbol, path, or config key still exists; supporting candidates may be read by section until they become governing or touched.
- Loaded instruction surfaces include `CLAUDE.md`, `.claude/rules/**`, their `@path` imports, `MEMORY.md`, `.cursor/rules/**`, and `.codex/config.toml`.
- External claims, model memory, and routed context MUST carry provenance and be verified against their fact owner before being presented as runtime truth; routed non-owner documents never outrank live code or config. Precedence: verified runtime evidence shows what happens; the declared owner sets the contract; the manifest wins only for governance routing; `README.md` "Checks" wins for verification commands.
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
- A departure in real work MUST be recorded as one `supersession` block and promoted into the owner's `baseline`; a reserved jurisdiction is declared on first use the same way, and creating its folder in advance is prohibited. Bypassing a baseline without promotion is prohibited.
