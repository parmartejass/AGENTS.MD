---
doc_type: playbook
ssot_owner: docs/agents/governance/prompt-authoring/prompt-authoring.md
update_trigger: prompt input scaffold or verification-input expectations change
---

# Prompt Authoring

Jurisdiction: the task-intent scaffold supplied to an AI coding workflow.

```text
Task type: <feature|bugfix|refactor|review>
Complete user request: <paste without dropping binding details>
Goal and acceptance evidence: <outcome and objective proof>
In scope / out of scope and non-goals: <paths, components, behavior / exclusions>
Authorized mutations and side effects: <writes, external actions, or none>
Constraints, risks, and conditions that must fail explicitly:
Carry-forward evidence (non-authoritative, with provenance): verified failures, failed attempts, known-bad assumptions, open unknowns
Repository hints (non-binding until verified, else Unknown): <paths, entrypoints, config owners>
Source boundary and task boundary: <tools and roots; sibling work not to duplicate; stop condition>
Verification intent: README.md "Checks" commands plus targeted behavior and failure-path evidence
Bugfix inputs when applicable: symptom, expected vs actual, MRE, regression fixture, disconfirming edge case, failure-path expectation
Requested output: <format, artifact, or concise summary>
```

- An inaccessible or conflicting required owner MUST be reported through Main, never substituted; the scaffold MUST NOT require the user to name owner files or separately request documentation updates, and presenting an unverified hint as authority is prohibited (it stays `Unknown`).
- Replies to the user MUST use few words and one item per line, with jurisdiction-named findings; a question to the user MUST be a jurisdiction-level choice with a named default.
- Carry-forward evidence MUST NOT grant execution or continuation authority.
