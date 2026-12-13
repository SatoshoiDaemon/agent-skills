# Performance and Core Web Vitals

## Separate field data from lab data

Core Web Vitals are real-user experience metrics. Current core metrics are Largest Contentful Paint (LCP), Interaction to Next Paint (INP), and Cumulative Layout Shift (CLS). The commonly documented “good” targets are LCP ≤ 2.5 seconds, INP ≤ 200 milliseconds, and CLS ≤ 0.1, assessed at the 75th percentile. Reconfirm thresholds and definitions against current web.dev/Chrome documentation when auditing; metrics and APIs evolve.

CrUX/PageSpeed/Search Console data is field evidence over an aggregation window and may be unavailable for low-volume pages. Record whether data is URL-level or origin-level, device class, date range, percentile, and sample state. Lighthouse is a controlled lab diagnostic; a lab score is not field Core Web Vitals and cannot establish how real users experienced a page. TTFB is a useful diagnostic/response metric but is not itself a Core Web Vital.

## Diagnose by symptom and page type

- **LCP:** identify the actual largest content element, request start, server response, discovery priority, resource size, and rendering delay. Common levers include HTML response time, image format/size, responsive sources, preload only when discovery is delayed, and avoiding lazy loading the LCP resource.
- **INP:** inspect real interactions, event timing, long tasks, JavaScript work, layout/re-render cost, and third-party scripts. Optimize the measured interaction; reducing bundle size alone may not improve it.
- **CLS:** inspect layout shifts, late-loaded ads/embeds, injected UI, font swaps, and dimensions of media. Reserve layout space and use stable transitions.
- **TTFB and auxiliary timing:** investigate origin work, cache hit/miss, network path, and backend latency. Distinguish server response time from client rendering and resource waterfalls.

Also inspect render-blocking CSS/JS, code splitting, hydration cost, font delivery and fallback behavior, caching strategy, compression, image dimensions, and third-party resource cost. Make changes that improve measured user experience without breaking content, accessibility, or functionality.

## Regression validation

Compare the same route, device, test conditions, tool/version, and network profile in lab runs. Use multiple runs when lab noise matters, and state the spread rather than cherry-picking a best result. Compare field data over like-for-like windows and expect reporting delay. Tie a change to a specific metric/component and verify that no other metric or page type regressed.

Sources: [Web Vitals](https://web.dev/articles/vitals), [Core Web Vitals thresholds](https://web.dev/articles/defining-core-web-vitals-thresholds), [PageSpeed Insights data](https://developers.google.com/speed/docs/insights/v5/about), [Chrome Lighthouse overview](https://developer.chrome.com/docs/lighthouse/overview), and [Chrome UX Report](https://developer.chrome.com/docs/crux).
