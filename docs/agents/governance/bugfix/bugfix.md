---
doc_type: policy
ssot_owner: docs/agents/governance/bugfix/bugfix.md
update_trigger: defect terminology, diagnosis sequence, RCA methods, or anti-bias evidence obligations change
---

# Bugfix

Jurisdiction: defect vocabulary, bias-resistant diagnosis workflow, RCA methods, the bugfix verification floor, and the bugfix scaffold.

## Vocabulary and biases

- Reports and reviews MUST use these terms without redefinition: symptom (where observed), root cause (earliest condition making the symptom inevitable), workaround (avoids the symptom, keeps the cause), patch (root-cause or symptom-level change), regression (failure introduced by the fix), blast radius (impacted modules, workflows, users).
- Hard gate against premature closure, confirmation bias, anchoring, and recency bias: closure requires a disconfirming experiment; treating one passing run as evidence, fixing the first plausible cause, or blaming the newest change without evidence is prohibited.

## RCA workflow

Required in order, recording evidence at each step: define expected vs actual and environment; reproduce; build a minimal deterministic reproduction (MRE); observe; localize the first wrong state; run a disconfirming experiment against a falsifiable hypothesis, one variable at a time; state the upstream root cause; fix at the authority; lock it with a regression test that fails before and passes after; validate system-wide.

Required floor: MRE witness, regression test, one disconfirming edge test, one failure-path check, a guard run, and the root-cause uplift record (symptom location, authority fix point, prevention change, error class prevented).

## RCA methods

For complex defects, in order: 5 Whys (why/because/evidence rows, each with a concrete log, trace, test, or metric, until an authority boundary or a recorded evidence gap; five is neither required nor sufficient, and the chain MUST branch on more than one sufficient cause); Fishbone (evidenced candidates per category); Pareto (rank measured frequency, severity, or cost); FMEA (rate adjacent failure modes through the Action Priority table, never a multiplied risk number).

## Scaffold

Fill once per bug, error, or regression task; it records evidence and defines no approval process.

```
- expected / actual; environment and commit; MRE fixture; authority fix point (unknown or conflicting: stop and report)
- hypothesis; disconfirming experiment; root cause; errors prevented
- regression, disconfirming, and failure-path tests; guard command and result; owner-doc promotion
```
