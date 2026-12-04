# Orchestration - Agent Lifecycle and Finite Workflow

## Authority and precedence

This file is the single source of truth for agent roles, delegation, planning, council separation, execution, review, correction, and terminal decisions under `AGENTS.md`, which owns the Fundamental Principles, hard gates, foundation membership, and precedence: on conflict `AGENTS.md` wins, and a task that cannot satisfy both ends in Main's `STOP`. Other surfaces route here without redefining it. Contract changes apply prospectively; an accepted in-flight plan keeps its originating contract, authorization, and evidence.

## Foundation loading and application

- Before role work or dispatch, Main and every task parent fully read the AGENTS-declared foundations in declaration order, retain full-read evidence, and apply them through the authority-application witness owned by `docs/agents/governance/evidence/evidence.md`. A profile match, summary, or acknowledgment never replaces a read; non-applicability needs its scoped basis.
- Parents MUST give source-isolated leaves the relevant owner-derived obligations without forbidden payloads; foundation application never widens a leaf's read permissions. Same-identity full reads may be reused only while their complete evidence remains available, and summaries never replace missing reads. After context loss or an owner change, Main and affected parents MUST re-establish foundations, controlling messages, verified owner locations, item dispositions, and parent continuation before resuming, accepting, or dispatching.
- Missing, invalid, conflicting, or inaccessible foundations block dependent work with the named source and correction (inaccessible text is requested from the user only when repository access cannot supply it): task agents return `HOLD`, Main decides `STOP`.

## Main boundary

Main is the user's single communication and decision hub in every phase. It preserves the complete controlling user intent; challenges drift, unsupported conclusions, incomplete evidence, and role violations; dispatches top-level task agents and clarification helpers; tracks phase, plan version, agents, findings, correction use, and terminal evidence; reads only the declared foundations, user messages, and concise agent reports, never code, project docs, raw diffs, or hidden reasoning; and alone decides `DONE` or `STOP`.

Main MUST NOT discover, plan, implement, mutate, review, negotiate, loop, broaden scope, or attempt substitute execution, and MUST NOT reuse a used agent for new work. It requests concise evidence-based rationale, never hidden reasoning or source dumps, and before accepting any response MUST question whether the objective is preserved, which assumptions and evidence support it, what omissions or conflicts remain, how dependencies affect it, and whether completion is demonstrated; unresolved decision-critical gaps are never acceptance.

## Task agents and focused exploration

- Task roles are the Planning, Plan Review, Execution, and Review Agents. Every task assignment, including correction and final verification, spawns exactly one fresh explorer per jurisdiction; the parent owns disjoint complete source assignments and integration, and reports that lineage to Main without raw contexts.
- Explorers are fresh, read-only, non-delegating leaves reporting only to their immediate parent, never coordinating with siblings or Main: the Governance Agent (governance sources and `agents-manifest.yaml`), the Code Explorer (implementation code), and the Remaining Sources Explorer (project docs, configuration, artifacts, verification records). Each MUST receive the complete binding user intent (never a summary replacing binding details), its jurisdiction, and its question, without unrelated source payloads or sibling transcripts; an empty jurisdiction returns `SKIPPED + reason`. Missing applicable domain authority MUST be retrieved through the explorer owning its source and reconciled by the parent before dependent work or acceptance.
- The parent reconciles child findings so evidence, conflicts, uncertainty, and coverage gaps survive; dissent stays attributed and is never presented as consensus; missing sources or material conflicts return findings or `HOLD`, never guesses.
- Self-performed exploration (`AGENTS.md` FP-21): only when no authorized interface can spawn reporting child agents, the accountable task agent performs each jurisdiction as a separate read-only pass with disjoint sources, reporting the unavailability evidence and reduced isolation.

## Role contracts

- **Planning Agent** (read-only): reports one stable ephemeral YAML plan per lifecycle instance, never a tracked or Markdown plan (a requested plan file goes outside the repository), with task-specific `plan_version`, `goal`, `preserved_user_intent`, `in_scope`, `out_of_scope`, `non_goals`, `acceptance_criteria`, `authorized_mutations`, `side_effects`, `execution_assignments` (disjoint), `dependencies`, `risks`, `failure_conditions`, `verification` (deterministic), `done_evidence`, `stop_conditions`, `authority_application`, and `prompt_intake`. Every applicable field MUST carry meaningful task-specific values, specific enough that conforming execution requires no per-file approval; an empty applicable obligation, missing authority, material ambiguity, overlapping mutation ownership, or unverifiable completion is a plan failure, not permission to guess.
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

## Checker-readable contract

The block below is the sole machine-readable projection of this file's contract; `state_roles` lists Main-dispatched phase participants only, explorer descendants derive from `delegation`, and structural validation checks declaration shape, outcome partitions, and role/state/plan-field links only.

```orchestration-contract
{
"version": 3,
"roles": {"MAIN": "user communication, dispatch, phase tracking, and terminal decision", "PLANNING_AGENT": "read-only stable ephemeral plan author", "PLAN_REVIEW_AGENT": "read-only independent plan reviewer", "GOVERNANCE_AGENT": "read-only governance-only explorer", "CODE_EXPLORER": "read-only main-code explorer", "REMAINING_SOURCES_EXPLORER": "read-only bounded remaining-sources explorer", "CLARIFICATION_AGENT": "read-only bounded clarification", "EXECUTION_AGENT": "confirmed disjoint mutation owner", "REVIEW_AGENT": "fresh read-only frozen-result reviewer"},
"read_only_roles": ["MAIN", "PLANNING_AGENT", "PLAN_REVIEW_AGENT", "GOVERNANCE_AGENT", "CODE_EXPLORER", "REMAINING_SOURCES_EXPLORER", "CLARIFICATION_AGENT", "REVIEW_AGENT"],
"mutable_roles": ["EXECUTION_AGENT"],
"non_delegating_roles": ["GOVERNANCE_AGENT", "CODE_EXPLORER", "REMAINING_SOURCES_EXPLORER", "CLARIFICATION_AGENT"],
"fresh_roles": ["PLANNING_AGENT", "PLAN_REVIEW_AGENT", "GOVERNANCE_AGENT", "CODE_EXPLORER", "REMAINING_SOURCES_EXPLORER", "CLARIFICATION_AGENT", "EXECUTION_AGENT", "REVIEW_AGENT"],
"delegation": {"explorers_per_task": 3, "task_roles": ["PLANNING_AGENT", "PLAN_REVIEW_AGENT", "EXECUTION_AGENT", "REVIEW_AGENT"], "explorer_jurisdictions": {"GOVERNANCE_AGENT": "governance", "CODE_EXPLORER": "main_code", "REMAINING_SOURCES_EXPLORER": "remaining_sources"}},
"plan": {"format": "yaml", "persistence": "ephemeral_untracked", "required_fields": ["plan_version", "goal", "preserved_user_intent", "in_scope", "out_of_scope", "non_goals", "acceptance_criteria", "authorized_mutations", "side_effects", "execution_assignments", "dependencies", "risks", "failure_conditions", "verification", "done_evidence", "stop_conditions", "authority_application", "prompt_intake"]},
"message_intake": {"trigger": "USER_MESSAGE", "plan_field": "prompt_intake", "item_outcomes": ["OWNER_UPDATED", "OWNER_CURRENT", "EXCLUDED", "HOLD"], "mutation_outcome": "OWNER_UPDATED", "no_mutation_outcomes": ["OWNER_CURRENT", "EXCLUDED"], "failure_outcome": "HOLD", "phase_roles": {"PLAN": "PLANNING_AGENT", "PRINCIPLE_REVIEW": "PLAN_REVIEW_AGENT", "EXECUTE": "EXECUTION_AGENT", "FINAL_REVIEW": "REVIEW_AGENT"}, "dependent_work_barrier": true, "return_after": {"OWNER_UPDATED": "FINAL_REVIEW", "OWNER_CURRENT": "PRINCIPLE_REVIEW", "EXCLUDED": "PRINCIPLE_REVIEW"}, "failure_terminal": "STOP"},
"states": ["PLAN", "PRINCIPLE_REVIEW", "MAIN_USER_CONFIRMATION", "EXECUTE", "FINAL_REVIEW", "CRITICAL_CORRECTION", "FINAL_VERIFICATION", "DONE", "STOP"],
"entry_state": "PLAN",
"terminal_states": ["DONE", "STOP"],
"state_roles": {"PLAN": ["MAIN", "PLANNING_AGENT"], "PRINCIPLE_REVIEW": ["MAIN", "PLAN_REVIEW_AGENT", "CLARIFICATION_AGENT"], "MAIN_USER_CONFIRMATION": ["MAIN"], "EXECUTE": ["MAIN", "EXECUTION_AGENT"], "FINAL_REVIEW": ["MAIN", "REVIEW_AGENT"], "CRITICAL_CORRECTION": ["MAIN", "EXECUTION_AGENT"], "FINAL_VERIFICATION": ["MAIN", "REVIEW_AGENT"], "DONE": ["MAIN"], "STOP": ["MAIN"]},
"transitions": [{"from": "PLAN", "to": ["PRINCIPLE_REVIEW", "STOP"]}, {"from": "PRINCIPLE_REVIEW", "to": ["MAIN_USER_CONFIRMATION", "STOP"]}, {"from": "MAIN_USER_CONFIRMATION", "to": ["EXECUTE", "STOP"]}, {"from": "EXECUTE", "to": ["FINAL_REVIEW", "STOP"]}, {"from": "FINAL_REVIEW", "to": ["DONE", "CRITICAL_CORRECTION", "STOP"]}, {"from": "CRITICAL_CORRECTION", "to": ["FINAL_VERIFICATION", "STOP"]}, {"from": "FINAL_VERIFICATION", "to": ["DONE", "STOP"]}, {"from": "DONE", "to": []}, {"from": "STOP", "to": []}],
"critical_correction": {"state": "CRITICAL_CORRECTION", "final_verification_state": "FINAL_VERIFICATION", "max_uses": 1, "allowed_finding_classes": ["SECURITY", "SAFETY", "CORRUPTION", "DATA_LOSS", "FUNDAMENTAL_CORRECTNESS"]}
}
```
