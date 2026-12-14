# Rendering, loading, and delivery

Rendering is the full path from navigation and server response through HTML parsing, CSS/style calculation, layout, paint, compositing, and user-visible update. Optimize the bottleneck visible in traces, not a fashionable implementation pattern.

## Critical rendering path

Deliver useful HTML and critical styles early. Avoid a render-blocking stylesheet or script when it is not needed for first content. Use async/defer or module loading according to execution dependencies. Keep initial JavaScript small enough to parse and execute before the user needs it. CSS/JS bundling changes should be tested in the production build.

Reserve layout space with image width/height, aspect-ratio, and predictable font metrics. Set loading=lazy for offscreen images/iframes, not the likely LCP image or content immediately visible. Use responsive images with srcset/sizes or picture sources; compress and resize to expected display density. Choose decoding and fetchpriority by measured criticality. Avoid preloading resources that are not used on the current route.

Resource hints have different costs: dns-prefetch resolves names, preconnect also opens connections, preload fetches a known critical resource, prefetch fetches a likely future resource, and prerender can execute a future page in advance. Scope hints narrowly. Validate credentials, CORS mode, destination and URL so a preload is reused rather than duplicated. Speculation Rules can prefetch/prerender eligible navigation targets, but may waste bandwidth, memory, server work, analytics, or expose stale personalized state. Start conservatively and measure activation and waste.

## Code delivery

Use route/component code splitting where it avoids loading meaningful unused code. Keep shared dependencies from being duplicated across chunks and ensure loading failures have a recovery path. Tree shaking relies on static module structure and package side-effect metadata; verify production output and avoid marking side-effectful modules as pure incorrectly. Analyze compressed and parsed bundle size, not only source size.

Use HTTP caching intentionally: content-hashed immutable assets can have long freshness, while HTML and mutable manifests need revalidation or short freshness. Set correct Cache-Control, validators, Vary, and CDN behavior. Do not cache user-specific responses publicly. Service Worker Cache API is separate from the HTTP cache and requires its own versioning/eviction strategy.

## Server/client rendering choices

SSR sends HTML from a request; SSG emits HTML at build time; ISR is a framework-specific incremental regeneration model; CSR constructs interface in the client. Streaming sends partial output as available; hydration attaches client behavior to server markup. Each approach has SEO, time-to-first-content, personalization, caching, complexity, and failure trade-offs; see frontend-architecture.md.

Inspect response headers and markup before attributing a slow page to JavaScript. Use browser Network and Performance panels to identify server delay, critical resources, parse/evaluate work, style/layout, image decode, paint, and long tasks. Compare cold/warm cache and real network conditions.

