---
doc_type: reference
ssot_owner: docs/project/goal/goal.md
update_trigger: project objective, accepted intent, or verification requirements change
---

# Goal

## Boundary
- This file owns stable project purpose, accepted scope, non-goals, and verification intent; architecture, data truth, rules, closure records, and learnings keep their project owners, and reusable policy stays outside this branch.

## Objective
- Maintain a reusable, repo-agnostic governance pack for autonomous coding agents.

## Acceptance criteria
- The single documentation line-limit declaration applies to every repository Markdown file, met by coherent owner decomposition, never minification or exemptions.
- `AGENTS.md` retains the complete user-supplied Fundamental Principles in authorized wording, order, and MUST tone as the highest repository-internal authority; owner-local identifiers give stable routes without a second principles document.
- Every lower owner is audited for derivation, necessity, duplication, and weakened obligations, and keeps its jurisdiction-specific rules, safeguards, mechanics, and verification; pruning removes demonstrated duplication, conflict, or overburden only.
- Constitutional application, binding user intent, user-decision precedence, and automatic durable-record maintenance stay governed by `AGENTS.md` without user reminders; `Orchestration.md` remains the sole lifecycle owner, with no parallel project lifecycle.
- Foundations need one constitutional membership declaration, lifecycle-owned read and application witnesses, unconditional routing, and preserved source isolation; `agents-manifest.yaml` routes governance authorities only.
- The research corpus comes from the governance-core `resolve_documents` contract and router topology; consumers keep one plain-data public API with deterministic ordering and reconciliation behind it.
- Structural validation never claims source equality, semantic compliance, live agent obedience, or uninstrumented timing.
- Project docs keep declared durable facts and owner routes; reusable assets stay under `docs/agents/`; retired runtime projections, tracked root runtime copies, and reference application templates stay retired.

## Durable intent
Each record is an explicit user decision unless marked `agent`; it is requested intent, not a compliance claim; implementation status lives in the changelog and its history; re-evaluate a record when the user revisits it or its owner changes.
- 2026-12-04 (halving): delete about half of the instructions and the codebase without breaking anything, using no subagents and asking no questions ("delete half the insutrctions and codebase with breaking anything,use no subagents,ask no questions"; read as "without breaking"). Landed: CH-20261204-001.
- 2026-10-24 (root launcher): a project may declare a repository-root launcher in its own architecture record as a user-decided packaged-folder exception; the check accepts exactly the declared files and rejects undeclared root Python files ("yes al;"). Landed: CH-20261024-001.
- 2026-10-05 (stability scope): stability work stays within the packaged-folder, SSOT, SRP, and no-hardcoding intent and its enforcement; agent-found gaps in unrelated owners are not implemented, decided, or raised unless asked ("This is overburden avoid"; "the intent is entirely drifted").
- 2026-10-04 (root source; supersedes the M5 record in part): the folder check reads the pack's Python roots from the pack's architecture record at the governance root and a host's roots from the host's record, one record when roots coincide; hosts never re-declare pack roots; no root list or limit is hardcoded ("As.governence so direct folder is know"; "Don't hardcode via limit"). Landed: CH-20261004-001.
- 2026-10-03 (follow-up): fix the agent findings M1-M4 and I1-I6 of the packaged-folder landing in a separate workflow, N-class notes excluded ("Fix M1-M4 + I1-I6"). Landed: CH-20261004-001.
- 2026-10-03 (M5): enforce the packaged-folder check at the project root from the project's own architecture markers ("Enforce at project root"); a vendored host declares its own roots and exceptions, or none without Python. Landed: CH-20261004-001.
- 2026-10-03 (packaged-folder rule): one top-level `AGENTS.md` instruction: every code or doc artifact goes through a stable SSOT/SRP module in an existing or new packaged folder with a stable public entrypoint, by reuse, extension, or new build, never hardcoding; the native-language packaged folder is fundamental and the `<feature>_main` convention "may not" be the best default. Landed: CH-20261003-001.
- 2026-10-03 (migration): governance-core becomes a native Python package (`__init__.py` API, `__main__.py` launcher); `check_governance_core_main.py` is removed with no shim; vendored repos update their command. Landed: CH-20261003-001.
- 2026-10-03: keep the `<authority>_index.md` router name as a retained custom exception (`SSOT-DEC-003`).
- 2026-10-03: defer packaging `X-Bookmarks Import/` (`SSOT-DEC-001`), recorded as non-conformant; re-evaluate on its next non-trivial code change, an `SSOT-DEC-001` change, or a user request.
- 2026-10-03: without nested subagents, the owning task agent performs its explorer jurisdictions itself, not Main ("the owing subagents can handle it as it's responsible"); owner `Orchestration.md`.
- 2026-09-27: prompt-to-project-doc instructions live in one stable `AGENTS.md` block, capturing admitted durable intent before dependent work.
- 2026-09-27 (verification): both `claude-fable-5-1` and `claude-opus-5-5` with `--effort xhigh` complete read-only reviews of the same frozen result of the prompt-intake consolidation before full success, with no model substitution; a later change to that result needs both again unless superseded. Status: pending.
- 2026-09-20: `AGENTS.md` owns "Resolve once before fan-out" as its top SSOT rule; this repository is the baseline every downstream harness imports ("this project is the highest governing repo which i import in all").
- 2026-09-20: replies use few words per line, one item per line; user questions are jurisdiction-level choices with a named default (owner prompt-authoring); FP-03 speed and the Fundamental Principles lead every baseline decision.
- 2026-09-20: `docs/agents/` has three layers (governance, interfaces, playbooks), each jurisdiction one packaged folder with owner doc and router, no numeric prefixes; interfaces and playbooks owners carry one `baseline` block; `ssot.md` is the single relation owner; skills, settings, and MCP are governance standards; reserved jurisdictions are declared on first use. Applied: os-processes OS containment, config standard-library reader, packaging declared (agent), governance-learning `subagent` packaging.
- 2026-09-20: Jurisdictional Decomposition is the highest operating rule in `AGENTS.md`.
- 2026-09-19: the stable, universal, direct interface is the baseline in every jurisdiction (Excel: OOXML first, COM only for gaps), owned by `AGENTS.md` Baseline Interface Rule with the schema in `principles.md`; governance instructions live in single-jurisdiction owner docs with terse obligations.
- 2026-09-15: FP-03 is a universal end-to-end performance goal; lower owners keep mechanics without narrowing it.
- 2026-09-13: foundation loading is mandatory with the parent accountable; `AGENTS.md` owns membership and `Orchestration.md` loading and evidence.
- 2026-09-08: concise maintained documentation is the primary durable governing record; every retained word is justified by its jurisdiction; recording never verifies or authorizes.

## Non-goals
- No domain business logic or second governance framework; static validation is not a semantic or platform-performance guarantee.

## Verification
- Run root `README.md` Checks; for principle updates, compare canonical paragraphs with the authorized source after line-ending normalization only; review the resulting owner graph under `Orchestration.md`.
