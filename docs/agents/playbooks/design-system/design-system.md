---
doc_type: playbook
ssot_owner: docs/agents/playbooks/design-system/design-system.md
update_trigger: token set, contrast, state, keyboard, layout, conformance, or feedback-presentation decisions change
---

# Design System

Jurisdiction: design tokens, interaction states, keyboard and focus, layout and DPI, accessibility, and feedback presentation for every user-facing surface.

```yaml
baseline:
  interface: the toolkit's native widgets styled from one DTCG-format token file (Design Tokens Format Module) as the sole source of style values
  pattern: "every color, spacing, radius, type, elevation, and duration value is a named token resolved at startup; components consume semantic aliases, never raw values; themes are alias remaps of one global set; visible state presents drained run events and the owner-backed snapshot as recorded"
  reason: "native widgets keep platform behaviour and input handling, DTCG is vendor-neutral plain JSON, and inline literals fork the visual system and make contrast unverifiable"
  exception: "a platform-owned system value consumed directly when it is the accessibility-correct value and the token records that origin; a canvas-drawn widget set requires a recorded supersession"
```

## Tokens, color, and states

- Style values MUST come from two-layer DTCG tokens (global raw values, semantic aliases) with explicit `$type`, one base-unit spacing scale, and one type ramp with a semantic role per step.
- Required contrast per theme: text 4.5:1 (3:1 at 18.66 px bold or 24 px and above); control boundaries, focus indicators, and meaning-bearing non-text 3:1. Color MUST NOT be the only carrier of meaning; every color-coded state carries a text or shape witness.
- Interactive components MUST define rest, hover, focus, pressed, selected, disabled, and error states and be keyboard-reachable and operable; focus MUST NOT be trapped, suppressed, or obscured, and modals define Escape and return focus. Targets MUST be at least 24 by 24 DIP, primary actions 44 by 44.
- DPI awareness MUST be set before the root window; tokens are DIP; layout MUST stay usable at 200 percent text scale. Operator surfaces MUST meet WCAG 2.2 AA, and an unmet criterion names its platform limitation.

## Feedback

- An operator capability MUST expose a non-terminal surface (GUI or workbook template) bound to the same config snapshot; a terminal-only path is not complete.
- Status, progress, and results MUST present the recorded workflow result with the run-outcomes vocabulary and counts verbatim; determinate progress requires a known denominator, and unknown-duration work uses the indeterminate form without a fabricated percentage; error text names what failed and the corrective action.

## Scaffold

```
- token file, themes and contrast, states, keyboard map, DPI mode, unmet conformance criteria:
- where each run-outcomes summary element shows; empty states; cancel behavior:
```
