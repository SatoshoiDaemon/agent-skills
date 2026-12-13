# Case 04: Interruptible entry and exit animation

## User request
Add a brief, subtle enter/exit transition to the existing dismissible panel. Users must be able to dismiss it immediately and use the controls predictably.

## Observable acceptance
- Open and close states remain correct even if transitions are interrupted or reversed quickly.
- The exiting panel cannot receive unintended focus or activation after dismissal.
- Focus remains logical and dismiss works while animation is running.
- Reduced-motion preference removes or substantially reduces nonessential movement.
- If @starting-style, discrete transitions, or intrinsic-size animation are unavailable, the panel still opens and closes correctly.

## Validation
Test rapid repeated open/close, keyboard dismissal, focus, reduced motion, unsupported CSS branch, and a trace on representative hardware. A property choice or class structure is not itself an acceptance criterion.

