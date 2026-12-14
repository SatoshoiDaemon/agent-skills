# Case 11: Heavy computation in a Web Worker

## User request
A CPU-heavy local calculation blocks typing while processing a large dataset. Move the expensive part off the interface thread and let users cancel it.

## Observable acceptance
- The result matches the existing algorithm for representative inputs.
- Input, scrolling, and cancellation remain responsive during computation.
- The worker reports progress or completion usefully, handles errors, and stops obsolete work.
- Data transfer/copy cost and memory stay bounded; small inputs may still use a simpler path.
- A clear fallback works when Worker creation fails or is unavailable.

## Validation
Run a main-thread responsiveness check while computation proceeds, cancel and replace jobs, test worker errors and large input, compare result data, and inspect memory. Do not require a specific worker file structure.

