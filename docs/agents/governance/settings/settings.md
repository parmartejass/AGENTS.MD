---
doc_type: policy
ssot_owner: docs/agents/governance/settings/settings.md
update_trigger: shared settings owners, local-override rules, or hook enforcement rules change
---

# Settings

Jurisdiction: repo-owned shared platform settings placement, source boundaries, local-override limits, and deterministic hard-gate enforcement through runtime hooks declared in those payloads.

```yaml
baseline:
  interface: "each platform's native project settings file, read directly by that platform: .claude/settings.json, .codex/config.toml, .cursor/cli.json"
  pattern: "one canonical source payload per platform under this jurisdiction, byte-identical to the file the platform reads at its discovery path, installed by the consumer; no secrets in the payload; one matcher-scoped hook per hard gate"
  reason: "the platform reads its own file with no generation step, and a hook is the only mechanism that blocks an action regardless of model judgment"
  exception: none
```

## Payloads

- Canonical payloads are direct source files under `docs/agents/governance/settings/`: Claude `claude-code/settings.json`, Codex `codex/config.toml`, Cursor `cursor/cli.json`. Consumer runtime files are never repo-owned authorities.
- Payloads stay machine-parseable, route policy to its owner without restating it, preserve controlling user intent in compaction instructions, and use only keys in the platform's current published configuration reference at that scope.
- A control that must apply before the consumer trusts the folder is expressed as `deny` or `ask`; `allow` applies only after trust.
- `.claude/settings.local.json` and user-home config stay machine-local and untracked.
- A source-contract change updates this owner and the affected payload branch together.

## Hooks

- A hard gate that must hold regardless of model judgment has a hook enforcing an obligation owned by a named jurisdiction; the hook is never the only record of the rule, and session-lifecycle hooks never re-inject a source the runtime already loads.
- A blocking hook returns the runtime deny contract with a reason, is scoped by matcher (a hook on every call is prohibited), declares its timeout, and records any `updatedInput` mutation.
- Committed hooks are reviewed as executable code under the security jurisdiction; secrets are listed through `allowedEnvVars`, never literal, and `disableAllHooks` is never committed.
