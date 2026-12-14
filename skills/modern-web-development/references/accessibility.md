# Accessibility engineering

Use WCAG 2.2 as the conformance reference and WAI-ARIA APG as an informative pattern/keyboard guide for custom widgets. Start with HTML semantics. Accessibility is an interaction contract across browsers, input methods, settings, and assistive technologies.

## Names, roles, states, and structure

Every interactive control needs an accessible name, correct role, and current state/value. Prefer visible labels and native semantics. If an icon-only control is required, label it programmatically. Use landmarks and headings to make document structure navigable. Add ARIA only where native HTML does not already provide the behavior. A role does not create keyboard handling, focus management, or state synchronization.

For custom widgets, choose an APG pattern only if its interaction matches the design. Implement its full keyboard contract, focus model, selected/expanded state, and announcement behavior. Do not assign menu/menuitem to ordinary button groups or tabs unless the corresponding arrow-key and focus behavior is implemented.

## Keyboard, pointer, and focus

All actions must be operable by keyboard without traps. Preserve a logical tab order and visible focus indicator; do not remove outline without a stronger replacement. For composite widgets, implement a deliberate roving-tabindex or active-descendant model. Avoid positive tabindex.

When opening a dialog/popover, move focus to a meaningful location; when closing, restore it to the invoker or logical successor. After route changes, announce or focus the new page context as appropriate. If an element disappears while focused, move focus predictably. Keep visible focus from being hidden by sticky headers or overlays. Support touch, pointer, keyboard, voice control, and switch input where relevant; do not rely on hover or drag alone.

## Errors, live regions, and forms

Associate visible instructions and errors with inputs. Set aria-invalid only for invalid state, announce an error summary when useful, and keep the message in the accessibility tree. Live regions should be present or updated before content changes when timing requires it; keep announcements concise and avoid duplicate assertive updates. Ensure validation messages and async states are understandable without color or animation.

## Visual access and motion

Test text and non-text contrast against WCAG 2.2 criteria. Support zoom and reflow; ensure content remains available at 200% zoom and at 400% reflow for applicable content. Respect text scaling, forced colors, contrast preferences, color scheme, and reduced motion. Use a non-color cue for status and error. Do not make information depend on animation, sound, or color alone.

Touch target size and spacing should meet the applicable WCAG 2.2 target-size criterion or its defined exceptions. Consider reachability, accidental activation, target spacing, and device context beyond the minimum criterion. Provide captions, transcripts, and alternatives for media based on the information it conveys.

## Multimodal interfaces

Do not make a task depend on one sensory or input channel. Pair visual state with accessible text or semantics, provide captions/transcripts or other equivalent content for meaningful audio and video, and make voice, switch, keyboard, touch, and pointer input work where the product supports them. Keep updates synchronized across channels, including errors, progress, and completion. Haptics or sound may reinforce an action but must not be the only confirmation.

## Verification limits

Combine semantic/static checks, keyboard tests, browser accessibility-tree inspection, representative screen-reader testing, zoom/reflow, forced-colors, reduced-motion, and user testing where available. Automated axe/Lighthouse checks catch common defects but cannot establish full WCAG conformance or usability. Record which browsers, assistive technologies, settings, and flows were tested. A passing tool report is not an accessibility certification.

