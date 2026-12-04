---
doc_type: playbook
ssot_owner: docs/agents/playbooks/design-system/design-system.md
update_trigger: token set, contrast, state, keyboard, layout, conformance, or feedback-presentation decisions change
---

# Design System

Jurisdiction: the declared design token set, interaction states, keyboard and focus model, layout and DPI basis, accessibility floor, and presentation and feedback design for every user-facing surface.

```yaml
baseline:
  interface: the toolkit's native widgets styled from one DTCG-format token file (Design Tokens Format Module) as the sole source of style values
  pattern: "every color, spacing, radius, type, elevation, and duration value is a named token resolved at startup; components consume semantic aliases, never raw values; themes are alias remaps of one global set; visible state presents drained run events and the owner-backed snapshot as recorded"
  reason: "native widgets keep platform behaviour and input handling, DTCG is vendor-neutral plain JSON, and inline literals fork the visual system and make contrast unverifiable"
  exception: "a platform-owned system value consumed directly when it is the accessibility-correct value and the token records that origin; a canvas-drawn widget set requires a recorded supersession"
```

## Tokens, color, and states

- Two-layer DTCG tokens (global raw values, semantic aliases) with explicit `$type`, one base-unit spacing scale, and one type ramp with a semantic role per step.
- Text contrast 4.5:1 (3:1 at 18.66 px bold or 24 px and above); control boundaries, focus indicators, and meaning-bearing non-text 3:1, independently per theme. Color is never the only carrier of meaning.
- Every interactive component defines rest, hover, focus, pressed, selected, disabled, and error states; all are keyboard-operable in reading order, focus is never trapped, every modal defines Escape and return focus, and a visible 3:1 focus indicator is never suppressed. Pointer targets are at least 24 by 24 DIP, primary actions 44 by 44.
- Set process DPI awareness before the root window; tokens are DIP; layout stays usable at 200 percent text scale within a declared minimum window. Operator surfaces meet WCAG 2.2 AA, and an unmet criterion names its blocking platform limitation.

## Feedback

- An operator capability exposes a non-terminal surface (GUI or workbook template) bound to the same config snapshot; a terminal-only path is not complete.
- Status, progress, and results stay current and present the workflow result as recorded, with the run-outcomes vocabulary and counts verbatim. Determinate progress needs a known denominator, otherwise indeterminate; error text names what failed and the corrective action.

## Scaffold

```
- token file, semantic aliases, themes and per-theme contrast, type ramp and spacing unit:
- state definitions per component; keyboard map (tab order, Escape, return focus):
- DPI mode, minimum window, target sizes; conformance floor and unmet criteria:
- controls; where each run-outcomes summary element shows; empty state per view; cancel behavior:
```
