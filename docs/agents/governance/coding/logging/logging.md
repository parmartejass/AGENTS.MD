---
doc_type: policy
ssot_owner: docs/agents/governance/coding/logging/logging.md
update_trigger: logging channels, error taxonomy, catching policy, or silent-failure rules change
---

# Logging

Jurisdiction: logging channels, error taxonomy, explicit failure outcomes, and the catching and silent-failure rules for implementation code.

```yaml
baseline:
  interface: the Python stdlib logging package configured once through logging.config.dictConfig
  pattern: "module-level getLogger(__name__); one dictConfig at the entrypoint; QueueHandler plus QueueListener in front of a JSON-lines file sink; redaction as a filter before the formatter"
  reason: "stdlib logging is the sink every library already writes into; a parallel logging facade orphans library records and duplicates configuration authority"
  exception: "a structured-logging processor layer only when it renders through the same stdlib handlers, recorded as one supersession"
```

- Log workflow boundaries and failure points with context (paths, sheet, row identifiers). `print()` is prohibited; use `logger = logging.getLogger(__name__)`.
- Configure logging exactly once at the process entrypoint through `dictConfig`; redaction is a configured filter applying the security rules to every record, and file sinks declare rotation with bounded backups.
- Channels: INFO for run boundaries, phase summaries, counts, artifact paths, and terminal outcomes; structured events for payloads, timings, reason codes, write effects, and resource witnesses; DEBUG for deeper redacted diagnostics.
- The application's declared error owner defines its taxonomy (examples only: `ConfigError`, `ValidationError`, `ExcelComError`, `FileIOError`, `WorkflowError`).
- Catch specific exceptions, log context, and raise meaningful domain errors; bare `except`, `except Exception: pass`, and `except Exception: return <sentinel>` are prohibited unless the sentinel is a documented contract handled by callers.
- A branch with unresolvable config, rule, or intent authority stops with `FAILED` or `SKIPPED + reason`; orchestration never infers or silently defaults the rule.
- Witnesses: the governance-core Python-safety check flags `BARE_EXCEPT` and `SILENT_EXCEPT` and warns `EXCEPT_RETURN_LITERAL`; at runtime, one dictConfig call, a listener stopped in `finally`, and a redaction filter on every handler.
