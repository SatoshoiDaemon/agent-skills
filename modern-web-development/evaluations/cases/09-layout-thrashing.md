# Case 09: Prevent layout thrashing

## User request
A dashboard updates the position and size of many visible items and causes visible jank. Keep the same layout and interaction while reducing forced layout work.

## Observable acceptance
- Repeated geometry reads do not interleave with DOM writes in a loop that forces repeated synchronous layout.
- Output positions and sizes match the expected layout across viewport changes.
- Visual updates remain responsive and no stale measurement is applied after resize or route change.
- An alternate batching or rendering approach is accepted if it avoids the measured thrash.

## Validation
Use a browser Performance trace to compare style/layout event count and duration under equivalent data and viewport. Also test resize and interaction behavior; code inspection alone is not performance evidence.

