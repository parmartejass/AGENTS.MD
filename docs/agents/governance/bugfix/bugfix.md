---
doc_type: policy
ssot_owner: docs/agents/governance/bugfix/bugfix.md
update_trigger: defect terminology, diagnosis sequence, RCA methods, or anti-bias evidence obligations change
---

# Bugfix

Jurisdiction: defect vocabulary, bias-resistant diagnosis workflow, RCA methods, the bugfix verification floor, and the bugfix scaffold.

## Vocabulary and biases

- Terms used without redefinition: symptom (where the defect is observed), root cause (earliest condition making the symptom inevitable), workaround (avoids the symptom, keeps the cause), patch (root-cause or symptom-level change), regression (failure introduced by the fix), blast radius (impacted modules, workflows, users).
- Hard gate against premature closure (close only after a disconfirming experiment), confirmation bias (seek breaking evidence), anchoring (not the first plausible cause), and recency bias (not the newest change without evidence). Confidence is evidence-weighted; one passing run is not evidence.

## RCA workflow

Execute in order, recording evidence at each step:

0. Define the failure: expected vs actual, inputs, environment, version, commit, impact.
1. Reproduce reliably, capturing triggering conditions when intermittent.
2. Build a minimal deterministic reproduction (MRE): fixture, command, failure signal.
3. Observe facts: traces, logs, metrics, targeted instrumentation.
4. Localize the first wrong state, not only the crash site.
5. Form a falsifiable hypothesis and 6. run a disconfirming experiment, one variable at a time.
7. State the root cause: specific, upstream, actionable.
8. Fix at the authority; a symptom-level patch follows the principles root-cause gate with justification.
9. Lock it with a regression test collected by the guard command (fails before, passes after) plus edge cases.
10. Validate system-wide with applicable suites and runtime signals.

Artifacts: the root-cause uplift record (symptom location, authority fix point, prevention change, error class prevented) and SSOT consolidation evidence when divergence caused it. Floor: MRE witness, regression test, one disconfirming edge test, one failure-path check, and a guard run.

## RCA methods

Default order for complex defects: 5 Whys, Fishbone, Pareto, root-cause fix, FMEA.

- 5 Whys: from the symptom, record why/because/evidence rows, branching on multiple sufficient causes, until an authority boundary (owner, broken contract, fix point, error class prevented) or a recorded evidence gap; five is neither required nor sufficient.
- Fishbone: candidates across people, process, technology, environment, data, policy, and measurement with evidence each; reject disconfirmed ones and trace survivors to their fix point.
- Pareto: measure frequency, severity, or cost over a defined window, rank, and select contributors above a stated threshold for authority-first RCA.
- FMEA: list adjacent failure modes, rate severity, occurrence, and detection, prioritize by the Action Priority table (never a multiplied risk number), add controls at authority boundaries, and re-evaluate residual risk.

## Scaffold

Fill once per bug, error, or regression task; it records evidence and defines no approval process.

```
- workflow; symptom observed / expected / actual; environment, version, commit
- repro inputs, command, failure signal; MRE fixture
- boundary; flow model (inputs -> transformation -> outputs); invariants to preserve
- duplicated logic or missing SSOT rule; symptom location; authority fix point; errors prevented
- authority unknown or conflicting (Y/N: stop and report); symptom-patch justification
- hypothesis; disconfirming experiment; root cause statement; RCA methods used; R and D evidence
- fix placement, owner, call sites; MRE witness; regression, disconfirming, and failure-path tests
- guard command and result; owner-doc promotion; shift-left prevention; modularity decision; security, resource, performance notes
```
