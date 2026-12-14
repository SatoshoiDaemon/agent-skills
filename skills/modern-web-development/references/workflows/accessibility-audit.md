# Workflow: accessibility audit

## 1. Information needed
Identify user flows, control types, supported input and assistive technology, locales, zoom/reflow needs, required WCAG conformance level, and recent regressions.

## 2. Initial inspection
Review DOM semantics, labels, landmarks, roles/states, keyboard order, focus transitions, live updates, validation, contrast tokens, media alternatives, responsive layout, and motion preferences. Inspect browser accessibility tree and app states.

## 3. References to load
Read accessibility.md and relevant semantic-html.md, native-ui.md, forms.md, animations.md, and responsive-layout.md sections. Use WCAG 2.2 as the conformance source and APG only for matching custom widgets and keyboard contracts.

## 4. Decision criteria
Prefer native semantics and behavior. Determine whether a visual defect is also a keyboard or assistive-technology defect. Automated scans can prioritize defects but cannot prove conformance. Distinguish WCAG success criteria from APG implementation recommendations.

## 5. Implementation
Fix source semantics and focus/state behavior before adding ARIA. Keep error, busy, selected, and expanded states synchronized with visible UI. Preserve system preferences, zoom, target size, and non-color cues. Avoid adding role attributes that promise behavior not implemented.

## 6. Validation
Run automated checks, keyboard-only flows, zoom/reflow, forced colors, contrast, and reduced-motion checks. Inspect computed roles/names/states. Manually test relevant screen readers and touch or voice interaction where practical. Test validation, dialogs, route changes, and live announcements under realistic timing.

## 7. Limits and completion
Finish when each critical flow has evidence across applicable criteria and input modes. Report tools, browser/AT combinations, WCAG scope, and manual checks. Never describe an automated score as full WCAG conformance or certification.

