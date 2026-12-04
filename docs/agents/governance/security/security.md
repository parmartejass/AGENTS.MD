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

- Secrets never appear in code, config, docs, prompts, fixtures, or repo-owned assets; machine-local secret files and overrides stay untracked and user-owned.
- Secret scanning runs on staged changes and over full history in checks; a leaked secret is rotated at its issuer, never suppressed or allowlisted.
- Redact by default in logs, reports, evidence, handoffs, and tracked docs: `token`, `password`, `secret`, `key`, `credential`, cookies, auth headers, emails, phone numbers, account IDs, and full user-home paths (use `<governance-root>`, `<project-root>`, `{HOME}`, or relative paths). Large payloads are recorded as size, hash, or path.

## Injection, transport, and permissions

- Pass untrusted values as data; building commands, queries, or templates by concatenating untrusted input is prohibited.
- Security weakening such as disabling TLS validation requires explicit user risk acceptance, confined to the named safe environment and recorded.
- Repo-owned server and tool definitions grant no implicit execution permission; the consuming client enforces scope.
- Session logs, transcripts, and user-home files need explicit user authorization of the root; implicit home, drive, or repo-root scans are prohibited.

## Dependencies

```yaml
baseline:
  interface: "the committed lockfile with resolved versions and per-artifact hashes (pylock.toml where the tool supports it)"
  pattern: "declared direct dependencies; resolved hashed lockfile; frozen install; vulnerability scan in checks; cooldown-gated upgrade"
  reason: "the lockfile fixes the exact installed tree and hashes check the bytes match; it avoids range-resolved installs that differ per machine and per day"
  exception: "a Recorded security upgrade may bypass the cooldown window"
```

- No dependency for standard-library functionality; a new direct dependency records the superseded baseline, capability gap, license class, consuming owner, and a name-confusion check before first install.
- Every runtime and development dependency is in the committed hashed lockfile, installs are frozen, the lockfile is regenerated with every dependency edit, and drift fails a check. Importing a package absent from the lockfile is prohibited.
- Upgrades observe the cooldown window unless fixing a recorded advisory; a vulnerability scanner is not the malicious-package control, so record the separate provenance check.
