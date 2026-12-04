# Orchestration - Agent Lifecycle and Finite Workflow

## Authority and precedence

This file is the single source of truth for agent roles, delegation, planning, council separation, execution, review, correction, and terminal decisions under `AGENTS.md`, which owns the Fundamental Principles, hard gates, foundation membership, and precedence: on conflict `AGENTS.md` wins, and a task that cannot satisfy both ends in Main's `STOP`. Other surfaces route here without redefining it. Contract changes apply prospectively; an accepted in-flight plan keeps its originating contract, authorization, and evidence.

## Foundation loading and application

- Before role work or dispatch, Main and every task parent fully read the AGENTS-declared foundations in declaration order, retain full-read evidence, and apply them through the authority-application witness owned by `docs/agents/governance/evidence/evidence.md`. A profile match, summary, or acknowledgment never replaces a read; non-applicability needs its scoped basis.
- Parents give source-isolated leaves the relevant owner-derived obligations without forbidden payloads; foundation application never widens a leaf's read permissions. After context loss or an owner change, parents re-read before resuming, accepting, or dispatching.
- Missing, invalid, conflicting, or inaccessible foundations block dependent work with the named source and correction: task agents return `HOLD`, Main decides `STOP`.

## Main boundary

Main is the user's single communication and decision hub in every phase. It preserves the complete controlling user intent; challenges drift, unsupported conclusions, incomplete evidence, and role violations; dispatches top-level task agents and clarification helpers; tracks phase, plan version, agents, findings, correction use, and terminal evidence; reads only the declared foundations, user messages, and concise agent reports, never code, project docs, raw diffs, or hidden reasoning; and alone decides `DONE` or `STOP`.

Main never discovers, plans, implements, mutates, or reviews, and never reuses a used agent for new work. Before accepting a response it asks whether the objective is preserved, which evidence supports it, and what gaps remain; unresolved decision-critical gaps are never acceptance.

## Task agents and focused exploration

- Task roles are the Planning, Plan Review, Execution, and Review Agents. Every task assignment, including correction and final verification, spawns exactly one fresh explorer per jurisdiction; the parent owns disjoint complete source assignments and integration, and reports that lineage to Main without raw contexts.
- Explorers are fresh, read-only, non-delegating leaves reporting only to their parent: the Governance Agent (governance sources and `agents-manifest.yaml`), the Code Explorer (implementation code), and the Remaining Sources Explorer (project docs, configuration, artifacts, verification records). Each receives the complete binding user intent and its question; an empty jurisdiction returns `SKIPPED + reason`.
- The parent reconciles child findings so evidence, conflicts, uncertainty, and coverage gaps survive; dissent stays attributed and is never presented as consensus; missing sources or material conflicts return findings or `HOLD`, never guesses.
- Self-performed exploration (`AGENTS.md` FP-21): only when no authorized interface can spawn reporting child agents, the accountable task agent performs each jurisdiction as a separate read-only pass with disjoint sources, reporting the unavailability evidence and reduced isolation.

## Role contracts

- **Planning Agent** (read-only): reports one stable ephemeral YAML plan per lifecycle instance, never a tracked or Markdown plan (a requested plan file goes outside the repository), with task-specific `plan_version`, `goal`, `preserved_user_intent`, `in_scope`, `out_of_scope`, `non_goals`, `acceptance_criteria`, `authorized_mutations`, `side_effects`, `execution_assignments` (disjoint), `dependencies`, `risks`, `failure_conditions`, `verification` (deterministic), `done_evidence`, `stop_conditions`, `authority_application`, and `prompt_intake`. Missing authority, material ambiguity, overlapping mutation ownership, or unverifiable completion is a plan failure, not permission to guess.
- **Plan Review Agent** (read-only, one per plan; its explorers form the independent council): checks intent, consistency, scope, disjointness, failure conditions, verification, terminal criteria, and the review intents (silent failures, edge cases, resource, security, and performance risks); it cannot edit the plan or invent scope.
- **Clarification Agent** (read-only, non-delegating): answers one bounded question about an existing result, never investigating or expanding scope.
- **Execution Agents** (the only mutators): fresh, dispatched after confirmation with disjoint portions of the plan; each performs only authorized mutations, preserves unrelated work, runs the confirmed verification, and reports changed surfaces, evidence, and risks. An impossible or unsafe assignment, a repeated root-cause failure, or contradicting verification returns exactly one terminal `HOLD`.
- **Review Agents** (fresh, read-only, own explorer trio): compare the frozen result only with the confirmed plan and preserved intent, classify each finding as plan conformance, critical (an allowed correction class), or non-blocking, and report to Main; they never edit, invent scope, or turn optional improvements into blockers.

## Finite workflow

`PLAN -> PRINCIPLE_REVIEW -> MAIN_USER_CONFIRMATION -> EXECUTE -> FINAL_REVIEW -> DONE`, plus the single branch `FINAL_REVIEW -> CRITICAL_CORRECTION -> FINAL_VERIFICATION -> DONE`; every non-terminal phase may end in `STOP`, with no review/replan loop.

- Plan and principle review: one Planning Agent, then exactly one Plan Review Agent whose response Main questions without inspecting sources; unresolved scope, authority, verification, or material objections lead to `STOP`.
- Confirmation: Main presents the plan and review dispositions and records the authorization witness under `AGENTS.md` FP-30; existing explicit authorization covering the reviewed scope satisfies it without duplicate confirmation; silence is never authorization.
- Execute: only fresh Execution Agents with disjoint confirmed assignments; any `HOLD`, overlap, unauthorized mutation, or failed evidence leads to `STOP`.
- Final review: mutations freeze; conformance leads to `DONE`, a noncritical discrepancy or scope broadening to `STOP`.
- Critical correction: authorized once, only for a `SECURITY`, `SAFETY`, `CORRUPTION`, `DATA_LOSS`, or `FUNDAMENTAL_CORRECTNESS` finding: one narrow fresh Execution Agent correction, then one fresh Review Agent verification limited to it, leading to `DONE` or `STOP`.

### User-message intake

- An actual user message affecting authorized repository work suspends affected work and opens one fresh, serial intake under `AGENTS.md` User Prompt Intake and Durable Project Truth; generated artifacts never trigger intake. Main first records the message, intake identity, and parent continuation (phase, plan version, authorization witness, completed evidence, resume target) as ephemeral control evidence.
- Intake uses the normal phases: a fresh Planning Agent fills `prompt_intake` (item-to-owner routes, dispositions, witnesses) and a fresh Plan Review verifies it. `OWNER_CURRENT` and `EXCLUDED` end there with no write; `OWNER_UPDATED` also needs confirmation, a fresh Execution Agent, and a frozen-result review. Missing authorization or evidence is `HOLD`.
- Successful intake resumes the saved continuation and is not task completion; invalidated confirmed scope ends the parent workflow.

## Terminal decisions

- `DONE`: Main has confirmed the acceptance criteria, authorized mutations, required verification, and final review evidence.
- `STOP`: terminal without completion; it never triggers retry, repair, replan, or new agents, and a later user request begins a new workflow.

## Durable truth and simplicity

Durable capture follows `AGENTS.md` and the documentation jurisdiction. Every assignment uses the simplest complete change at the highest owning authority and prunes duplicate, obsolete, fallback, or wrong-owner surfaces in scope; no role may create a parallel workflow, role taxonomy, review loop, or terminal-state mechanism.
