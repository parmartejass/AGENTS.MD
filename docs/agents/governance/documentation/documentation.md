---
doc_type: policy
ssot_owner: docs/agents/governance/documentation/documentation.md
update_trigger: docs admission, placement, header, router, project-doc scaffold, line-limit, or validation-boundary rules change
---

# Documentation

Jurisdiction: docs admission and maintenance, safe supersession, concise owner records, headers, routers and public leaves, required project-doc branches and their scaffold, payload navigation, and the structural validation boundary for all repository Markdown.

## Admission and maintenance

- Record a concise owner fact when losing it could change a future decision, with origin, basis, verification status and limits, and re-evaluation trigger; uncertain observations state evidence, uncertainty, and needed validation, and observed defects are never recorded as intended behavior.
- Prohibited in tracked docs: raw transcripts, routine commands, transient coordination, redundant summaries, and raw prompts with secrets, credentials, PII, customer data, or oversized artifacts (record a redacted durable statement instead).
- Agent decisions are attributed as such; silence, consensus, or a recorded choice is never an explicit user decision. Recording neither verifies a claim nor grants permission; source-owned values stay with their code, config, data, artifact, or external owner, and runtime or review status never owns project truth.
- Keep exactly one maintained record per fact, creating only the minimum routed owner when missing; unresolved ownership is `hold: <reason>`. Before closure, verify every material fact reached its owner; verified-behavior records cite evidence, command or artifact, version or date, and a re-verification trigger.
- Safe supersession establishes the full baseline (intent, constraints, dependencies, consumers, proven behavior), preserves every required outcome, verifies consumers, and updates the single owner with the old-to-new relationship, evidence, and residual uncertainty, keeping needed history without active superseded authority; it never self-authorizes side effects.

## Concise owner records

- Use the minimum statements, lists, or tables exposing jurisdiction, facts, rationale, uncertainty, and evidence; essays, a universal record schema, or a new status system are prohibited. Information-preserving compression ranks first (explicit user decision 2026-10-05): the shorter of two wordings carrying the same information replaces the longer, and useless or overburdening instructions, records, and process are removed while fundamental ones stay.
- Non-owner docs never copy mappings, defaults, tables, config values, rule implementations, or code mirrors unless marked as examples; they cite non-owned values by SSOT identifier and route and rules by function name, and a drift-prone doc tightens its `update_trigger` instead of joining broad routing.

## Required project-doc branches
- `goal/`: durable project intent, objective, acceptance criteria, non-goals, and verification intent.
- `rules/`: standing project-specific do/don't rules.
- `architecture/`: architecture, authority graph, implementation rationale, and triggered protected-behavior records.
- `data-truth/`: data-truth ownership, provenance, validation, schemas, mappings, config/default/constant ownership, sample-data authority, workbook and header truth, machine paths, external field authority, and routing.
- `changelog/`: tracked closure records for completed non-trivial work.
- `learning/`: durable operational learnings and recurring pitfalls; not a change-history surface.

## Project-doc placement and scaffold

- Each required branch is one exactly spelled, safe, direct folder name with a trailing slash; malformed, duplicate, or unsafe declarations fail, and incidental paths never declare branches. Additional branches are owner docs with scope, trigger, and witness.
- A missing required project doc is created first. Each root doc carries the header and a `## Boundary`, then the sections below; placeholders never ship as truth, and verification cites README Checks or deterministic manual steps:

| Branch | Root sections after Boundary | Cluster and exclusion |
|---|---|---|
| Goal | Objective, Acceptance criteria, Durable intent, Non-goals, Verification | Durable intent; no per-prompt or commit records. |
| Rules | Do, Don't | Project rules; reusable governance stays with its owner. |
| Architecture | Entrypoints, SSOT pointers, Authority graph, Current Summary | Stable behavior and module authority; no task logs. |
| Data truth | Purpose, Current Summary, Change Rule, Verification | Data, config, default, and source-artifact ownership; no copied values. |
| Changelog | Invariant, Field Contract, Entries | Closure records in the evidence-owner field order; no owner truth. |
| Learning | Common pitfalls, Verification tips | Recurring lessons; no chronology. |

- A branch-local subdoc (sections Intent, Boundary, Invariant, Change Rule, Verification, References) exists per stable truth cluster that would blur its root and lands with its router route; one subdoc per prompt, task, or commit is prohibited.
- Placement: goal -> `goal/goal.md`; standing rule -> `rules/rules.md`; architecture and rationale -> `architecture/architecture.md`; user-protected or regression-sensitive behavior -> `architecture/protected-behavior.md` (absence proves nothing); data, mapping, schema, config, path, or external field -> `data-truth/data-truth.md` or the routed data owner; lesson -> `learning/learning.md`; closure -> `changelog/changelog.md` (`SSOT-DEC-004`), which references but never replaces each fact's owner.
- Commit reconciliation checks that changed owner docs and code carry matching evidence; missing routes, orphans, and stale duplicates from the change are fixed when intent is clear, otherwise `hold: <reason>`. The project `README.md` links `docs/project/project_index.md` and the constitution and has a short `## Checks` section owning verification commands.

## Headers and routers

Every Markdown doc under `docs/` except router indexes and `SKILL.md` operational bundles starts with:

```
---
doc_type: policy|reference|runbook|playbook|decision|generated
ssot_owner: AGENTS.md | <module path> | <workflow registry location>
update_trigger: <what change requires updating this doc>
---
```

- A docs folder is a packaged folder: its `<authority>_index.md` router (the custom entry-file exception in `SSOT-DEC-003`) is the public entrypoint and its routed children are the public members; the governance-core contract enforces the filename rule.
- Every `docs/` directory, payload directories included, has a routing-only router cataloging direct children with a `Required when:` each and never overriding child facts; narrative folders expose the primary leaf `<authority>.md`. Skill bundles under `docs/agents/governance/skills/<skill-name>/` are identified by `SKILL.md`, whose frontmatter belongs to the skill runtime format.

## Size and validation
documentation_line_limit: 300

- That declaration is the sole line-limit value; governance-core consumes it without a default, counts physical line records, and applies it to all repository Markdown. No exemption or minification satisfies it; split by stable subject inside the packaged folder, moving the whole responsibility and its links together. God files and flat fragments are prohibited.
- Governance-core owns structural validation (line counts, required branches, routers, headers, route links, orphans), separate from operational validation, and never enforces closed truth-kind lists, subdoc names, or semantic categories; owner correctness, durability, and duplication are review decisions, and checker-green is not semantic approval.
- Under-routing is a defect and broad "all docs" routing a false-context risk; fix a profile that cannot explain its relevance before relying on it.
