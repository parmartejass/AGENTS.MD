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

- Canonical payloads MUST live under `docs/agents/governance/settings/`: `claude-code/settings.json`, `codex/config.toml`, `cursor/cli.json`; consumer runtime files MUST NOT become repo-owned authorities.
- Payloads MUST stay machine-parseable, route policy to its owner without restating it, and use only keys in the platform's current published configuration reference.
- A control that must apply before the consumer trusts the folder MUST be expressed as `deny` or `ask`; `allow` applies only after trust.
- `.claude/settings.local.json` and user-home config MUST stay machine-local and untracked.
- Compaction or summary instructions in payloads MUST preserve controlling user intent.
- A source-contract change MUST update this owner and the affected payload branch together.

## Hooks

- A hard gate that must hold regardless of model judgment requires a hook enforcing an obligation owned by a named jurisdiction; the hook MUST NOT be the only record of the rule.
- Every hook MUST be scoped by matcher to the calls it governs (a hook firing on every call is prohibited) and declare its timeout; a blocking hook returns the runtime deny contract with a reason, a mutating hook uses the runtime's `updatedInput` contract and records the mutation, and session-lifecycle hooks MUST NOT re-inject a source the runtime already loads.
- Committed hooks MUST be reviewed as executable code under the security jurisdiction; secrets are listed through `allowedEnvVars`, literal secrets are prohibited, and committing `disableAllHooks` is prohibited.
