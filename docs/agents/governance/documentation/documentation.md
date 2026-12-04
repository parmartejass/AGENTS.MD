---
doc_type: policy
ssot_owner: docs/agents/governance/documentation/documentation.md
update_trigger: docs admission, placement, header, router, project-doc scaffold, line-limit, or validation-boundary rules change
---

# Documentation

Jurisdiction: docs admission, supersession, concise owner records, headers, routers, required project-doc branches and scaffold, and the structural validation boundary for all repository Markdown.

## Admission and maintenance

- Record a concise owner fact when losing it could change a future decision, with origin, basis, verification status, and re-evaluation trigger; uncertain observations state evidence and needed validation, and observed defects are never recorded as intended behavior.
- Prohibited in tracked docs: raw transcripts, routine commands, transient coordination, redundant summaries, and secret-bearing or oversized content (record a redacted statement instead).
- Agent decisions are attributed as such; silence, consensus, or a recorded choice is never an explicit user decision. Recording neither verifies a claim nor grants permission; source-owned values stay with their code, config, data, or external owner.
- Keep exactly one maintained record per fact, creating only the minimum routed owner when missing; unresolved ownership is `hold: <reason>`. Verified-behavior records cite evidence, command or artifact, version or date, and a re-verification trigger.
- Safe supersession establishes the full baseline (intent, constraints, consumers, proven behavior), preserves every required outcome, and updates the single owner with the old-to-new relationship, leaving no active superseded authority.

## Concise owner records

- Use the minimum statements, lists, or tables exposing facts, rationale, uncertainty, and evidence; essays or new status systems are prohibited. Information-preserving compression ranks first (explicit user decision 2026-10-05): the shorter of two same-information wordings replaces the longer, and useless or overburdening instructions, records, and process are removed while fundamental ones stay.
- Non-owner docs never copy mappings, defaults, tables, config values, or code mirrors unless marked as examples; they cite non-owned values by SSOT identifier and route, and a drift-prone doc tightens its `update_trigger`.

## Required project-doc branches
- `goal/`: durable project intent, objective, acceptance criteria, non-goals, and verification intent.
- `rules/`: standing project-specific do/don't rules.
- `architecture/`: architecture, authority graph, implementation rationale, and triggered protected-behavior records.
- `data-truth/`: data-truth ownership, provenance, validation, schemas, mappings, config/default/constant ownership, sample-data authority, workbook and header truth, machine paths, external field authority, and routing.
- `changelog/`: tracked closure records for completed non-trivial work.
- `learning/`: durable operational learnings and recurring pitfalls; not a change-history surface.

## Project-doc placement and scaffold

- Each required branch is one exactly spelled, safe, direct folder name with a trailing slash; malformed, duplicate, or unsafe declarations fail. Additional branches are owner docs with scope, trigger, and witness.
- A missing required project doc is created first. Each root doc carries the header and a `## Boundary`, then the sections below; placeholders never ship as truth, and verification cites README Checks or deterministic manual steps:

| Branch | Root sections after Boundary | Exclusion |
|---|---|---|
| Goal | Objective, Acceptance criteria, Durable intent, Non-goals, Verification | No per-prompt or commit records. |
| Rules | Do, Don't | Reusable governance stays with its owner. |
| Architecture | Entrypoints, SSOT pointers, Authority graph, Current Summary | No task logs. |
| Data truth | Purpose, Current Summary, Change Rule, Verification | No copied values. |
| Changelog | Invariant, Field Contract, Entries | No owner truth. |
| Learning | Common pitfalls, Verification tips | No chronology. |

- A branch-local subdoc (Intent, Boundary, Invariant, Change Rule, Verification, References) exists per stable truth cluster that would blur its root and lands with its router route; one subdoc per prompt, task, or commit is prohibited.
- Placement: user-protected or regression-sensitive behavior -> `architecture/protected-behavior.md` (absence proves nothing); data, mapping, schema, config, path, or external field -> `data-truth/data-truth.md` or the routed data owner; closure -> `changelog/changelog.md` (`SSOT-DEC-004`), which references but never replaces each fact's owner; other facts -> their branch root doc.
- Missing routes, orphans, and stale duplicates are fixed when intent is clear, otherwise `hold: <reason>`. The project `README.md` links `docs/project/project_index.md` and the constitution and has a short `## Checks` section owning verification commands.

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
- Every `docs/` directory, payload directories included, has a routing-only router cataloging direct children with a `Required when:` each; narrative folders expose the primary leaf `<authority>.md`; skill bundles are identified by `SKILL.md`, whose frontmatter belongs to the skill format.

## Size and validation
documentation_line_limit: 300

- That declaration is the sole line-limit value; governance-core consumes it without a default, counts physical line records, and applies it to all repository Markdown. No exemption or minification satisfies it; split by stable subject inside the packaged folder, moving the whole responsibility and its links together.
- Governance-core owns structural validation (line counts, required branches, routers, headers, route links, orphans), separate from operational validation, and never enforces semantic categories; owner correctness and duplication are review decisions, and checker-green is not semantic approval.
- Under-routing is a defect and broad "all docs" routing a false-context risk.
