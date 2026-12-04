---
doc_type: policy
ssot_owner: docs/agents/governance/security/security.md
update_trigger: secret handling, redaction, injection, permission, or dependency rules change
---

# Security

Jurisdiction: secret handling, redaction, injection and transport safety, permission boundaries for repo-owned assets, and third-party dependency admission, pinning, upgrade, and scanning.

```yaml
baseline:
  interface: the operating system's user-scoped credential store reached through its native credential API
  pattern: secret retrieved at point of use by service and account name; never persisted in process environment, config, fixtures, or logs
  reason: "the OS credential store encrypts at rest under the user's own key and is scoped to the user; it avoids environment inheritance, crash-dump capture, and plaintext files"
  exception: "a CI or headless runner without a user credential store uses the runner's managed secret injection for that run only; Record the boundary"
```

## Secrets and redaction

- Secrets MUST be retrieved at runtime from the OS user-scoped credential store (process environment injection is the CI or headless-runner exception only) and MUST NOT appear in code, config, docs, prompts, hooks, fixtures, or repo-owned assets; machine-local secret files stay untracked. Secret scanning MUST cover staged changes and history; a leaked secret MUST be rotated at its issuer, and suppressing or allowlisting the finding as remediation is prohibited.
- Logs, reports, config-mutation and failure records, evidence, handoffs, and tracked docs MUST redact by default: tokens, passwords, keys, credentials, cookies, auth headers, emails, phone numbers, account IDs, and private absolute roots and user-home paths (use `<governance-root>`, `<project-root>`, `{HOME}`, or relative paths); large payloads are recorded as size, hash, or path.

## Injection, transport, and permissions

- Untrusted values MUST pass as data; building shell commands, SQL, or templates by concatenating untrusted input is prohibited. Weakening security (such as disabling TLS validation) requires recorded user risk acceptance and MUST stay confined to the safe environment the user named.
- Repo-owned server and tool definitions MUST NOT grant implicit execution permission. Reading session logs, transcripts, or user-home files requires explicit authorization of the root; implicit home or drive scans are prohibited.

## Dependencies

```yaml
baseline:
  interface: "the committed lockfile with resolved versions and per-artifact hashes (pylock.toml where the tool supports it)"
  pattern: "declared direct dependencies; resolved hashed lockfile; frozen install; vulnerability scan in checks; cooldown-gated upgrade"
  reason: "the lockfile fixes the exact installed tree and hashes check the bytes match; it avoids range-resolved installs that differ per machine and per day"
  exception: "a Recorded security upgrade may bypass the cooldown window"
```

- Adding a dependency for standard-library functionality is prohibited; a new direct dependency MUST record the baseline it supersedes, the capability gap, license class, consuming owner, and a name-confusion check before first install.
- Every runtime and development dependency MUST sit in the committed hashed lockfile, regenerated with every dependency edit; installs in checks, builds, and releases MUST be frozen, resolving at install time or importing a package absent from the lockfile is prohibited, and drift fails a check. Upgrades MUST observe the cooldown unless fixing a vulnerability whose advisory identifier is recorded; a separate provenance check MUST guard against malicious packages, since a vulnerability scanner is not that control.
