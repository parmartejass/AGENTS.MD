---
doc_type: playbook
ssot_owner: docs/agents/playbooks/config/config.md
update_trigger: config or constants centralization, validation, repair, or config-driven selection rules change
---

# Config

Jurisdiction: constants centralization, the config authority package, validation, defaults, JSON repair, and config-driven workflow selection. Repo-owned platform settings follow the settings standard instead.

```yaml
baseline:
  interface: "the standard-library JSON reader (the standard-library TOML reader for a hand-edited, read-only file) over one app-owned config file"
  pattern: "one ConfigManager owner over one owner-declared config file grouped by jurisdiction; parse, validate, migrate by schema_version, default, normalize, revalidate, durable atomic write; validated snapshots to consumers"
  reason: "the standard-library parser is the direct, dependency-free interface; a settings framework or a second validator creates a parallel validation authority"
  exception: "a declarative settings library only when multi-source layering (file plus environment plus CLI) is a declared requirement, recorded as one supersession"
```

## Constants and config values

- Sheet names, headers, statuses, folder names, prefixes, patterns, and column identifiers live in the constants owner; a literal used twice with one meaning becomes a named constant. Enum-like allowed values and defaults live in one lightweight owner imported by validation and runtime.
- Values varying by user, machine, environment, customer, or source (timeouts, log directories, refresh intervals, paths) come from the declared config or data authority; runtime code consumes the validated value and keeps no private copy. Business and source truth (records, portal fields, mappings, workbook and header truth, thresholds, machine paths, external fields) routes to its declared data authority, never a private constant.
- Config and constant owners stay dependency-light, never import runtime or UI modules, and have no circular imports.

## Config authority package

Each created or changed config authority declares, in its own owner surface:

- Boundary: owning module, file, schema, or doc; owned facts; which surfaces are examples, overrides, or consumers.
- One public `ConfigManager` contract (the required role term; concrete design is project-derived). Non-owners submit intent and consume validated snapshots, view models, or failure outcomes; parallel facades are prohibited, and a project with one live owner declares it as the `ConfigManager` instead of wrapping it.
- Identity and location: filename derived from the app identity owner (`<APP_NAME>.json` is only an example), runtime root, and one declared mode (installed via the platform user-config directory, or portable beside the executable) reused by GUI, CLI, tests, and packaging.
- Structure: object root grouped by jurisdiction; values that change or validate together share a group; a flat one-field config only while nothing depends on it.
- Keys: identifiers and dot-paths, type, allowed values, required, optional, or defaultable, defaults or migrations, a root `schema_version` with a declared maximum (above it returns `FAILED_VALIDATION`), reject or preserve-and-round-trip for unknown keys, and declared deprecated-key handling; silent drop is prohibited.
- Types: booleans for binary facts only, string enums for modes with more than two values, unit-bearing duration and count keys, paths with kind, root, and existence requirement, homogeneous arrays, objects for groups, `null` only for optional or cleared state; mixed sentinels and string-encoded lists are prohibited.
- Runtime JSON holds runtime values only; `_note`, `example`, or `hint` keys are prohibited unless declared non-runtime metadata. Examples live in schema, sample artifacts, or `ConfigManager` view-model metadata, and placeholders are never persisted or treated as valid.

## Validation, defaults, and repair

- Validate type and schema for every present and required key, and activation requirements when a group is enabled or selected; re-enabling revalidates dependents, and disabled or stale values never silently become workflow input.
- Defaults come only from the config owner and apply before path selection; missing or invalid required values fail or skip explicitly with key and reason. Stale config exposes a staleness witness. Workflow gates, mandatory flags, and limits are declared keys with defaults, so the operator can clear any stop by config edit.
- Loader order is declared (parse, validate, normalize, default, migrate, repair, persist), including repair scope, missing-file creation, corrupt-original quarantine, and failure outcomes. Only the owner creates, normalizes, or repairs owned JSON, before workflow selection, then revalidates.
- Repair fills only defaultable keys from declared defaults or migrations; required-without-default values such as machine paths are never invented, only marked with an owner-declared unconfigured marker that fails runtime use with `FAILED_VALIDATION` or `SKIPPED + key + reason` and pairs with owner hints.
- Record `REPAIRED_CONFIG + keys/reasons` or terminal `FAILED_CONFIG_REPAIR + keys/reasons`. Repair writes are deterministic, idempotent, and skip already-normalized files, follow the filesystem two-phase commit with explicit cleanup failure, and never repair business data, infer rules, or turn invalid input into success.

## Consumers, live sync, and selection

- Workflows, GUI, CLI, tests, and docs consume validated snapshots or owner identifiers only and never duplicate defaults, infer values, repair config, or own config-driven rules.
- GUI controls and CLI flags submit intent through the same `ConfigManager` loader, validator, and request-plan builder; enable state derives from one owner-backed snapshot; disabled controls never mutate settings, clear dependents, or skip selected work; preference writes return a revalidated snapshot or explicit failure.
- Out-of-app edits reload explicitly or by signature through the owner and fail visibly on invalid, stale, or partial JSON before updating controls or plans.
- Stage or mode selection happens only after validation and defaults, with stage defaults in the config owner; the selected stage keeps its rule owner, and runtime never infers an alternate stage, backend, or outcome.
- Witnesses: logged key, path, and reason for every mutation or failure, and deterministic checks for defaults, required-without-default failure, corrupt JSON, unknown and deprecated keys, activation validation, disabled-group non-execution, re-enable validation, GUI/CLI parity, reload failure visibility, idempotent no-rewrite, and path derivation.
