---
doc_type: playbook
ssot_owner: docs/agents/playbooks/packaging/packaging.md
update_trigger: artifact identity, build, signing, inventory, or downgrade rules change
---

# Packaging

Jurisdiction: how the distributable artifact is built from the locked source state, and the version identity, signature, provenance, component inventory, and downgrade rules it carries.

```yaml
baseline:
  interface: one declared build command over the committed lockfile producing the distributable artifact
  pattern: "locked inputs; single build invocation; one version identity stamped into the artifact; timestamped signature; component inventory; artifact recorded in the changelog closure record"
  reason: "one command over locked inputs is the only reproducible build with checkable provenance; it avoids per-machine recipes and unverifiable artifacts"
  exception: "a developer local build for inspection only, never distributed; Record it as non-release"
```

- The version has exactly one repository source and a declared SemVer or CalVer scheme; breaking a published contract increments the major component, and a non-increasing version needs a recorded downgrade decision.
- Build timestamps derive from a recorded source date, never wall-clock; releases are never built from a dirty tree; record platform tags, minimum interpreter, and bundled license set.
- Distributed Windows executables and installers are signed with an RFC 3161 timestamp, with the signing route recorded per repository. Every release carries a machine-readable component inventory in a declared standard format and provenance (platform, revision, inputs); Python distributions use trusted publishing with attestations where supported.
- An installer declares whether downgrade is permitted and records the enabling flag.
