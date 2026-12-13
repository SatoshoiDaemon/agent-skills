# Case 08: Improve LCP

## User request
The landing route's main image and headline appear late. Improve the first useful render without hurting secondary routes or bandwidth use.

## Observable acceptance
- Identify the actual LCP element and separate response time, discovery delay, resource download, and render delay.
- Critical content is discoverable early; the likely LCP image is not lazy-loaded and gets appropriate fetch priority.
- Image dimensions/responsive sources and font choices do not cause avoidable layout shifts.
- Noncritical resources are not promoted in a way that competes with the LCP resource.

## Validation
Compare equivalent cold/warm lab runs and inspect the network waterfall, then check field data by device if available. Record exact conditions and LCP sample; do not claim production improvement from source changes alone.

