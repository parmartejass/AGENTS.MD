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

- Sheet names, headers, statuses, folder names, prefixes, patterns, and column identifiers live in the constants owner; a literal used twice with one meaning becomes a named constant, and enum-like values and defaults live in one lightweight owner imported by validation and runtime.
- Values varying by user, machine, or environment come from the declared config authority, and business or source truth from its data authority; runtime keeps no private copy.
- Config and constant owners stay dependency-light, never import runtime or UI modules, and have no circular imports.

## Config authority package

Each created or changed config authority declares in its owner surface:

- Boundary: owning module, file, schema, or doc; owned facts; which surfaces are examples, overrides, or consumers.
- One public `ConfigManager` contract (the required role term): non-owners submit intent and consume validated snapshots or failure outcomes; parallel facades are prohibited, and a project with one live owner declares it as the `ConfigManager` instead of wrapping it.
- Location: filename from the app identity owner and one mode (installed user-config directory, or portable) shared by GUI, CLI, tests, and packaging.
- Structure and keys: an object root grouped by jurisdiction; dot-path keys with type, allowed values, required, optional, or defaultable status, defaults or migrations, a root `schema_version` with a declared maximum (above it is `FAILED_VALIDATION`), and reject or preserve-and-round-trip for unknown and deprecated keys; silent drop is prohibited.
- Types: booleans for binary facts, string enums for more modes, unit-bearing durations, paths with kind and existence requirement, homogeneous arrays, `null` only for optional state; mixed sentinels, string-encoded lists, and undeclared note keys are prohibited, and placeholders are never persisted as valid.

## Validation, defaults, and repair

- Validate type and schema for every present and required key and activation requirements of enabled groups; re-enabling revalidates dependents, and disabled or stale values never silently become workflow input.
- Defaults come only from the config owner and apply before path selection; missing or invalid required values fail or skip explicitly with key and reason; workflow gates, flags, and limits are declared keys with defaults so the operator can clear any stop by config edit.
- Loader order is declared (parse, validate, normalize, default, migrate, repair, persist) with repair scope, missing-file creation, corrupt-original quarantine, and failure outcomes; only the owner creates, normalizes, or repairs owned JSON, before workflow selection, then revalidates.
- Repair fills only defaultable keys; required-without-default values such as machine paths are never invented, only marked unconfigured so runtime use fails with `FAILED_VALIDATION` or `SKIPPED + key + reason`. Record `REPAIRED_CONFIG` or terminal `FAILED_CONFIG_REPAIR` with keys and reasons; repair writes are idempotent, follow the filesystem two-phase commit, and never repair business data.

## Consumers, live sync, and selection

- Workflows, GUI, CLI, tests, and docs consume validated snapshots or owner identifiers only and never duplicate defaults, infer values, repair config, or own config-driven rules.
- GUI controls and CLI flags submit intent through the same `ConfigManager` loader and validator; enable state derives from one snapshot; disabled controls never mutate settings; writes return a revalidated snapshot or explicit failure, and out-of-app edits reload explicitly, failing visibly on invalid JSON.
- Stage or mode selection happens after validation and defaults; runtime never infers an alternate stage, backend, or outcome.
- Witnesses: logged key, path, and reason for every mutation or failure, and deterministic checks for defaults, required-without-default failure, corrupt JSON, unknown keys, GUI/CLI parity, and idempotent no-rewrite.
