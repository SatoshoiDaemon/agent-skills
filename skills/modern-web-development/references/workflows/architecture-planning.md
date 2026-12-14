# Workflow: architecture planning

## 1. Information needed
Collect product requirements, expected traffic/data size, device/network constraints, personalization, SEO/indexing needs, offline expectations, team operations, and deployment/cache model.

## 2. Initial inspection
Map routes, rendering boundaries, modules, data ownership, state stores, component system, build pipeline, hydration, error boundaries, security headers, and observability. Identify what already works and what is driving the proposed change.

## 3. References to load
Read frontend-architecture.md and rendering.md. Load networking.md, storage.md, progressive-web-apps.md, workers-and-concurrency.md, performance.md, and web-security.md only where the decision affects those concerns. Consult official docs for the chosen framework/version.

## 4. Decision criteria
Compare SSR, CSR, SSG, framework-specific ISR, streaming, and hybrid rendering for latency, caching, personalization, interaction, failure, privacy, cost, and maintainability. Decide where state belongs: local, URL, remote, or shared. Keep domain, presentation, and infrastructure boundaries explicit without over-layering.

## 5. Implementation
Write the smallest architecture note or prototype that resolves uncertainty. Define module ownership, loading/error/empty/optimistic states, cache/invalidation rules, browser-only boundaries, and rollback. Preserve framework conventions when they already meet the constraints.

## 6. Validation
Validate route behavior, initial HTML, hydration, streaming order, cache correctness, error recovery, loading transitions, and client navigation. Measure critical paths and check bundle/server costs. Test no-JS or slow-JS behavior when meaningful.

## 7. Limits and completion
Complete when the decision addresses each stated constraint and a migration/test path is clear. Record assumptions, rejected options, framework-specific limits, and unresolved operations/security work. Architecture is not complete merely because a framework feature can implement it.

