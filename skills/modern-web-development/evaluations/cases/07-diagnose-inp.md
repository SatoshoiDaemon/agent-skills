# Case 07: Diagnose poor INP

## User request
Users report that filtering a large results view feels slow. Find the cause and improve the interaction without dropping results or breaking keyboard use.

## Observable acceptance
- The agent identifies an interaction and measures its input delay, processing, and presentation phases using a trace or supported field instrumentation.
- The actual blocking work is traced to a code path; the fix addresses that work rather than adding arbitrary timeouts.
- Search/filter output remains correct, focus and keyboard input stay responsive, and stale work does not replace newer input.
- Before/after runs use equivalent build, data, device/CPU, and cache conditions.

## Validation
Record trace conditions, sample and distribution. Check repeated interactions and low-end/CPU-throttled conditions. A single lab run is not a field INP claim; report Core Web Vitals only if representative field data is available.

