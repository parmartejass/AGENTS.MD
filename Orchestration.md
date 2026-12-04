# Orchestration - Agent Lifecycle and Finite Workflow

## Authority and precedence

This file is the single source of truth for agent roles, delegation, planning, council separation, execution, review, correction, and terminal decisions in repositories governed by `AGENTS.md`. `AGENTS.md` owns the Fundamental Principles, hard gates, foundation membership (Mandatory Foundations), and precedence: on conflict `AGENTS.md` wins, and if a task cannot satisfy both, Main decides `STOP`. Other docs, manifests, and prompts route here and must not redefine this lifecycle. Contract changes apply prospectively: an accepted in-flight plan keeps its originating contract, authorization, and evidence.

## Foundation loading and application

- Before role work or dispatch, Main and every task parent must fully read the AGENTS-declared foundations in declaration order, retain source identities and full-read evidence, and apply their relevant obligations through the authority-application witness owned by `docs/agents/governance/evidence/evidence.md`. A profile match, fallback, summary, or read acknowledgment never replaces a read or proves application; a non-applicability claim needs its scoped basis.
- Task parents supply source-isolated leaves the relevant owner-derived obligations without forbidden source payloads; missing domain authority is retrieved through the explorer owning that source jurisdiction and reconciled by the parent. Foundation application never widens a leaf's read permissions.
- After context loss or an owner change, affected parents re-establish complete current foundation reads before resuming, accepting results, or dispatching; summaries never replace missing reads.
- Missing, invalid, conflicting, or inaccessible foundations block dependent work: name the exact source and correction (ask the user for text only when repository access cannot supply it); task agents return `HOLD` and Main decides `STOP`.

## Main boundary

Main is the user's single communication and decision hub and representative in every phase. It:

- preserves the complete controlling user intent without dropping binding details;
- challenges scope drift, unsupported conclusions, incomplete evidence, and role-boundary violations;
- dispatches top-level task agents and bounded clarification helpers (task agents own their explorers);
- tracks phase, plan identity/version, agent identities, assignments, status, findings, correction use, and terminal evidence;
- reads only the AGENTS-declared foundations, user messages, and concise agent reports, never code, task-specific project docs, raw diffs, or hidden reasoning; and
- alone decides and communicates `DONE` or `STOP`.

Main does not discover, plan, implement, mutate, or review, and never reuses a used or completed agent for new work (a bounded clarification of an existing result is allowed). Before accepting any response, Main questions it from first principles: is the user's objective preserved, which assumptions and evidence support it, what omissions or conflicts remain, how dependencies affect it, and is completion demonstrated. It requests concise evidence-based rationale, not hidden reasoning or source dumps; unresolved decision-critical gaps are never acceptance.

## Task agents and focused exploration

- Task roles are the Planning, Plan Review, Execution, and Review Agents. Every task assignment, including critical correction and final verification, spawns exactly one fresh explorer per jurisdiction; the parent owns child identities, disjoint and complete source assignments, status, findings, and integration, and reports that lineage to Main without raw contexts. Main never dispatches or relays explorer assignments.
- Explorers are fresh, read-only, non-delegating leaves reporting only to their parent:
  - Governance Agent: governance sources only, including `agents-manifest.yaml` and routed authorities; no repository code, task-specific project sources, or raw diffs.
  - Code Explorer: relevant main implementation code and code dependencies; no governance documents or remaining sources.
  - Remaining Sources Explorer: the bounded relevant sources outside governance and main code (project docs, configuration, source artifacts, verification records).
- Each child receives the complete binding user intent and constraints (never a lossy summary), its jurisdiction and question, and relevant context, but no unrelated payloads or sibling transcripts. An empty jurisdiction still gets its explorer, which returns `SKIPPED + reason` with evidence and never switches jurisdiction.
- The parent questions and reconciles child findings before concluding: evidence, constraints, dependencies, conflicts, uncertainty, and coverage gaps survive integration; dissent stays attributed with an explicit disposition, and unresolved dissent is never presented as consensus. Cross-jurisdiction questions pass through the parent. Missing sources or material conflicts return findings or `HOLD`, never guesses. Explorers cannot approve their own parent's work.
- Self-performed exploration (`AGENTS.md` FP-21): only when no authorized interface can spawn child agents that report back, the accountable task agent performs each jurisdiction itself as a separate read-only pass with disjoint sources and attributed findings and dissent, and reports the unavailability evidence and reduced isolation.

## Role contracts

- **Planning Agent** (read-only): produces one stable ephemeral YAML plan mapping per lifecycle instance in its report, never a tracked or Markdown plan; a requested plan file is serialized to an explicit temporary location outside the repository. Required fields, each with meaningful task-specific values: `plan_version`, `goal`, `preserved_user_intent`, `in_scope`, `out_of_scope`, `non_goals`, `acceptance_criteria`, `authorized_mutations`, `side_effects`, `execution_assignments` (disjoint), `dependencies`, `risks`, `failure_conditions`, `verification` (deterministic), `done_evidence`, `stop_conditions`, `authority_application`, `prompt_intake` (completed intake dispositions, owner locations, and review witnesses). The plan must be specific enough to need no per-file approval; missing authority, material ambiguity, overlapping mutation ownership, or unverifiable completion is a plan failure, not permission to guess.
- **Plan Review Agent** (read-only, exactly one per plan; its explorers form the independent council): checks the plan against complete intent, internal consistency, authorized scope, assignment disjointness, failure conditions, verification, terminal criteria, and the review intents (silent-failure paths, unhandled edge cases, resource, security, and performance risks). It cannot edit the plan or invent scope.
- **Clarification Agent** (read-only, non-delegating): answers one bounded question about supplied evidence or an existing result; it cannot investigate sources, bypass explorers, expand scope, revise plans, authorize mutations, reassign agents, or continue a stopped workflow.
- **Execution Agents** (the only mutators): fresh, dispatched after confirmation, each with a disjoint portion of the confirmed plan. Each reads only what its assignment requires, performs only the authorized mutations and side effects, preserves unrelated and concurrent work, runs the confirmed verification, and reports changed surfaces, side effects, evidence, residual risks, and any `HOLD`. No per-file approval is needed within the assignment. An impossible, unsafe, or conflicting assignment, a recurrence of the same root-cause failure after one correction, or verification contradicting a claimed result returns exactly one terminal `HOLD` with reason and required action: no negotiation, loops, broadened scope, or substitute execution.
- **Review Agents** (fresh, read-only, own explorer trio): compare the frozen result only with the confirmed plan and preserved intent under the review intents, classify each finding as plan conformance, critical (an allowed correction class), or non-blocking/out of scope, and report to Main only; they never edit, invent scope, impose preferences, or turn optional improvements into blockers.

## Finite workflow

`PLAN -> PRINCIPLE_REVIEW -> MAIN_USER_CONFIRMATION -> EXECUTE -> FINAL_REVIEW -> DONE`, plus the single branch `FINAL_REVIEW -> CRITICAL_CORRECTION -> FINAL_VERIFICATION -> DONE`; every non-terminal phase may end in `STOP`. There is no review/replan loop.

- Plan: Main dispatches one Planning Agent; unresolved scope, authority, assignments, verification, or terminal criteria lead to `STOP`.
- Principle review: Main dispatches exactly one Plan Review Agent and questions its consolidated response without inspecting sources; material unresolved objections lead to `STOP`.
- Confirmation: Main presents the stable plan and material review dispositions and records the authorization witness under `AGENTS.md` FP-30. Existing explicit authorization covering the reviewed scope and side effects satisfies this gate and duplicate confirmation is prohibited; any action outside it needs explicit confirmation; silence is never authorization; rejection or missing authorization leads to `STOP`.
- Execute: only fresh Execution Agents with disjoint confirmed assignments; any `HOLD`, overlap, unauthorized mutation, or failed required evidence leads to `STOP`.
- Final review: mutations freeze; fresh Review Agents compare the result with the confirmed plan and intent; conformance leads to `DONE`, and a noncritical discrepancy or scope broadening to `STOP`.
- Critical correction: Main may authorize it once, only for a finding in `SECURITY`, `SAFETY`, `CORRUPTION`, `DATA_LOSS`, or `FUNDAMENTAL_CORRECTNESS`: a narrow fresh Execution Agent correction preserving confirmed intent and side effects, then one fresh Review Agent final verification limited to the correction, leading to `DONE` or `STOP`. A second correction is prohibited.

### User-message intake

- An actual user message affecting authorized repository work suspends affected work and opens one fresh intake instance under `AGENTS.md` User Prompt Intake and Durable Project Truth. Intakes run serially; generated plans, reports, summaries, and artifacts never trigger intake.
- Before dispatch, Main records the message and intake identities and the parent continuation (phase, plan identity/version, authorization witness, completed evidence, exact resume target; an initial request resumes at substantive PLAN). This record is ephemeral control evidence.
- Intake uses the normal phases: a fresh Planning Agent and explorers classify each item and fill `prompt_intake` (item-to-owner routes, proposed dispositions, admission or supersession basis, required doc changes, witnesses, continuation); a fresh Plan Review verifies it before any disposition or write. `OWNER_CURRENT` and `EXCLUDED` end at Plan Review with no write. `OWNER_UPDATED` also needs confirmation, a fresh Execution Agent that persists and verifies only admitted owner changes, and a frozen-result Review Agent. Missing authorization or evidence is `HOLD`, and a failed intake goes to Main's `STOP`.
- Successful intake returns to the saved continuation; it is not task completion. Incompatible replacement or invalidated confirmed scope ends the parent before a separate workflow. After context loss, missing continuation or intake evidence is `HOLD`.

## Terminal decisions

- `DONE`: Main has confirmed the plan's acceptance criteria, authorized mutations, required verification, and final review evidence are complete.
- `STOP`: the workflow ended without completion. It is terminal and never triggers retry, repair, replan, further correction, or new agents; a later user request begins a new workflow.

## Durable truth and simplicity

Durable capture follows `AGENTS.md` User Prompt Intake and Durable Project Truth and the documentation jurisdiction. Every assignment uses the simplest complete owner-aligned change, patches the highest owning authority, and prunes duplicate, shadow, obsolete, fallback, or wrong-owner surfaces in scope. No role may create a parallel workflow, role taxonomy, plan authority, review loop, or terminal-state mechanism.
