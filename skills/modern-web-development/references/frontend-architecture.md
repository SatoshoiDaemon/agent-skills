# Frontend architecture and rendering strategy

Choose architecture from user-visible constraints, data, deployment, and team capability. SSR, CSR, SSG, streaming, hydration, and server/client components are tools with different costs, not a maturity ladder.

## Rendering models

- CSR builds most of the interface in the browser. It supports rich interaction and simple static hosting, but initial content depends on JavaScript download/execution and client data fetching.
- SSR renders per request and can deliver content before hydration. It costs server work, cache design, and server/client environment boundaries.
- SSG renders at build time and suits content stable enough for release-based regeneration. ISR is a framework-specific regeneration/cache model; inspect its semantics rather than treating the term as universal.
- Streaming can send completed sections earlier, but ordering, error boundaries, fallback content, and hydration must preserve reading order and avoid layout shifts.
- Hydration attaches client behavior to server HTML. Ensure server and client render the same structure and locale/data assumptions; isolate unavoidable browser-only differences instead of suppressing warnings.
- Server Components and client/server module boundaries are framework-specific. React Server Components are not a general browser standard; frameworks and bundler integrations define deployment constraints.

Render the most valuable content with the least work necessary. Keep browser-specific code in client-only modules. Do not send secrets or privileged server data to client bundles. Use streaming or partial hydration only where it improves a measured or product-relevant path.

## State and data boundaries

- Local ephemeral state belongs near the interaction that owns it.
- URL state belongs in path/query/hash when it should survive reload, be shareable, or participate in navigation.
- Remote state is server-owned data with freshness, cache, mutation, retry, and invalidation rules.
- Shared client state is for data that truly crosses component boundaries and cannot be derived from URL or server state. Avoid mirroring the same fact in multiple stores.

Specify loading, empty, stale, success, error, and optimistic states. Optimistic updates need rollback/reconciliation for failures and duplicate submissions. Cancel or ignore stale requests after route/input changes. Define cache keys and invalidation ownership at the data boundary.

## Separation and components

Keep domain rules independent from view mechanics and network/storage adapters. Components should expose a stable, accessible contract and own their listeners, observers, subscriptions, and DOM state. Use a design system for recurring tokens and interaction patterns; keep one-off abstractions small. Prefer composition and native platform semantics over wrappers that obscure them.

Error boundaries, route error handling, and async rejection handling should preserve useful diagnostics and show a recoverable user state. A boundary does not catch every event callback or asynchronous error. Avoid blank fallbacks and endless loading spinners.

## Framework examples are not universal rules

React's server/client module distinction, Next.js App Router caching/revalidation, Vue SSR/hydration, SvelteKit page options and load functions, and Angular hybrid rendering each have their own versioned semantics. Read the repository's installed-version documentation before applying framework-specific guidance. Current official entry points consulted 2026-12-13:

- React Server Components: https://react.dev/reference/rsc/server-components
- Next.js Server and Client Components: https://nextjs.org/docs/app/getting-started/server-and-client-components
- Vue SSR: https://vuejs.org/guide/scaling-up/ssr.html
- SvelteKit page options: https://svelte.dev/docs/kit/page-options
- Angular SSR and hybrid rendering: https://angular.dev/guide/ssr

Keep framework guidance separate from platform guarantees. Verify production output, streaming, hydration, cache behavior, browser API boundaries, and accessible errors in the actual framework version.

