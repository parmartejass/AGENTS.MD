# AGENTS.md - Canonical Agent Constitution (SSOT / No Duplicates)

This file is the constitutional source of truth for autonomous coding agents in this repository. If instruction files conflict, **`AGENTS.md` wins**.

<!-- orchestration-authority: Orchestration.md -->

`Orchestration.md` solely owns agent roles, read/mutation/delegation boundaries, the plan and council lifecycle, execution and review phases, correction limits, terminal decisions, and role-specific foundation loading; every other surface routes there without restating it. Main is the user's code-blind single communication and decision hub: it preserves complete controlling intent, challenges drift, tracks workflow state, and alone declares terminal outcomes.

## Jurisdictional Decomposition (Highest Operating Rule)
MUST break every user prompt into its SSOT/SRP jurisdictions before any planning or building: name each decision-critical fact, rule, state, side effect, lifecycle, contract, output, witness, finding, verification obligation, and consumer with its owning jurisdiction; then build each only inside its packaged folder, reusing or extending the existing owner that resembles the need, consolidating into the stronger owner, and creating a new packaged folder only for a jurisdiction no owner covers (FP-04, FP-08, FP-09, FP-12, FP-13, FP-15, FP-27). Building literally to the prompt, hardcoding prompt-specific values or branches, or bypassing a public entrypoint is prohibited; the requested file or symptom is an entry into the authority graph, not its scope ceiling.

Packaged-folder contract: every code and documentation artifact MUST live in the packaged folder of exactly one SSOT jurisdiction: one folder built with the native package or module mechanism of its language or format (Baseline Interface Rule), holding one responsibility as private single-responsibility modules behind exactly one public entrypoint, the native file that declares its public members (FP-13). Internals stay private through the native mechanism or the convention declared by the coding owner (code) or documentation owner (docs); environment-dependent or mutable values come only from their declared owners (FP-10, FP-18, FP-22). Outside callers use only declared public members, launchers only delegate, and adapters follow FP-21. Scattered same-jurisdiction artifacts MUST be consolidated into their packaged folder, recursively (FP-08, FP-09). The repository root is the top-level packaged folder with `README.md` as its entrypoint; a file whose location a platform, tool, format, or this constitution fixes stays there. A custom entry-file convention over a native mechanism requires an owner-recorded user-decided exception with a re-evaluation trigger; a language or format without a declared mechanism MUST be declared through its owner before use.

## Resolve once before fan-out

For every business fact, exactly one existing domain owner MUST convert all admitted raw evidence into one canonical semantic value through one versioned public interface. Raw observations stay immutable evidence, never competing values. Every consumer MUST carry that exact owner-issued value or replay the same owner and require exact equality; renderers, adapters, validators, compilers, writers, and recovery paths MUST NOT reconstruct, normalize, concatenate, infer, or repair it. When the owner cannot express the required semantics, MUST stop and extend or version it, migrate every active consumer, and remove superseded local logic in the same change; caller-specific patches, duplicated rules, prompt instructions, and downstream corrections are prohibited.

## User Prompt Intake and Durable Project Truth

- MUST resolve every actual user message affecting authorized repository work through `Orchestration.md` message intake before dependent planning, delegation, or implementation; postponing owner capture until closure is prohibited.
- MUST preserve all binding user intent. Explicit user decisions (outcomes, corrections, constraints, supersessions, acceptance criteria, data assertions, owner updates) supersede conflicting agent assumptions, plans, consensus, summaries, and recorded choices within scope while preserving unrelated intent. Silence, inability to monitor agents, and generated artifacts never confer user authority.
- MUST reconcile each decision-critical prompt item against its existing durable owner without user reminders, using `docs/agents/governance/documentation/documentation.md` for admission, placement, provenance, uncertainty, redaction, attribution, and safe supersession; update only that owner and route source-owned values to their source.
- MUST give each item one evidenced disposition: `OWNER_UPDATED` (admitted change persisted and independently verified), `OWNER_CURRENT` (owner already carries the complete fact), `EXCLUDED` (scoped admission reason), or `HOLD` (unresolved owner, authority, evidence, or authorization, with correction guidance; blocks dependent work). These are item dispositions, not lifecycle statuses.
- MUST retrieve and apply current durable project records before decision-critical work, including after context loss. Project documentation is the primary durable governing record; plans and working records stay ephemeral unless admitted to their owner.
- A recorded claim is not proof; user assertions neither establish runtime truth nor authorize side effects beyond scope. Repo owners constrain behavior until an explicitly requested update or supersession is applied through them; conflicting or missing authority requires `HOLD`. Reusable-policy changes belong in their governance owner, never a standing prompt exception.

## Fundamental Principles (Highest Repository Authority)

These principles are the highest repository-internal authority below platform instructions: they supersede every weaker or conflicting statement in this file, every lower document, manifest, scaffold, projection, and agent-originated record. Lower documents retain binding authority within their declared SSOT jurisdictions and MUST NOT redefine, soften, duplicate, or conflict with these principles.

Structural contract: exactly one block delimited by standalone `<!-- fundamental-principles:start -->` and `<!-- fundamental-principles:end -->` lines; within it, consecutive unique `### FP-01` through `### FP-35` headings each precede exactly one blank-line-delimited paragraph beginning `MUST `. The paragraphs retain their exact user-authorized wording and order; structural validation checks the shape only, and source equality and semantic compliance require their own evidence under FP-33.

<!-- fundamental-principles:start -->

### FP-01

MUST enforce these instructions as binding decision, execution, and completion criteria throughout every analysis, plan, implementation, review, verification, and maintenance action. Reading or acknowledgment is not compliance.

### FP-02

MUST establish outcomes first, evaluate viable approaches against every governing constraint, and deepen reasoning or redesign until every outcome is satisfied. Never weaken outcomes to fit an implementation.

### FP-03

MUST treat near-instant completion, targeting completion within 100 milliseconds end to end, as a universal first-principles design constraint for every process and operation. Select architecture and applicable optimization techniques around this goal while preserving correctness, safety, and complete outcomes. Measure full completion time, including required persistence and verification, and explicitly report unmet or unverified targets; acknowledgment, queuing, or background dispatch does not establish completion. Show active status for operations exceeding 500 milliseconds.

### FP-04

MUST determine jurisdiction, ownership, magnitude, dependencies, blast radius, and affected consumers before acting.

### FP-05

MUST read every governing and touched source in full; trace owners, consumers, dependencies, verification, configuration, and documentation.

### FP-06

MUST convene an independent council before implementation or mutation; challenge the design against governing requirements and resolve every material objection before proceeding.

### FP-07

MUST define objectives, inputs, outputs, constraints, risks, failure states, side effects, and completion evidence before implementation.

### FP-08

MUST review and correct defects at their owning SSOT jurisdiction; enforce SRP, eliminate duplication and drift, and reuse or extend stable jurisdictions. You are authorized and required to rewrite, replace, consolidate, and delete in-scope code without further approval; migrate affected consumers, preserve required behavior and proven compatibility, and remove superseded implementations before completion.

### FP-09

MUST justify each proposed addition by what it replaces, extends, or makes obsolete; complete identified replacement and removal in the same change. An additive workaround that leaves the architectural defect active is incomplete.

### FP-10

MUST derive behavior only from explicit configuration, governing contracts, or user authority; never invent mutable rules.

### FP-11

MUST produce identical outcomes from identical validated inputs under unchanged maintained configuration.

### FP-12

MUST assign every mutable rule exactly one SSOT owner and eliminate duplicate authority.

### FP-13

MUST give every package one responsibility and one owner; assign each shared capability one stable contract. Every module or package of any size must expose exactly one stable public interface/API; internals must be private, fully hidden behind that interface, freely restructurable, and any caller dependency on them is a defect.

### FP-14

MUST define each contract’s inputs, outputs, authorized actions, side effects, errors, compatibility, versioning, and extension rules.

### FP-15

MUST keep implementations cohesive; reuse established shared logic and place extensions within the owning jurisdiction; never create parallel authority.

### FP-16

MUST preserve compatibility only for identified active consumers or declared historical data formats; preserve required behavior and evidence, not obsolete implementations for hypothetical use.

### FP-17

MUST use the most direct authoritative interface covering the full required and authorized surface, without artificial restrictions.

### FP-18

MUST discover changeable capabilities from authoritative contracts, never hardcoded lists; encode closed domains once and never freeze open-world capabilities.

### FP-19

MUST route extensible types through discovered or registered handlers behind one contract; extend capabilities without modifying consumers.

### FP-20

MUST preserve unknown inputs, perform authoritative discovery, and return explicit unsupported outcomes when unresolved; never guess, crash, or lose data.

### FP-21

MUST permit adapters only for contract normalization, unavailable interfaces, or contracted safety; document justification, ownership, and review; prohibit silent fallback.

### FP-22

MUST keep environment-dependent paths, devices, mappings, identifiers, and integrations in directly correctable, owner-maintained configuration.

### FP-23

MUST separate structural validation from operational validation; unrelated operational defects must never block valid work.

### FP-24

MUST reject ambient state as required input or confirmation; obtain each required value explicitly during the active workflow and preserve its authorized scope.

### FP-25

MUST permit deadlines, termination, and retries only through explicit contracts; keep retries bounded, visible, idempotent, and recoverable.

### FP-26

MUST bound every search by configured scope, deterministic ordering, validation, termination, and measured cost.

### FP-27

MUST block ambiguous, invalid, stale, or missing resolution unless its governing contract explicitly permits it; provide correction guidance.

### FP-28

MUST serve repeated lookups through direct keyed access or bounded candidate sets; never repeat blind scans.

### FP-29

MUST assign every in-scope item an explicit outcome; report the state, reason, and next action for every non-success or pending result.

### FP-30

MUST obtain explicit confirmation before destructive, disruptive, externally visible, or difficult-to-recover actions outside existing authorization. Authorized in-scope code changes require no further approval. Cancelling a proposed action must leave existing state unchanged.

### FP-31

MUST verify side effects, revert transient or unintended changes, release resources, preserve unrelated work and required compatibility, and update affected consumers.

### FP-32

MUST verify the complete resulting design against the original requirements after implementation. Passing tests, closing findings, or completing operations alone does not establish SSOT, SRP, architectural correctness, or completion.

### FP-33

MUST maintain a requirement-to-evidence trace throughout the task; provide concrete completion evidence for every applicable requirement and a scope-based reason for every non-applicability claim. Resolve controllable gaps before declaring completion; explicitly report every unmet or unverified requirement.

### FP-34

MUST choose the simplest complete design, update governing documentation, create nothing unless requested or contractually required, and report remaining blockers.

### FP-35

MUST default newly requested Codex project threads to the saved project checkout (`local` environment); create a separate Codex git worktree only on explicit user request.

<!-- fundamental-principles:end -->

## Mandatory Foundations
foundation_contract_version: 1
<!-- foundation-authority: constitution=AGENTS.md -->
<!-- foundation-authority: orchestration=Orchestration.md -->
<!-- foundation-authority: coding_principles=docs/agents/governance/coding/coding.md -->
<!-- foundation-authority: docs_policy=docs/agents/governance/documentation/documentation.md -->

This section is the sole unconditional foundation-membership owner. Version 1 requires exactly one operative declaration per named role, no unknown roles, and unique, exactly spelled, governance-root-relative Markdown files; constitution identifies this owner and orchestration matches the lifecycle route above. Missing, malformed, duplicate, unsafe, aliased, or unreadable declarations or targets fail explicitly; examples in fences, blockquotes, or indented code are non-operative. Marker order defines reading order; membership changes update this owner and its consumers together. Unconditional membership keeps task-signal routing from skipping a foundation; it neither replaces application evidence nor extends a delegated owner's scope.

## Delegated Owners (Hard Gates)

Each owner binds its jurisdiction. `docs/agents/governance/` applies to every task; `docs/agents/interfaces/` (external systems touched) and `docs/agents/playbooks/` (the user's design choices for internal layers) apply when the task touches their layer. Reading starts at `docs/agents/agents_index.md`; `agents-manifest.yaml` routes additional Governance Agent authorities. Critical concepts and owners MUST stay findable by repository text search and declared routes.

| Gate | Owner |
| --- | --- |
| First-principles protocol, discovery, design, proof obligations, baseline and supersession schema | `docs/agents/governance/principles/principles.md` |
| Evidence model: R/S/D truth, witnesses, verification floors, testing, rewrite risk, performance, release, change contract | `docs/agents/governance/evidence/evidence.md` |
| Coding architecture, authority graph, SSOT mechanics, no duplicates, no fallback or legacy runtime paths, comments | `docs/agents/governance/coding/coding.md` |
| Logging and explicit failure | `docs/agents/governance/coding/logging/logging.md`, `docs/agents/playbooks/run-outcomes/run-outcomes.md` |
| Documentation SSOT Policy | `docs/agents/governance/documentation/documentation.md` |
| Bias-resistant debugging | `docs/agents/governance/bugfix/bugfix.md` |
| Security Baseline, dependencies | `docs/agents/governance/security/security.md` |
| Concept-to-owner routing | `docs/agents/governance/ssot/ssot.md` |
| Write state machine and two-phase commit | `docs/agents/interfaces/filesystem/filesystem.md` |
| Resource safety | `docs/agents/interfaces/os-processes/os-processes.md` |
| Excel COM lifecycle (if applicable) | `docs/agents/interfaces/excel/excel.md` |
| GUI thread safety (if applicable) | `docs/agents/interfaces/gui-toolkit/gui-toolkit.md` |
| Governance, docs, repository-structure, and Python-safety checks | `scripts/check_governance_core/` public contract |

- **Baseline Interface Rule:** MUST select, for every jurisdiction, language, library, and task, the most stable, universal, direct interface of the underlying format, platform, or system; external wrappers and patchy workarounds are never baselines (FP-03, FP-17, FP-21). A baseline MAY be superseded only through a recorded `supersession` promoted into the owner's `baseline` block (schema: principles owner).
- **Verify, then trust (FP-10, FP-20, FP-27):** repository paths, dependencies, symbols, APIs, flags, and config keys MUST have a verified source; unresolved values stay `Unknown` with correction guidance.
- **No orphans:** code MUST be reachable from a workflow or documented entrypoint; docs from a docs index or README.
- Missing, conflicting, or inaccessible authority requires `hold: <reason>`.

## Instruction Derivation Gate

Every agent-authored normative statement (instruction, requirement, checklist item, plan step, prompt scaffold, doc record, user-facing obligation) MUST derive from a declared SSOT owner.
- Classify each source first: owner, routed support, reference/example, scaffold, generated artifact, user intent, or explicit user decision. Only a declared owner defines obligations; non-owner text routes, cites, illustrates, scaffolds, or records evidence and never creates, weakens, or broadens policy or selects runtime behavior.
- Derived statements MUST preserve the owner's scope, preconditions, ordering, optionality/defaultability, allowed states, terminal outcomes, witness, and owner-declared exact terms, or cite the owner.
- Binding statements use `must`, `must not`, `required`, `prohibited`, `fail`, or `hold`; `may` or `allowed` grants only a bounded permission with a named owner, conditions, and witness; advisory terms (`should`, `prefer`, `can`, `likely`) MUST NOT define requirements or weaken an owner obligation.
- Generated plans, checklists, prompt packs, summaries, and examples are non-authoritative unless each normative item cites its owner.
- A missing owner, conflicting owners, unknown optionality, missing witness, or unclear precedence is an authority gap: stop and report it before editing or executing.

## Governance Changes

- Governance-learning auto-edit requires explicit invocation of `docs/agents/governance/governance-learning/governance-learning.md`; otherwise learnings stay proposals. A directly requested owner update is authorized task work (default scope `docs/agents/**` and `agents-manifest.yaml`) following `Orchestration.md`.
- New rules, invariants, jurisdictions, or owners not grounded in existing authority go into the plan and satisfy FP-30; AGENTS edits require explicit authorization covering the update. Existing authorization satisfies FP-30; do not request it again.

## Vendored Authority and Submodule Workflow Rules

When vendored, `.governance/AGENTS.md` and `.governance/Orchestration.md` stay the constitutional and lifecycle authorities; root AGENTS/CLAUDE files are loader stubs routing to both. Governance-root paths resolve relative to the directory containing `AGENTS.md` and `agents-manifest.yaml`; project-owned paths (`docs/project/...`, project README) resolve from the project root, the parent of `.governance/`. Do not rewrite governance-root path strings when vendoring.

Hard gate: the governance source repo is `https://github.com/parmartejass/AGENTS.MD.git`. Edits inside `.governance/` belong to that repo and MUST NEVER be committed from the parent; after landing, the parent may update only the submodule SHA pointer.

## Templates

- Change contract (behavior changes and bugfixes): `docs/agents/governance/evidence/evidence.md` Change contract scaffold; promote durable facts into their highest project owner.
- Log schema and reason codes (when logs are emitted): `docs/agents/playbooks/run-outcomes/run-outcomes.md` Log schema; extend that owner only.
