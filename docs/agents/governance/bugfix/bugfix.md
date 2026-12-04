---
doc_type: policy
ssot_owner: docs/agents/governance/bugfix/bugfix.md
update_trigger: defect terminology, diagnosis sequence, RCA methods, or anti-bias evidence obligations change
---

# Bugfix

Jurisdiction: defect vocabulary, bias-resistant diagnosis workflow, RCA methods, the bugfix verification floor, and the bugfix scaffold.

## Vocabulary and biases

- Terms: symptom (where observed), root cause (earliest condition making the symptom inevitable), workaround (avoids the symptom, keeps the cause), patch (root-cause or symptom-level change), regression (failure introduced by the fix), blast radius (impacted modules, workflows, users).
- Hard gate against premature closure, confirmation bias, anchoring, and recency bias: close only after a disconfirming experiment; one passing run is not evidence.

## RCA workflow

In order, with evidence: define expected vs actual and environment; reproduce; build a minimal deterministic reproduction (MRE); observe; localize the first wrong state; run a disconfirming experiment against a falsifiable hypothesis, one variable at a time; state the upstream root cause; fix at the authority; lock it with a regression test that fails before and passes after; validate system-wide.

Floor: MRE witness, regression test, one disconfirming edge test, one failure-path check, a guard run, and the root-cause uplift record (symptom location, authority fix point, prevention change, error class prevented).

## RCA methods

For complex defects, in order: 5 Whys (until an authority boundary or a recorded evidence gap); Fishbone (evidenced candidates per category); Pareto (rank measured frequency, severity, or cost); FMEA (rate adjacent failure modes through the Action Priority table, never a multiplied risk number).

## Scaffold

Fill once per bug, error, or regression task; it records evidence and defines no approval process.

```
- expected / actual; environment and commit; MRE fixture; authority fix point (unknown or conflicting: stop and report)
- hypothesis; disconfirming experiment; root cause; errors prevented
- regression, disconfirming, and failure-path tests; guard command and result; owner-doc promotion
```
