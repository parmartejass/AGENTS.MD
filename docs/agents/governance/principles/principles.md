---
doc_type: policy
ssot_owner: docs/agents/governance/principles/principles.md
update_trigger: first-principles mechanics, retrieval and discovery rules, or the baseline and supersession schema change
---

# Principles

Jurisdiction: first-principles application before and during non-trivial work, role-bounded retrieval and discovery, and the baseline and supersession record schema.

## First-principles gate

Required before any non-trivial implementation, mutation, or recommendation; record each item as task evidence and return `hold` when one cannot be resolved.

- Model and scope: inputs, outputs, boundaries, owners, consumers, constraints, risks, failure states, side effects, magnitude, dependencies, blast radius, and completion evidence.
- SSOT map: each decision-critical fact, state, side effect, and witness against its owner and the public contract it is consumed through; a second owner for an owned rule is prohibited.
- Root cause: trace each defect to the earliest defective authority, contract, or boundary and fix it there so the error class becomes structurally impossible; findings mapping to one invariant are one defect; remove superseded duplicates in the same change. When a symptom-level patch is unavoidable, record why and the residual error class.
- Derived task authority: non-trivial output is generated from and verified against a minimal control artifact (authority map, source map, extraction ledger, validation matrix, patch plan, or test fixture), never from the output itself.
- Patch, do not fork: update the highest owning authority through an explicit patch or supersession; parallel docs, framework versions, or replacement structures are prohibited unless the user authorizes a new authority and supersedes the old one.
- Proof obligations: preconditions, postconditions, and failure modes per affected contract, each naming its owner and witness; exact commands or deterministic manual checks, with at least one failure-path check where feasible.
- Resources and performance: record timeouts and cancellation for bounded operations; release external resources in `finally` or a context manager and record the handle or PID cleanup; measure before choosing a design and never trade correctness, safety, or completeness for a target.
- Design: DRY, KISS, YAGNI, separation of concerns, Law of Demeter, SOLID, and dependency inversion at every module boundary; the simplest complete design preserving explicit contracts.

## Retrieval and discovery

- Confirm the active role and source boundary before retrieval. Search results are candidates, never authority, and never satisfy a full-read obligation; verify the owning authority, matched manifest profile, edited files, witnessing checks, and remaining `UNKNOWN` facts.
- Every source-reading agent records its role and read scope, owner sources read, verified paths or symbols, inaccessible sources with the resulting `HOLD`, and the verification evidence used. The Governance Agent also records matched profiles or fallback and the routed authorities read; when semantic search is available, `semantic_queries.<profile>` runs first if it adds context. Other roles never use the manifest to select sources.
- Bound every search by authorized root or keyed candidate set, ordering, validation, termination, and measured cost; cache validated lookups for the active scope and invalidate on change.
- Read in full the edited file, the current owner of the changed responsibility, nearby tests, config owners, and callers, and `README.md` section "Checks" before choosing verification. Bounded section reads are allowed only for supporting candidates, which are read in full once they become governing or touched.
- Detection lists stay in `agents-manifest.yaml`. Loaded instruction surfaces include `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/**`, their `@path` imports, auto-memory `MEMORY.md`, `.cursor/rules/**`, and `.codex/config.toml`.
- Tickets, chat notes, external claims, cached search, and model memory need provenance and verification against their owner. Precedence: verified runtime evidence shows what happens; the declared code, config, or data owner sets the contract; the manifest wins only for governance-authority routing; `README.md` "Checks" wins for verification commands; binding user intent keeps its authority.
- Prohibited: broad doc packs when a profile supplies the owner, one search as proof of absence, editing from an error message, summary, or stale memory, and treating routed non-owner documents as stronger than live code or config.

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
