# Sources, provenance, and evidence classes

Last consulted: 2026-12-13 (UTC date used for this snapshot). Web platform support and draft specifications can change; use the links below to recheck a decision at implementation time.

## Upstream snapshots

| Source | Commit or version analyzed | Date | Scope |
| --- | --- | --- | --- |
| GoogleChrome/modern-web-guidance | 583b65a74d801452949eee62242c1e432b804b1e (v1.0.4) | 2026-12-07 | Agent skills, 215 packaged Markdown guide files, plugin metadata, install/search/retrieve instructions, modernization and Baseline workflows, Apache 2.0 license. |
| GoogleChrome/modern-web-guidance-src | 82b84eb46b1566ff67f47a295737f2baa563aa15 | 2026-12-12 | 280 feature entries and 210 published practical use cases as enumerated in the committed README; 256 raw guide.md files including draft and discipline material; guides, demos, expectations, tasks, graders, harness and source architecture. |
| Web Features data used by that source snapshot | web-features 3.48.0 (resolved by pnpm-lock.yaml) | 2026-12-12 snapshot | Feature identifiers, definitions, and generated Baseline status links. |
| MDN Browser Compatibility Data used by that source snapshot | @mdn/browser-compat-data 8.1.10 | 2026-12-12 snapshot | Structured compatibility records for browser APIs, HTML, CSS, JavaScript, and related web technologies. |
| Additional locked reference data | @webref/css 8.7.0; @webref/elements 2.7.1; @webref/idl 3.82.0; caniuse-lite 1.0.30001806; mdn-data 2.29.0 | 2026-12-12 snapshot | Specifications, element/IDL inventories, and compatibility data consumed by upstream tooling. These are snapshot inputs, not current compatibility guarantees. |

The upstream README and guide/evaluation files are preserved locally. The published counts describe the source README's ready/published catalog, not the number of every authored file in the repository. The raw source tree has 256 guide.md files; its build logic excludes drafts and discipline hubs from the published-use-case count.

## Official references consulted

| Source | URL | Consultation date | Scope and evidence class |
| --- | --- | --- | --- |
| Agent Skills specification | https://agentskills.io/specification | 2026-12-13 | Normative file/frontmatter rules, name/description constraints, progressive disclosure, and validation guidance. |
| Modern Web Guidance | https://developer.chrome.com/docs/modern-web-guidance/ | 2026-12-13 | Upstream project scope, installation options, guided coding and browser verification. |
| Modern Web Guidance guide catalog | https://developer.chrome.com/docs/modern-web-guidance/guides | 2026-12-13 | Published topic catalog and use-case descriptions. |
| Modern Web Guidance source and evaluation site | https://googlechrome.github.io/modern-web-guidance-src/ | 2026-12-13 | Public A/B and Playwright methodology; dashboard values are not evidence for this skill. |
| Web Platform Baseline | https://web.dev/baseline | 2026-12-13 | Baseline stages, shared browser set, and usage guidance. |
| MDN Baseline compatibility overview | https://developer.mozilla.org/en-US/docs/Glossary/Baseline/Compatibility | 2026-12-13 | Baseline scope and limits, including browsers/WebViews and assistive technology. |
| Web Features catalog | https://github.com/web-platform-dx/web-features | 2026-12-13 | Feature identifiers and structured Baseline metadata; WebDX community data. |
| MDN Browser Compatibility Data | https://github.com/mdn/browser-compat-data | 2026-12-13 | Machine-readable compatibility dataset and conventions. |
| MDN Web Docs | https://developer.mozilla.org/ | 2026-12-13 | Explanatory reference for browser behavior and APIs; informative, with BCD links where available. |
| WHATWG HTML Living Standard | https://html.spec.whatwg.org/ | 2026-12-13 | HTML semantics, forms, custom elements, event loop, navigation, workers, storage, and rendering. Living Standard; recheck revisions. |
| CSS Working Group specifications | https://drafts.csswg.org/ | 2026-12-13 | CSS behavior and status. Editor drafts are evolving work, not proof of interoperable shipping support. |
| ECMAScript specification | https://tc39.es/ecma262/ | 2026-12-13 | Language semantics, modules, promises, collections, and Temporal status as specified. |
| WCAG 2.2 Recommendation | https://www.w3.org/TR/WCAG22/ | 2026-12-13 | Accessibility success criteria and conformance requirements. |
| WAI-ARIA Authoring Practices Guide | https://www.w3.org/WAI/ARIA/apg/ | 2026-12-13 | Informative widget patterns, keyboard contracts, accessible names, and examples. |
| Playwright documentation | https://playwright.dev/docs/intro | 2026-12-13 | Browser automation, projects, and testing practice. |
| Chrome DevTools documentation | https://developer.chrome.com/docs/devtools/ | 2026-12-13 | Chrome-specific profiling and debugging instruments. |
| HTTP documentation | https://developer.mozilla.org/en-US/docs/Web/HTTP | 2026-12-13 | HTTP requests, responses, caching, and transport concepts. Consult RFC 9110/9111/9112/9113/9114 for normative HTTP semantics. |
| WebAssembly specifications | https://webassembly.org/specs/ | 2026-12-13 | Core semantics and separate JavaScript/Web API embedding specifications. |
| WebGPU specification | https://www.w3.org/TR/webgpu/ | 2026-12-13 | GPU API specification and status; capability and browser availability remain separate checks. |

## Additional official pages checked

| Source | URL | Consultation date | Scope |
| --- | --- | --- | --- |
| Web Vitals | https://web.dev/articles/vitals | 2026-12-13 | Current LCP, INP, and CLS good thresholds and p75 evaluation. |
| Largest Contentful Paint | https://web.dev/articles/lcp | 2026-12-13 | LCP phases and field segmentation. |
| Long Animation Frames | https://developer.chrome.com/docs/web-platform/long-animation-frames | 2026-12-13 | Chrome's PerformanceObserver entry and diagnostic use; browser-specific API. |
| Scheduler.yield | https://developer.mozilla.org/en-US/docs/Web/API/Scheduler/yield | 2026-12-13 | API purpose and current limited-availability status. |
| Speculation Rules | https://developer.chrome.com/docs/web-platform/implementing-speculation-rules | 2026-12-13 | Prefetch/prerender costs, activation, privacy/analytics, and measurement. |
| React Server Components | https://react.dev/reference/rsc/server-components | 2026-12-13 | Framework-specific server rendering and bundler/runtime boundary. |
| Next.js Server and Client Components | https://nextjs.org/docs/app/getting-started/server-and-client-components | 2026-12-13 | App Router behavior; version shown by docs at consultation was 16.5.1. |
| Vue SSR | https://vuejs.org/guide/scaling-up/ssr.html | 2026-12-13 | Vue-specific SSR and hydration guidance. |
| SvelteKit page options | https://svelte.dev/docs/kit/page-options | 2026-12-13 | Framework-specific SSR/CSR/prerender route settings. |
| Angular SSR | https://angular.dev/guide/ssr | 2026-12-13 | Angular hybrid server/prerender/client rendering guidance. |
| Chrome built-in AI API catalog | https://developer.chrome.com/docs/ai/built-in-apis | 2026-12-13 | Vendor API/status overview; not evidence of cross-browser support. |
| Chrome built-in AI overview | https://developer.chrome.com/docs/ai/get-started | 2026-12-13 | Model download, device/hardware, and availability constraints. |
| Chrome Prompt API | https://developer.chrome.com/docs/ai/prompt-api | 2026-12-13 | Vendor-specific LanguageModel/Prompt API guidance and model readiness. |
| Chrome Language Detection | https://developer.chrome.com/docs/ai/language-detection | 2026-12-13 | Vendor-specific capability, model readiness, and mobile/WebView limits. |
| Chrome Translator | https://developer.chrome.com/docs/ai/translator-api | 2026-12-13 | Vendor-specific capability, hardware/device limits, and permission policy. |

## Other normative specifications to consult by feature

- Fetch: https://fetch.spec.whatwg.org/
- DOM: https://dom.spec.whatwg.org/
- CSSOM: https://drafts.csswg.org/cssom/
- CSS Containment: https://drafts.csswg.org/css-contain-3/
- CSS Anchor Positioning: https://drafts.csswg.org/css-anchor-position-1/
- CSS View Transitions: https://drafts.csswg.org/css-view-transitions-2/
- Web Animations: https://www.w3.org/TR/web-animations-1/
- Web App Manifest: https://www.w3.org/TR/appmanifest/
- Service Workers: https://w3c.github.io/ServiceWorker/
- IndexedDB: https://w3c.github.io/IndexedDB/
- Web Storage: https://html.spec.whatwg.org/multipage/webstorage.html
- WebAuthn: https://www.w3.org/TR/webauthn-3/
- Web Crypto: https://www.w3.org/TR/WebCryptoAPI/
- CSP: https://www.w3.org/TR/CSP3/
- Trusted Types: https://w3c.github.io/trusted-types/dist/spec/
- COOP/COEP: https://html.spec.whatwg.org/multipage/origin.html#cross-origin-opener-policies
- Permissions Policy: https://www.w3.org/TR/permissions-policy-1/
- WebGPU: https://www.w3.org/TR/webgpu/
- WebGL: https://registry.khronos.org/webgl/specs/latest/1.0/
- HTTP semantics and caching: https://www.rfc-editor.org/rfc/rfc9110 and https://www.rfc-editor.org/rfc/rfc9111

## How to interpret sources

- Upstream-derived knowledge: the archived guides, practical examples, and evaluation artifacts from the two recorded commits. They represent those snapshots and may age.
- Specification-derived knowledge: normative or standards-track behavior. A living standard or editor draft can change; a draft does not establish cross-browser implementation.
- Compatibility data: structured but versioned observations from Web Features, BCD, and Browserslist data. Query current data for a specific target at decision time.
- Engineering recommendations: trade-offs and workflows synthesized here. They are not normative requirements unless a product requirement makes them so.
- Experimental/vendor-dependent behavior: mark origin trials, flags, vendor-only APIs, hardware-dependent features, and permission-gated behavior explicitly. Feature detection proves local API presence, not broad support, semantic equivalence, or successful permission.

