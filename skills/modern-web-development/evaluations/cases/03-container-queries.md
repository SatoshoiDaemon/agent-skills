# Case 03: Container-query responsive component

## User request
Make the same card component work in a narrow sidebar and a wide content column without adding page-specific copies.

## Observable acceptance
- The card layout responds to its own available inline size, not only viewport width.
- Text, media, controls, and focus remain usable with long content and narrow containers.
- Without container-query support, a coherent base layout remains visible and usable.
- Multiple instances can adapt independently when placed in different-sized containers.

## Validation
Render one card in narrow and wide containers at the same viewport; then vary viewport independently. Check overflow, zoom, keyboard focus, and a browser with the feature branch disabled or unavailable. Accept equivalent intrinsic layouts when they satisfy both placements.

