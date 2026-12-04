---
doc_type: policy
ssot_owner: docs/agents/governance/skills/skills.md
update_trigger: skill bundle identity, contents, or platform adapter contracts change
---

# Skills

Jurisdiction: reusable skill bundle identity, packaging, support content, source boundary, and platform adapter records.

```yaml
baseline:
  interface: the Agent Skills open-specification SKILL.md bundle (agentskills.io)
  pattern: "<skill-name>/SKILL.md with specification-conformant frontmatter plus optional scripts/, references/, assets/; one canonical source bundle under this jurisdiction, installed into runtime discovery roots by the consumer"
  reason: "one cross-vendor format read by every major agent runtime; progressive disclosure is a property of the format, not of a wrapper"
  exception: "a runtime-specific sidecar only where a verified runtime contract requires a key the specification does not define, recorded as an adapter record"
```

- Canonical bundles live at `docs/agents/governance/skills/<skill-name>/`, one level below this owner, identified by `SKILL.md`; nested bundle roots are prohibited. `<skill-name>` equals the frontmatter `name` (1-64 lowercase alphanumerics and single hyphens); a rename migrates links and installation consumers.
- `SKILL.md` exposes purpose and activation, instructions (lifecycle routed to its root owner), support files by bundle-relative path, verified platform constraints, and one deterministic verification path; `description` (1-1024 characters) leads with the activation condition, and `allowed-tools` is never the only control on destructive or external actions.
- Support files exist only for a declared need and are reachable from `SKILL.md`; generated outputs, machine-local state, and credentials are prohibited. Edit only the canonical bundle.
- Runtime limits and discovery come from the target runtime's current contract; no fallback budget or fixed ceiling is declared here.
- An adapter record (format normalization only) names the consuming platform and verified contract, the normalization and why, permission constraints, and the installation owner and verification route.
- Verification applies the specification format and README checks; structural checks never establish semantic compliance.
