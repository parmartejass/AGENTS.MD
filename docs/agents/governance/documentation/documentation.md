---
doc_type: policy
ssot_owner: docs/agents/governance/documentation/documentation.md
update_trigger: docs admission, placement, header, router, project-doc scaffold, line-limit, or validation-boundary rules change
---

# Documentation

Jurisdiction: docs admission and maintenance, safe supersession, concise owner records, headers, routers and public leaves, required project-doc branches and their scaffold, payload navigation, and the structural validation boundary for all repository Markdown.

## Admission and maintenance

- Record a concise owner fact when losing it could materially change a future decision, with its origin, decision basis, verification status and limits, and re-evaluation or supersession trigger. Uncertain observations state evidence, uncertainty, and the validation needed; observed defects are never recorded as intended behavior.
- Prohibited in tracked docs: raw transcripts, routine commands, transient coordination, redundant summaries, and raw prompts with secrets, credentials, PII, customer data, or oversized artifacts (record a redacted durable statement instead).
- Agent decisions are attributed as agent decisions; silence, consensus, or a recorded choice is never an explicit user decision.
- Recording neither verifies a claim nor grants permission. Source-owned values stay with their code, config, data, artifact, or external owner; runtime consumption never transfers ownership, and runtime or review status never owns project truth.
- Keep exactly one maintained record per fact, creating only the minimum routed owner when one is missing; unresolved ownership is `hold: <reason>`. Before closure, verify every material fact reached its owner. Verified-behavior records include evidence, command or artifact, version or date, and a re-verification trigger.
- Safe supersession: establish the full baseline (intent, constraints, dependencies, consumers, proven behavior), show the improvement, preserve every required outcome, verify affected consumers, and update the single owner with the old-to-new relationship, evidence, and residual uncertainty while keeping needed history without active superseded authority. Recording a supersession never self-authorizes side effects.

## Concise owner records

- Use the minimum structured statements, lists, or tables exposing jurisdiction, facts, rationale, uncertainty, and evidence; essays, a universal record schema, or a new status system are prohibited. Information-preserving compression ranks first (explicit user decision 2026-10-05): the shorter of two wordings carrying the same information replaces the longer, and useless or overburdening instructions, records, and process are removed while fundamental ones stay.
- Non-owner docs never copy mappings, defaults, tables, config values, rule implementations, or code mirrors unless marked as examples; they may describe intent, invariants, contracts by SSOT symbol, runbooks by entrypoint and config key, decisions, and provenance of data owned elsewhere.
- Mention non-owned values by SSOT identifier and owner route, rules by their named function, and anchor sections to source when tooling allows; a drift-prone doc tightens its `update_trigger` instead of joining broad routing.

## Required project-doc branches
- `goal/`: durable project intent, objective, acceptance criteria, non-goals, and verification intent.
- `rules/`: standing project-specific do/don't rules.
- `architecture/`: architecture, authority graph, implementation rationale, and triggered protected-behavior records.
- `data-truth/`: data-truth ownership, provenance, validation, schemas, mappings, config/default/constant ownership, sample-data authority, workbook and header truth, machine paths, external field authority, and routing.
- `changelog/`: tracked closure records for completed non-trivial work.
- `learning/`: durable operational learnings and recurring pitfalls; not a change-history surface.

## Project-doc placement and scaffold

- Each required branch is one exactly spelled, safe, direct folder name with a trailing slash; malformed, duplicate, or unsafe declarations fail. Additional branches are allowed as owner docs with scope, trigger, and witness; incidental paths elsewhere never declare required branches.
- A missing required project doc is created before other changes. Each root doc carries the header and a `## Boundary`, then these sections; placeholders never ship as truth and verification cites README Checks or deterministic manual steps:

| Branch | Root sections after Boundary | Cluster and exclusion |
|---|---|---|
| Goal | Objective, Acceptance criteria, Durable intent, Non-goals, Verification | Durable intent; no per-prompt or commit records. |
| Rules | Do, Don't | Project rules; reusable governance stays with its owner. |
| Architecture | Entrypoints, SSOT pointers, Authority graph, Current Summary | Stable behavior and module authority; no task logs. |
| Data truth | Purpose, Current Summary, Change Rule, Verification | Data, config, default, and source-artifact ownership; no copied values. |
| Changelog | Invariant, Field Contract, Entries | Closure records in the evidence-owner field order; no owner truth. |
| Learning | Common pitfalls, Verification tips | Recurring lessons; no chronology. |

- A branch-local subdoc exists per stable truth cluster that would blur its root, lives under its branch, lands with its router route, and uses the sections Intent, Boundary, Invariant, Change Rule, Verification, and References; one subdoc per prompt, task, or commit is prohibited.
- Placement: goal and acceptance -> `goal/goal.md`; standing rule -> `rules/rules.md`; architecture and rationale -> `architecture/architecture.md`; protected observable behavior -> `architecture/protected-behavior.md` (created when behavior is user-protected or regression-sensitive; its absence proves nothing); data, mapping, schema, config, path, or external field -> `data-truth/data-truth.md` or the routed data owner; reusable lesson -> `learning/learning.md`; closure -> `changelog/changelog.md` (`SSOT-DEC-004`), which references but never substitutes for the owner of each fact.
- Commit reconciliation checks that changed owner docs and implementation carry matching evidence. Missing routes, orphan docs, and stale duplicates from the same change are fixed when intent is clear, otherwise `hold: <reason>`.
- The project `README.md` links `docs/project/project_index.md` and the constitution, and has a short `## Checks` section owning verification commands.

## Headers and routers

Every Markdown doc under `docs/` except router indexes and `SKILL.md` operational bundles starts with:

```
---
doc_type: policy|reference|runbook|playbook|decision|generated
ssot_owner: AGENTS.md | <module path> | <workflow registry location>
update_trigger: <what change requires updating this doc>
---
```

- A docs folder is a packaged folder: its `<authority>_index.md` router (the custom entry-file exception in `SSOT-DEC-003`) is the public entrypoint and the children it routes are its public members. The governance-core public contract enforces the filename rule; this doc defines no second naming rule.
- Every `docs/` directory, payload directories included, has its router. Routers are routing-only, catalog direct children with a `Required when:` statement each, and never duplicate or override child facts. Narrative folders expose the primary leaf `<authority>.md`.
- Skill bundles under `docs/agents/governance/skills/<skill-name>/` are operational assets identified by `SKILL.md`, whose frontmatter belongs to the skill runtime format.
- Cross-project authority decisions live in the SSOT authority-decisions owner; project-local adoption stays in the project architecture doc.

## Size and validation
documentation_line_limit: 300

- That declaration is the sole line-limit value; governance-core consumes it without a default, counts physical line records, and applies it to every repository Markdown file. No exemption or minification satisfies it; split by stable subject inside the packaged folder (a new jurisdiction gets its own router and leaf), moving the whole responsibility and its links together. God files and flat fragments are prohibited.
- Governance-core owns structural validation (line counts, required branches, routers, headers, route links, orphan absence), separate from operational validation; scripts never enforce closed truth-kind lists, exact subdoc names, or semantic categories. Owner correctness, durability, and duplication are decided by review; checker-green is not semantic approval.
- Under-routing is a defect and broad "all docs" routing is a false-context risk; fix a profile that cannot explain its relevance before relying on it.
