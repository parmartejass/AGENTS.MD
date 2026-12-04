---
doc_type: playbook
ssot_owner: docs/agents/playbooks/config/config.md
update_trigger: config or constants centralization, validation, repair, or config-driven selection rules change
---

# Config

Jurisdiction: constants, the config authority package, validation, defaults, repair, and config-driven selection; platform settings follow the settings standard.

```yaml
baseline:
  interface: "the standard-library JSON reader (the standard-library TOML reader for a hand-edited, read-only file) over one app-owned config file"
  pattern: "one ConfigManager owner over one owner-declared config file grouped by jurisdiction; parse, validate, migrate by schema_version, default, normalize, revalidate, durable atomic write; validated snapshots to consumers"
  reason: "the standard-library parser is the direct, dependency-free interface; a settings framework or a second validator creates a parallel validation authority"
  exception: "a declarative settings library only when multi-source layering (file plus environment plus CLI) is a declared requirement, recorded as one supersession"
```

## Constants and config values

- Sheet names, headers, statuses, folder names, prefixes, patterns, and column identifiers MUST live in the constants owner; a literal used twice with one meaning MUST become a named constant, and enum-like values and defaults MUST live in one lightweight owner imported by validation and runtime (duplicated lists are prohibited).
- Values varying by user, machine, or environment MUST come from the declared config authority, and business or source truth (mappings, workbook and header truth, thresholds, machine paths, external fields) from its declared data authority; runtime MUST consume the validated owner value and keep no private copy.
- Config and constant owners MUST stay dependency-light, never import runtime or UI modules, and have no circular imports.

## Config authority package

Each created or changed config authority MUST declare in its owner surface:

- Boundary: owning module, file, schema, or doc; owned facts; which surfaces are examples, overrides, or consumers.
- One public `ConfigManager` contract (the required role term): non-owners submit intent and consume validated snapshots or failure outcomes; parallel facades are prohibited, and a project with one live owner declares it as the `ConfigManager` instead of wrapping it.
- Location: filename and runtime root derived from the app identity owner and one mode (installed user-config directory, or portable) shared by GUI, CLI, tests, and packaging; consumers MUST NOT hardcode location rules.
- Structure and keys: an object root whose top-level sections are jurisdiction groups, values that change or validate together sharing a group; dot-path keys with type, allowed values, required, optional, or defaultable status, defaults or migrations, a root `schema_version` with a declared maximum (above it is `FAILED_VALIDATION`), and reject or preserve-and-round-trip for unknown and deprecated keys; silent drop is prohibited.
- Types: booleans for binary facts, string enums for more modes, unit-bearing durations, paths with kind and existence requirement, homogeneous arrays, `null` only for optional state; mixed sentinels, string-encoded lists, and undeclared note keys are prohibited, examples live only in schema or owner metadata (GUI and CLI hints display only those), and placeholders MUST NOT be persisted as real values or treated as validation success.

## Validation, defaults, and repair

- Validation MUST cover type and schema for every present and required key and activation requirements of enabled groups; re-enabling MUST revalidate dependents, stale config MUST expose a staleness witness, and disabled or stale values MUST NOT silently become workflow input.
- Defaults MUST come only from the config owner and apply before path selection; missing or invalid required values fail or skip explicitly with key and reason; workflow gates, flags, and limits are declared keys with defaults so the operator can clear any stop by config edit.
- Loader order MUST be declared (parse, validate, normalize, default, migrate, repair, persist) with repair scope, missing-file creation, corrupt-original quarantine, and failure outcomes; only the owner creates, normalizes, or repairs owned JSON, before workflow selection, then revalidates.
- Repair MUST fill only defaultable keys and MUST NOT convert invalid runtime input into successful continuation; required-without-default values such as machine paths are never invented, only marked unconfigured so runtime use fails with `FAILED_VALIDATION` or `SKIPPED + key + reason`. Repair MUST record `REPAIRED_CONFIG` or terminal `FAILED_CONFIG_REPAIR` with keys and reasons; repair writes are idempotent, follow the filesystem two-phase commit, and never repair business data.

## Consumers, live sync, and selection

- Workflows, GUI, CLI, tests, and docs MUST consume validated snapshots or owner identifiers only and MUST NOT interpret owned config artifacts directly, duplicate defaults, infer values, repair config, or own config-driven rules.
- GUI controls and CLI flags MUST submit intent through the same `ConfigManager` loader and validator (and the same request-plan builder when planning is separate); enable state derives from one snapshot; disabled controls MUST NOT mutate settings, skip selected work, or turn invalid selected work into success; writes return a revalidated snapshot or explicit failure, and out-of-app edits reload explicitly, failing visibly on invalid JSON.
- Stage or mode selection is permitted only after validation and defaults; runtime MUST NOT infer an alternate stage, backend, or outcome.
- Required witnesses: logged key, path, and reason for every mutation or failure, and deterministic checks for defaults, required-without-default failure, corrupt JSON, unknown keys, GUI/CLI parity, and idempotent no-rewrite.
