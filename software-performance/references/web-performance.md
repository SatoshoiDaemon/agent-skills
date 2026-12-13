# Web and browser performance

Measure loading and interaction for real user populations and device/network classes. Lab runs are repeatable diagnostics; field data shows the distribution users actually experience. Neither substitutes for the other.

## Rendering path

The browser parses HTML into DOM and CSS into CSSOM, constructs render/layout state, paints, then composites. Main-thread contention from JavaScript, style recalculation, layout, parsing, and long tasks delays input and rendering. Layout thrashing occurs when alternating writes and layout reads force repeated synchronous layout. Batch DOM writes/reads and use traces to confirm.

Bundle size affects transfer, parse, compile, and execute cost. Tree shaking, code splitting, lazy loading, and resource prioritization can reduce work but introduce requests, waterfalls, cache fragmentation, and execution timing. Preload only high-confidence critical resources; prefetch is speculative and can compete with current work. Optimize images for format, dimensions, responsive selection, decode, and priority; font loading affects layout and text paint.

Server-side rendering, client-side rendering, and streaming trade server work, first content, hydration, caching, and interaction readiness. Hydration can create a long main-thread task after apparently fast HTML. Virtualization reduces DOM work for large lists, but affects accessibility, find-in-page, layout measurement, and scroll stability. Incremental rendering and workers can move/defer work; structured cloning and worker setup cost time.

For React, reconciliation and component rendering can add work even when DOM changes are small. Use the React Profiler or browser trace to locate repeated renders and commit cost. Memoization (`memo`, `useMemo`, `useCallback`) adds comparisons, retained references, and invalidation constraints; apply it only where measured work exceeds those costs. Stable keys preserve component identity but do not make expensive render work free.

Canvas, SVG, and WebGL shift costs among JavaScript, DOM, rasterization, GPU uploads, and synchronization. Batch draw/state changes where supported, avoid unnecessary readbacks/synchronous GPU waits, and profile on target devices instead of assuming one rendering technology is faster.

## User metrics

Current Core Web Vitals are **LCP** (loading), **INP** (interaction responsiveness), and **CLS** (visual stability). Use the current web.dev thresholds and measurement method for the analysis date; thresholds and browser APIs can change. INP reflects interaction latency across a visit; lab interaction tests approximate selected scenarios only. A good LCP does not guarantee a responsive page.

Budget against frame time (about 16.7 ms for 60 Hz displays, less on higher refresh rates) while recognizing OS scheduling and browser work share that budget. Optimize the interaction/paint path actually observed. Canvas, SVG, WebGL, and DOM workloads have different bottlenecks; profile rendering and memory on target devices.

Use Chrome DevTools traces for main-thread/layout/paint analysis, Lighthouse for repeatable lab diagnostics, and field/CrUX or RUM data for real populations. Segment by device, route, cache, geography, and interaction. Do not compare lab Lighthouse scores as though they were field percentiles.
