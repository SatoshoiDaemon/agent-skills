# Modern JavaScript and TypeScript in the browser

## Keep platform boundaries clear

ECMAScript defines language behavior such as modules, promises, collections, structured syntax, and Intl. The browser provides host APIs such as DOM, fetch, AbortController, observers, WebSocket, and Clipboard. Node.js and other runtimes add their own APIs and may expose some web-compatible globals. Never infer browser support from Node support or TypeScript types; verify the target host and runtime version.

Use ES modules with explicit import/export. Use dynamic import for genuinely conditional or route-level code splitting; account for loading/error states and avoid creating many tiny chunks without a measured benefit. In SSR, keep browser globals behind client-only boundaries and make module initialization safe on the server.

## Async work and cancellation

Use Promise.all when every independent result is required; use allSettled for independent results where partial success matters; use race only when first-settled semantics are correct, and remember it does not cancel losing operations. Bound concurrency when fanning out many requests or jobs. Handle rejection at the boundary where recovery or user feedback is possible.

Pass AbortSignal to fetch and other APIs that accept it. Compose cancellation with AbortSignal.any() or AbortSignal.timeout() only after checking support; otherwise use a small scoped AbortController fallback. A timeout should cancel the underlying operation when possible, not just abandon its Promise. Distinguish abort from a real failure and prevent stale results from overwriting newer UI. Cancel work when a component unmounts, route changes, or the user supersedes an action.

Streams allow incremental processing; respect backpressure instead of reading an unbounded response into memory. Use TextDecoderStream or reader cancellation when appropriate and release locks. Use structuredClone for supported structured-cloneable values, not functions, DOM nodes, or arbitrary class identity. Transfer ArrayBuffers when ownership can move and copy cost matters.

## Data, time, and internationalization

Use non-mutating array methods where they improve clarity; preserve immutability at state boundaries. Map, Set, and grouping methods can express data relationships directly. Avoid reducing complex domain state into opaque callback chains.

Use Intl APIs for locale-aware dates, numbers, lists, and durations. Model absolute instants separately from calendar dates, local wall times, and recurring events. Temporal is a language-specification feature with engine availability that can differ; query status and keep a sound fallback or polyfill strategy. Date-only values must not be shifted through an unintended timezone.

## TypeScript and framework integration

Treat TypeScript declarations as a static model, not proof that an API exists at runtime. Feature-detect new DOM properties and attributes, and keep SSR-safe imports. Framework event/lifecycle semantics matter: abort listeners, clean subscriptions, and synchronize native DOM state with framework ownership. Prefer a small typed adapter over casting away meaningful errors or forking dependency declarations.

## Robustness

Validate untrusted input at trust boundaries. Use URL and URLSearchParams instead of string parsing for URLs. Avoid eval and unsafe DOM sinks; use textContent or a sanitizer-backed policy for HTML. Preserve causes when wrapping errors, classify retryable failures, and do not swallow cancellation, parse errors, or permission denials. Keep event handlers short and move costly work out of the critical input path.

