# Workflow: performance diagnosis

## 1. Information needed
Define the slow user action or route, target metric, affected device/network segment, field or lab evidence, expected workload, and acceptable trade-offs.

## 2. Initial inspection
Record build/release, cache state, viewport, CPU/network profile, data size, route, and sample. Capture field data and a browser Performance/Network trace. Identify whether the bottleneck is server/TTFB, resource discovery, download, JS, input delay, handler work, presentation, layout, paint, memory, or transfer.

## 3. References to load
Read performance.md and the relevant rendering.md, javascript-modern.md, workers-and-concurrency.md, storage.md, or animations.md section. Consult current Web Vitals definitions and browser DevTools docs.

## 4. Decision criteria
Choose the largest evidenced contributor. Compare expected effect, risk, complexity, and support cost. Prefer fixing the cause over hiding symptoms. Do not introduce preloads, workers, caching, or speculation without a resource budget and a way to measure waste.

## 5. Implementation
Make a bounded change and preserve a comparable baseline. Keep initial critical resources prioritized, avoid layout thrashing, yield or offload only when work warrants it, and bound memory/queues. Keep measurement instrumentation sampled and privacy-conscious.

## 6. Validation
Repeat equivalent lab runs and compare distributions, not a single best value. Recheck field data after rollout at p75 by device. Inspect INP phase, actual LCP element, CLS sources, cache behavior, and memory after repeated navigation. Test low-end device/network and cancellation/visibility behavior where applicable.

## 7. Limits and completion
Complete when the named bottleneck changes and behavior/regressions are checked. State sample, conditions, field/lab scope, and metric movement. If no comparable evidence exists, report the code change without a performance claim.

