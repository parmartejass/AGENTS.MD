---
doc_type: playbook
ssot_owner: docs/agents/playbooks/config/config.md
update_trigger: config or constants centralization, validation, repair, or config-driven selection rules change
---

# Config

Jurisdiction: constants centralization, the config authority package, validation, defaults, JSON repair, and config-driven workflow selection; repo-owned platform settings follow the settings standard.

```yaml
baseline:
  interface: "the standard-library JSON reader (the standard-library TOML reader for a hand-edited, read-only file) over one app-owned config file"
  pattern: "one ConfigManager owner over one owner-declared config file grouped by jurisdiction; parse, validate, migrate by schema_version, default, normalize, revalidate, durable atomic write; validated snapshots to consumers"
  reason: "the standard-library parser is the direct, dependency-free interface; a settings framework or a second validator creates a parallel validation authority"
  exception: "a declarative settings library only when multi-source layering (file plus environment plus CLI) is a declared requirement, recorded as one supersession"
```

## Constants and config values

- Sheet names, headers, statuses, folder names, prefixes, patterns, and column identifiers live in the constants owner; a literal used twice with one meaning becomes a named constant, and enum-like values and defaults live in one lightweight owner imported by validation and runtime.
- Values varying by user, machine, environment, customer, or source (timeouts, log directories, intervals, paths) come from the declared config or data authority, and business or source truth (records, portal fields, mappings, workbook and header truth, thresholds, machine paths) from its data authority; runtime keeps no private copy.
- Config and constant owners stay dependency-light, never import runtime or UI modules, and have no circular imports.

## Config authority package

Each created or changed config authority declares in its owner surface:

- Boundary: owning module, file, schema, or doc; owned facts; which surfaces are examples, overrides, or consumers.
- One public `ConfigManager` contract (the required role term; concrete design is project-derived): non-owners submit intent and consume validated snapshots, view models, or failure outcomes; parallel facades are prohibited, and a project with one live owner declares it as the `ConfigManager` instead of wrapping it.
- Identity and location: filename from the app identity owner (`<APP_NAME>.json` is only an example), runtime root, and one mode (installed in the platform user-config directory, or portable beside the executable) shared by GUI, CLI, tests, and packaging.
- Structure: an object root grouped by jurisdiction, values that change or validate together sharing a group; a flat one-field config only while nothing depends on it.
- Keys: dot-path identifiers, type, allowed values, required, optional, or defaultable, defaults or migrations, a root `schema_version` with a declared maximum (above it is `FAILED_VALIDATION`), reject or preserve-and-round-trip for unknown keys, and deprecated-key handling; silent drop is prohibited.
- Types: booleans for binary facts, string enums for more than two modes, unit-bearing durations and counts, paths with kind, root, and existence requirement, homogeneous arrays, objects for groups, `null` only for optional or cleared state; mixed sentinels and string-encoded lists are prohibited. Runtime JSON holds runtime values only (no `_note`, `example`, or `hint` keys unless declared metadata); examples live in schema, samples, or view-model metadata, and placeholders are never persisted as valid.

## Validation, defaults, and repair

- Validate type and schema for every present and required key and activation requirements of enabled groups; re-enabling revalidates dependents, and disabled or stale values never silently become workflow input.
- Defaults come only from the config owner and apply before path selection; missing or invalid required values fail or skip explicitly with key and reason; stale config exposes a staleness witness; workflow gates, flags, and limits are declared keys with defaults so the operator can clear any stop by config edit.
- Loader order is declared (parse, validate, normalize, default, migrate, repair, persist) with repair scope, missing-file creation, corrupt-original quarantine, and failure outcomes; only the owner creates, normalizes, or repairs owned JSON, before workflow selection, then revalidates.
- Repair fills only defaultable keys from declared defaults or migrations; required-without-default values such as machine paths are never invented, only marked with the owner's unconfigured marker that fails runtime use with `FAILED_VALIDATION` or `SKIPPED + key + reason`. Record `REPAIRED_CONFIG + keys/reasons` or terminal `FAILED_CONFIG_REPAIR + keys/reasons`; repair writes are deterministic, idempotent, skip normalized files, follow the filesystem two-phase commit, and never repair business data, infer rules, or turn invalid input into success.

## Consumers, live sync, and selection

- Workflows, GUI, CLI, tests, and docs consume validated snapshots or owner identifiers only and never duplicate defaults, infer values, repair config, or own config-driven rules.
- GUI controls and CLI flags submit intent through the same `ConfigManager` loader, validator, and request-plan builder; enable state derives from one snapshot; disabled controls never mutate settings, clear dependents, or skip selected work; preference writes return a revalidated snapshot or explicit failure. Out-of-app edits reload explicitly or by signature and fail visibly on invalid, stale, or partial JSON before updating controls or plans.
- Stage or mode selection happens after validation and defaults, with stage defaults in the config owner; runtime never infers an alternate stage, backend, or outcome.
- Witnesses: logged key, path, and reason for every mutation or failure, and deterministic checks for defaults, required-without-default failure, corrupt JSON, unknown and deprecated keys, activation validation, disabled-group non-execution, re-enable validation, GUI/CLI parity, reload failure visibility, idempotent no-rewrite, and path derivation.
