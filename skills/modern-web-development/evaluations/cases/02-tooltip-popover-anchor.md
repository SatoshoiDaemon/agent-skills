# Case 02: Tooltip with Popover and Anchor Positioning

## User request
Add a concise explanation to an icon-only control. Make it discoverable on hover, keyboard focus, and touch, and keep it visible near the control at viewport edges.

## Observable acceptance
- The control has an accessible name; the tooltip description is associated without duplicating announcements.
- Pointer hover and keyboard focus reveal the explanation; touch has a discoverable way to show/dismiss it.
- The tooltip does not contain interactive controls. If content needs interaction, the implementation uses a suitable nonmodal dialog/popover pattern.
- Position stays tethered and flips or otherwise remains on-screen at edges.
- Popover and CSS Anchor Positioning may enhance the behavior when available; the fallback remains understandable and usable.

## Validation
Check name/description, hover/focus/pointer behavior, Escape/dismissal, collision at four viewport edges, reduced motion, and forced unsupported-feature branch. Do not require exact selector or markup structure.

