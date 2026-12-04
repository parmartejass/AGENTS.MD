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
- `SKILL.md` exposes purpose and activation, routing and instructions (lifecycle routed to its root owner without copying), support files by bundle-relative path, verified platform constraints and unsupported outcomes, and one deterministic verification path. Frontmatter conforms to the specification; `description` (1-1024 characters) leads with the activation condition. `allowed-tools` is experimental and never the only control on destructive or external actions.
- Support files exist only for a declared need and are reachable from `SKILL.md`; generated outputs, machine-local state, credentials, and runtime artifacts are prohibited. Edit only the canonical bundle. References never replace full reads of governing sources.
- Runtime limits and discovery come from the target runtime's current contract; no fallback budget or fixed ceiling is declared here.
- An adapter record (format normalization only) names the consuming platform and verified contract, the normalization and why, tool, sandbox, permission, and context constraints, the installation owner and verification route, and affected routes; installation evidence goes to its project-doc owner.
- Verification applies the specification format and README checks; structural checks never establish semantic compliance.
