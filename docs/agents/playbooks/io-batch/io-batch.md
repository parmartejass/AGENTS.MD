---
doc_type: playbook
ssot_owner: docs/agents/playbooks/io-batch/io-batch.md
update_trigger: transformation authorization, bounded processing, or aggregation and merge integrity rules change
---

# I/O Batch Processing

Jurisdiction: transformation authorization evidence, bounded processing, aggregation and merge integrity, and the batch task scaffold.

```yaml
baseline:
  interface: streaming or chunked processing over validated bounded inputs with keyed lookups
  pattern: "validate first, bounded chunks, deterministic idempotency key per unit of work, durable checkpoint, deterministic output order on a declared total-order key, per-item terminal outcome, reconciled counts"
  reason: bounded memory and deterministic order keep large runs verifiable; unbounded loads and ad hoc merges hide corruption
  exception: "a full in-memory load only when the input bound is validated as small and enforced before the read, recorded as one supersession"
```

## Rules

- Before mutation, repair, normalization, or removal, record the declared transformation contract, affected source identities, authorized value changes, and preservation witness; unresolved and unknown values keep their originals, and an apparent data defect is not authorization.
- Read and cache only validated required ranges, recording bounds, counts, cache scope, and invalidation when caching affects correctness. Batches, chunks, and queues declare memory bounds, concurrency, deterministic ordering, timeout and cancellation, and cleanup; a full queue blocks or records an explicit drop. Dropping validation or hardcoding owner-owned ranges for speed is prohibited.
- Each unit of work carries an idempotency key from its input identity (never time, index, or randomness); retries reapply by key, a resume revalidates input identity against the checkpoint (`FAILED_VALIDATION` on change), and witness drift across attempts is corruption.
- Select one most-deterministic backend before execution; an error or integrity failure returns a terminal outcome, never a backend switch. Size checks allow a configurable tolerance and pair with content witnesses such as counts and IDs.

## Scaffold

```
- inputs (formats, locations, size), ordering and dedup, outputs, overwrite policy, run report location:
- owners: constants, config, rules and validators, workflow runner (coordination only), run outcomes:
- replace strategy (temp + atomic replace, backups), idempotency key and resume, checkpoint and commit point:
- queue bound behavior, failure behavior (partial outputs, cleanup, logged reason):
- bottleneck hypothesis, minimal levers, evidence plan:
- preconditions, postconditions, failure modes:
- acceptance: run outcomes, reconciled counts, and summary per run-outcomes; one failure-path check executed:
```
