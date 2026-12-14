# UI motion

UI motion should make an interaction easier to understand, make state change perceptible, or express product identity. It can also be omitted when static feedback is faster or clearer. Name the trigger, state before/after, primary property, duration range, interruption behavior and reduced alternative.

## Common transitions

- **Input acknowledgement:** immediate visual response on press, focus, selection or drag. Keep the response close to the target and do not wait for a long animation before accepting input.
- **Loading and skeletons:** distinguish indeterminate activity from measured progress. Skeletons can preserve layout and orient attention, but avoid shimmer if it adds noise or is inaccessible. Provide real progress when known; do not imply a percentage that is not measured.
- **Success and error:** connect feedback to the action and preserve the message long enough to read. Color alone is not enough; keep text, iconography and focus behavior coherent.
- **Expand/collapse:** indicate hierarchy and reveal content in a way that preserves anchor, focus and scroll position. Animate size only where layout and content reflow remain stable.
- **Navigation:** preserve spatial context when it communicates hierarchy. Crossfades are valid when relationship is weak; shared-element motion is useful when identity continuity helps. Ensure browser history and focus remain correct.
- **Drag and drop / gesture:** make the grab point, affordance, target and accepted/rejected result apparent. Let users cancel, reverse or recover from an interrupted gesture.

## Interaction model

Treat an animation as stateful and interruptible. New input may reverse, replace, retarget, finish or cancel an active animation. Choose explicitly; do not let stale completion callbacks commit the wrong state. Keep application state authoritative. For reduced motion, preserve status and cause/effect with an immediate state, short dissolve, outline/fill change, or another non-spatial cue.

Use `prefers-reduced-motion` where available and provide a product-level control when the context warrants it. Match movement to reduced viewport size and input type; avoid assuming hover, high refresh rate or pointer precision. Test keyboard focus and screen reader announcements independently from visual interpolation.

## When no animation is better

Omit movement for actions that must feel instantaneous, repeat continuously without information value, block task completion, obscure state, distract from reading, cause layout jumps, or add cost without benefit. Provide a static acknowledgement where the state change still needs to be communicated.

Further reading: `../transitions/index.md`, `../accessibility.md`, `../performance/index.md`, and `assets/patterns/catalog.md`.
