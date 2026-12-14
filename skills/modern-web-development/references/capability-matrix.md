# Capability and reference matrix

Read only the references relevant to the task. This table maps the requested engineering surface to its maintained local guidance and best verification source.

| Capability | Local reference | Primary evidence or validation |
| --- | --- | --- |
| Baseline, BCD, Web Features, browserslist, feature detection, fallback policy | compatibility.md | Current Web Features/BCD, project Browserslist and browser policy; test every declared browser/WebView. |
| Flexbox, Grid, Subgrid, query types, cascade and selectors | css-modern.md; responsive-layout.md | CSSWG drafts/specs, MDN/BCD, computed layout at content-driven widths. |
| Tokens, typography, colors, themes, scrolling | typography-and-colors.md; css-modern.md | CSS specs, forced-colors/dark-mode emulation, contrast and zoom. |
| Transitions, animations, view transitions, scroll motion | animations.md | CSSWG/WAAPI specs, compositor trace, reduced-motion and focus checks. |
| Semantic HTML, dialog, popover, details, select, invokers, custom elements | semantic-html.md; native-ui.md | WHATWG HTML, APG, keyboard and focus assertions in real browsers. |
| Forms, autofill, credential flows, validation | forms.md | HTML/Autofill and WebAuthn specs, keyboard, browser autofill, errors. |
| ECMAScript, modules, async cancellation, observers, navigation and clipboard | javascript-modern.md; browser-apis.md | ECMA-262 for language features; WHATWG/MDN BCD for host APIs; tests in target engines. |
| Critical rendering path, SSR/CSR/SSG, hydration, streaming | rendering.md; frontend-architecture.md | Network/Performance traces, route and no-JS behavior, production build. |
| LCP, INP, CLS, TTFB, loading, JS, caches, memory | performance.md | Field data at p75 plus reproducible lab traces; Chrome DevTools/PerformanceObserver. |
| WCAG 2.2, ARIA, screen readers, keyboard, focus, reflow | accessibility.md | WCAG 2.2, APG where a custom widget exists, automated plus manual testing. |
| State boundaries, framework architecture, dependency choices | frontend-architecture.md | Existing repository design, official framework docs, behavior and bundle impact. |
| Workers, shared memory, Atomics, cancellation | workers-and-concurrency.md | Target engine tests, isolation headers, throughput and memory/battery evidence. |
| WebAssembly, Canvas, WebGL, WebGPU | wasm-and-graphics.md | Official specifications, runtime capability checks, representative device profiling. |
| Fetch, streams, WebSocket, SSE, backpressure | networking.md | Fetch/HTTP specifications and network failure/reconnect tests. |
| IndexedDB, Cache API, Storage API, OPFS, eviction, conflict handling | storage.md | WHATWG/W3C specs and quota/eviction recovery tests. |
| Installability, service worker lifecycle, offline recovery | progressive-web-apps.md | Web App Manifest/Service Worker specs and browser/OS-specific installation checks. |
| CSP, Trusted Types, CORS, isolation, WebAuthn, crypto | web-security.md | Security specifications and deployed headers; negative tests on untrusted input. |
| Language Detection, Translator, Summarizer, LanguageModel | built-in-ai.md | Current vendor documentation/spec status, permission/model readiness checks, local fallback. |
| Legacy idioms and safe migration | modernization.md | Search candidate, inspect call site, preserve behavior, compare before/after in target browsers. |
| Upstream and task-specific steps | references/workflows/*.md | Selected task procedure with explicit completion conditions. |

