---
doc_type: policy
ssot_owner: docs/agents/governance/documentation/documentation.md
update_trigger: docs admission, placement, header, router, project-doc scaffold, line-limit, or validation-boundary rules change
---

# Documentation

Jurisdiction: docs admission, supersession, concise owner records, headers, routers, required project-doc branches and scaffold, and the structural validation boundary for all repository Markdown.

## Admission and maintenance

- A concise owner fact MUST be recorded when losing it could change a future decision, with origin, basis, verification status, and re-evaluation trigger; uncertain observations state evidence and needed validation, and recording observed defects as intended behavior is prohibited. Before claiming closure, every material future-decision fact MUST be verified as maintained in its owner doc.
- Prohibited in tracked docs: raw transcripts, routine commands, transient coordination, redundant summaries, and secret-bearing or oversized content (record a redacted statement instead).
- Agent decisions MUST be attributed as such; silence, consensus, or a recorded choice MUST NOT be presented as an explicit user decision. Recording neither verifies a claim nor authorizes side effects; source-owned values stay with their code, config, data, or external owner, and runtime consumption of a value never transfers its ownership.
- Exactly one maintained record per fact is required, creating only the minimum routed owner when missing; unresolved ownership is `hold: <reason>`. Verified-behavior records cite evidence, command or artifact, version or date, and a re-verification trigger.
- Supersession MUST establish the full baseline (intent, constraints, dependencies, consumers, proven behavior), explain the improvement, preserve every required outcome, and update the single owner with basis, old-to-new relationship, evidence, and residual uncertainty, keeping necessary history without active superseded authority.
- Commit reconciliation MUST check docs-first truth against the commit set: changed owner docs are doc-only steering truth or carry matching implementation and verification evidence, and durable behavior changes are backed by existing or updated owner truth.

## Concise owner records

- Owner records MUST use the minimum statements, lists, or tables exposing facts, rationale, uncertainty, and evidence; essays, god files, arbitrary flat fragments, or new status systems are prohibited. Compression MUST preserve scope, force, ordering, exceptions, and witnesses; information-preserving compression ranks first (explicit user decision 2026-10-05): the shorter of two same-information wordings replaces the longer, and useless or overburdening instructions, records, and process are removed while fundamental ones stay.
- Non-owner docs, routers, manifests, summaries, and templates MUST NOT copy mappings, defaults, tables, config values, rules, or code mirrors unless marked as examples; they cite non-owned values by SSOT identifier and route, and a drift-prone doc MUST tighten its `update_trigger` and stay out of broad profile routing. Doc sections MUST anchor to source locations when tooling supports it.

## Required project-doc branches
- `goal/`: durable project intent, objective, acceptance criteria, non-goals, and verification intent.
- `rules/`: standing project-specific do/don't rules.
- `architecture/`: architecture, authority graph, implementation rationale, and triggered protected-behavior records.
- `data-truth/`: data-truth ownership, provenance, validation, schemas, mappings, config/default/constant ownership, sample-data authority, workbook and header truth, machine paths, external field authority, and routing.
- `changelog/`: tracked closure records for completed non-trivial work.
- `learning/`: durable operational learnings and recurring pitfalls; not a change-history surface.

## Project-doc placement and scaffold

- Each required branch is one exactly spelled, safe, direct folder name with a trailing slash; malformed, duplicate, or unsafe declarations fail, and incidental project paths elsewhere never declare branches. Additional branches are owner docs with scope, trigger, and witness.
- A missing required project doc MUST be created first. Each root doc MUST carry the header and a `## Boundary`, then the sections below; placeholders MUST NOT ship as truth, and verification cites README Checks or deterministic manual steps:

| Branch | Root sections after Boundary | Exclusion |
|---|---|---|
| Goal | Objective, Acceptance criteria, Durable intent, Non-goals, Verification | No per-prompt or commit records. |
| Rules | Do, Don't | Reusable governance stays with its owner. |
| Architecture | Entrypoints, SSOT pointers, Authority graph, Current Summary | No task logs. |
| Data truth | Purpose, Current Summary, Change Rule, Verification | No copied values. |
| Changelog | Invariant, Field Contract, Entries | No owner truth. |
| Learning | Common pitfalls, Verification tips | No chronology. |

- A branch-local subdoc (Intent, Boundary, Invariant, Change Rule, Verification, References) MUST own one stable truth cluster that would blur its root and land with its router route in the same change; orphan subdocs and one subdoc per prompt, task, or commit are prohibited.
- Required placement: user-protected or regression-sensitive behavior -> `architecture/protected-behavior.md`; data, mapping, schema, config, path, or external field -> `data-truth/data-truth.md` or the routed data owner; closure -> `changelog/changelog.md` (`SSOT-DEC-004`), which references but never replaces each fact's owner; other facts -> their branch root doc.
- The absence of an optional leaf proves only that no record is declared there, never that no behavior or change exists elsewhere. Missing routes, orphans, and stale duplicates MUST be fixed when intent is clear, otherwise `hold: <reason>`. The project `README.md` MUST link `docs/project/project_index.md` and the constitution and has a short `## Checks` section owning verification commands.

## Headers and routers

Every Markdown doc under `docs/` except router indexes and `SKILL.md` operational bundles MUST start with:

```
---
doc_type: policy|reference|runbook|playbook|decision|generated
ssot_owner: AGENTS.md | <module path> | <workflow registry location>
update_trigger: <what change requires updating this doc>
---
```

- A docs folder is a packaged folder: its `<authority>_index.md` router (the custom entry-file exception in `SSOT-DEC-003`) is the public entrypoint and its routed children are the public members; the governance-core contract enforces the filename rule.
- Every `docs/` directory, payload directories included, MUST have a routing-only router cataloging direct children with a `Required when:` each; branch navigation MUST enter through the router, while direct references may target a routed public leaf. Narrative folders MUST expose the primary leaf `<authority>.md` (dated evidence folders `YYYY-MM-DD-<slug>/` use the `evidence` authority); skill bundles are identified by `SKILL.md`, whose frontmatter belongs to the skill format.

## Size and validation
documentation_line_limit: 300

- That declaration is the sole line-limit value; governance-core consumes it without a default, counts physical line records, and applies it to all repository Markdown. Exemptions and minification are prohibited; a split MUST follow stable subject inside the packaged folder, moving the whole responsibility, links, and consumers together and removing superseded duplication.
- Governance-core owns structural validation (line counts, required branches, routers, headers, route links, orphans), which MUST stay separate from operational validation and MUST NOT enforce closed truth-kind lists, exact subdoc names, or semantic categories; owner correctness and duplication are review decisions, and checker-green is not semantic approval.
- Under-routing is a defect and broad "all docs" routing a false-context risk; a manifest profile too broad or narrow to explain its relevance MUST be fixed before its routed authorities are relied on.
