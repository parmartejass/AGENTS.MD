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

- The version MUST have exactly one repository source and a declared SemVer or CalVer scheme; breaking a published contract increments the major component, and a non-increasing version requires a recorded downgrade decision.
- Build timestamps MUST derive from a recorded source date; building a release from a dirty tree is prohibited. Target platform tags, minimum interpreter version, and the bundled license set MUST be recorded with the artifact.
- Distributed Windows executables and installers MUST be signed with an RFC 3161 timestamp, recording the signing route per repository; every release MUST carry a machine-readable component inventory and provenance (platform, revision, inputs), and Python distributions use trusted publishing where supported.
- An installer MUST declare whether downgrade is permitted and records the enabling flag.
