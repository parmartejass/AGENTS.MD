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

- Canonical bundles MUST live at `docs/agents/governance/skills/<skill-name>/`, one level below this owner, identified by `SKILL.md` (a directory without it is non-skill content); nested bundle roots are prohibited. `<skill-name>` equals the frontmatter `name` (1-64 lowercase alphanumerics and single hyphens); a rename migrates links and installation consumers.
- `SKILL.md` frontmatter MUST conform to the open specification, and its body MUST expose purpose and activation, instructions (constitutional obligations and lifecycle routed to their root owners without copying), support files by bundle-relative path, verified platform constraints with explicit unsupported outcomes, and one deterministic verification path; `description` (1-1024 characters) leads with the activation condition, and experimental `allowed-tools` MUST NOT be the only control on destructive or external actions.
- Support files may exist only for a declared need, hold conditional operational detail, and MUST be reachable from `SKILL.md`; they never replace full reads of governing sources. Generated outputs, machine-local state, and credentials are prohibited, and edits MUST target only the canonical bundle.
- Runtime limits and discovery come from the target runtime's current contract; no fallback budget or fixed ceiling is declared here.
- A runtime-specific key requires an adapter record (format normalization only) naming the consuming platform and verified contract, the normalization and why, discovered tool, sandbox, permission, and context constraints, affected bundle and documentation routes, and the installation owner and verification route.
- Verification MUST apply the specification format and README checks; structural checks MUST NOT be claimed as semantic compliance.
