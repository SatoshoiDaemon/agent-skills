# Performance engineering and diagnosis

Performance claims require evidence. Define the user-facing metric, page/action, device/network segment, baseline period, sample, and comparison before changing code.

## Core Web Vitals and complementary signals

Current good thresholds are evaluated at the 75th percentile, segmented by mobile and desktop:

- LCP: 2.5 seconds or less.
- INP: 200 milliseconds or less.
- CLS: 0.1 or less.

These thresholds and metric definitions can change; verify the current Web Vitals documentation when setting a target. TTFB helps diagnose the server/edge and response path but is not itself a Core Web Vital. FCP, navigation/resource timing, long tasks, long animation frames, memory, error rate, and interaction-specific timing help explain causes.

Field data (RUM or CrUX) shows real users across devices and variability; lab runs are controlled and repeatable for diagnosing causes. A lab pass cannot prove field improvement. Do not mix route, device, sample window, or cache conditions in a comparison.

## Diagnose from trace to cause

1. Reproduce the slow route or interaction with realistic data, viewport, CPU/network conditions, and cache state.
2. Capture a browser Performance trace and inspect the main-thread flame chart, input delay, event processing, style/layout, paint, compositing, image decode, JS parse/evaluation, and network waterfall.
3. For INP, identify which interaction and phase is slow: input delay, processing time, or presentation delay. Check event handlers, style recalculation, synchronous framework updates, and queued tasks.
4. For LCP, identify the actual element and separate TTFB, resource discovery/delay, download, and render delay. Make the element/resource discoverable early and give it appropriate priority. Do not lazy-load an above-the-fold LCP candidate.
5. For CLS, find layout-shift sources and reserve dimensions for media, ads, embeds, fonts, and async content. Do not hide a shift by moving content after load.
6. For memory, take comparable heap snapshots, look for retained detached DOM, listeners, observers, closures, caches, object URLs, and unbounded data. Repeat after route changes and teardown.

## Scheduling and layout

The event loop runs tasks, then microtasks, then rendering opportunities. A long microtask chain can starve input and paint even if each Promise callback is short. Tasks around 50 ms or longer can block responsiveness. The Long Animation Frames API and PerformanceObserver can identify slow rendering frames where supported; guard entry types and avoid shipping high-volume telemetry by default.

Batch DOM reads before writes. Interleaving geometry reads such as getBoundingClientRect/offsetWidth with writes can force repeated synchronous style/layout (layout thrashing). Use one read phase, compute in memory, then one write phase. Use requestAnimationFrame for visual writes; it does not make expensive work cheap.

Break nonurgent loops into bounded chunks and yield between them. Scheduler API postTask/yield offers priorities and cooperative yielding where implemented, but is not universally available; detect it and keep a fallback. Workerize CPU-heavy pure computation when profiling shows the transfer and coordination overhead is lower than the main-thread cost.

## Loading, bundles, and caches

- Prioritize the actual critical resource with fetchpriority, preload, or early HTML discovery only after inspecting the waterfall. Incorrect priority steals bandwidth from the true LCP candidate.
- Lazy-load only noncritical offscreen images/media and defer nonessential scripts. Code split by meaningful route/feature, then inspect parse/evaluate cost and chunk duplication.
- Resize, encode, and serve responsive images; subset variable fonts and preload only required critical faces.
- Use Speculation Rules conservatively with analytics/privacy and memory/server costs accounted for.
- Verify HTTP cache headers and CDN behavior; service-worker cache policy must handle version skew, opaque responses, quota, and old clients.

## Measurement

Use PerformanceObserver with buffered entries where useful and catch unsupported entry types. Keep telemetry privacy-conscious, sampled, bounded, and useful. Establish before/after runs with equivalent builds and conditions. Report the distribution and sample size, not a single fastest run. If only a code inspection or local trace exists, describe it as such and do not claim a production metric improved.

