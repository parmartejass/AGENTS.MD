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

- Workflow boundaries and failure points MUST be logged with context (paths, sheet, row identifiers). `print()` is prohibited; modules MUST use `logger = logging.getLogger(__name__)`.
- Logging MUST be configured exactly once at the process entrypoint through `dictConfig`; redaction MUST be a configured filter applying the security rules to every record, and file sinks MUST declare rotation with bounded backups.
- Channels: INFO for run boundaries, phase summaries, counts, artifact paths, and terminal outcomes; structured events for payloads, timings, reason codes, write effects, and resource witnesses; DEBUG for deeper redacted diagnostics.
- The application's declared error owner MUST define its taxonomy (examples only: `ConfigError`, `ValidationError`, `ExcelComError`, `FileIOError`, `WorkflowError`).
- Handlers MUST catch specific exception categories (file, JSON, subprocess, library) and record context and outcome or raise a meaningful domain error; broad handlers MUST NOT hide failures, and bare `except`, `except Exception: pass`, and `except Exception: return <sentinel>` are prohibited unless the sentinel is a documented contract handled by callers.
- A branch with unresolvable config, rule, or intent authority MUST stop with `FAILED` or `SKIPPED + reason`; orchestration MUST NOT infer, duplicate, or silently default the rule.
- Witnesses: the governance-core Python-safety check flags `BARE_EXCEPT` and `SILENT_EXCEPT` and warns `EXCEPT_RETURN_LITERAL`; at runtime, one dictConfig call, a listener stopped in `finally`, and a redaction filter on every handler.
