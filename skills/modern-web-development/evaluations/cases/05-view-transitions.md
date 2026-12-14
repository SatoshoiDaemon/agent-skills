# Case 05: View Transitions with reduced motion

## User request
Make a route or same-page state change feel continuous while preserving normal navigation and respecting the user's motion preference.

## Observable acceptance
- Navigation/state update completes whether View Transitions are supported, skipped, or interrupted.
- Back/forward, reload, direct URL, and focus context remain correct.
- Reduced-motion preference suppresses or materially reduces transition motion.
- The transition does not leave stale interactive snapshots or delay input.
- A conventional navigation/rendering path works when the API is unavailable.

## Validation
Run supported and feature-disabled paths; test browser history, focus, reduced motion, and rapid navigation. Inspect DOM behavior while snapshots animate. Accept framework coordination or non-animated alternatives that satisfy the contract.

