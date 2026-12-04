---
doc_type: playbook
ssot_owner: docs/agents/playbooks/io-batch/io-batch.md
update_trigger: transformation authorization, bounded processing, or aggregation and merge integrity rules change
---

# I/O Batch Processing

Jurisdiction: transformation authorization, bounded processing, merge integrity, and the batch scaffold.

```yaml
baseline:
  interface: streaming or chunked processing over validated bounded inputs with keyed lookups
  pattern: "validate first, bounded chunks, deterministic idempotency key per unit of work, durable checkpoint, deterministic output order on a declared total-order key, per-item terminal outcome, reconciled counts"
  reason: bounded memory and deterministic order keep large runs verifiable; unbounded loads and ad hoc merges hide corruption
  exception: "a full in-memory load only when the input bound is validated as small and enforced before the read, recorded as one supersession"
```

## Rules

- Before mutation, repair, normalization, or removal, record the transformation contract, affected source identities, authorized value changes, and preservation witness; unknown values keep their originals, and an apparent data defect is not authorization.
- Read and cache only validated required ranges with recorded bounds and invalidation. Batches, chunks, and queues declare memory bounds, concurrency, ordering, timeout, cancellation, and cleanup; a full queue blocks or records an explicit drop; dropping validation or hardcoding owner-owned ranges for speed is prohibited.
- Each unit of work carries an idempotency key from its input identity (never time, index, or randomness); retries reapply by key, a resume revalidates input identity against the checkpoint (`FAILED_VALIDATION` on change), and witness drift across attempts is corruption.
- One most-deterministic backend is selected before execution; failure returns a terminal outcome, never a backend switch. Size checks use a configurable tolerance paired with content witnesses such as counts and IDs.

## Scaffold

```
- inputs, ordering, outputs, overwrite policy; owners of config, rules, runner, outcomes:
- atomic replace, idempotency key, checkpoint; queue bound and failure behavior; bottleneck evidence plan:
- acceptance: reconciled run outcomes per run-outcomes; one failure-path check executed:
```
