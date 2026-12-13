---
name: modern-web-development
description: 'Engineering guidance for modern browser platform applications: implement, debug, review, and modernize web UI, CSS, JavaScript, rendering, accessibility, compatibility, storage, networking, PWAs, and local computation.'
license: Apache-2.0
metadata:
  short-description: Modern web platform engineering
  version: "1.0.0"
---

# Modern Web Development

Use this skill for browser-side application engineering: semantic interfaces, CSS architecture, browser APIs, rendering, performance, accessibility, interoperability, offline behavior, and client-side compute. It is framework-agnostic and applies to plain HTML/CSS/JavaScript as well as React, Next.js, Vue, Svelte, and Angular. For server-only work, SEO strategy, or infrastructure, use the relevant specialization and load this skill only for browser-facing consequences.

## Start with the existing system

Inspect the repository before changing abstractions. Identify the framework and version, rendering and routing model, component and styling conventions, state/data boundaries, build target, supported browsers and WebViews, security headers, design system, and available tests. Follow established project choices unless evidence shows they prevent the requested outcome. Do not replace a library or component before tracing its callers, states, accessibility contract, and failure behavior.

## Choose a workflow

| Request | Workflow |
| --- | --- |
| Add a web capability or user-facing behavior | [Feature development](references/workflows/feature-development.md) |
| Build or change a reusable interface component | [Component implementation](references/workflows/component-implementation.md) |
| Broad modernization of existing client code | [Legacy modernization](references/workflows/legacy-modernization.md) |
| Check browser, device, or WebView support | [Compatibility audit](references/workflows/compatibility-audit.md) |
| Check keyboard, screen-reader, zoom, or WCAG behavior | [Accessibility audit](references/workflows/accessibility-audit.md) |
| Investigate slow loading, interaction, layout, or memory | [Performance diagnosis](references/workflows/performance-diagnosis.md) |
| Review a proposed or completed web change | [Code review](references/workflows/code-review.md) |
| Choose a browser API, framework feature, or dependency | [API and dependency selection](references/workflows/api-dependency-selection.md) |
| Investigate a behavior or rendering regression | [Regression investigation](references/workflows/regression-investigation.md) |
| Select SSR/CSR/SSG, state, or module boundaries | [Architecture planning](references/workflows/architecture-planning.md) |

## Make platform decisions deliberately

Prefer a native HTML, CSS, or Web API when it satisfies the functional, accessibility, compatibility, and maintenance requirements with lower total complexity. A library remains appropriate when it provides necessary behavior, browser coverage, integration, or maintained abstractions at a reasonable cost. Treat scanner output as a lead to verify, not a diagnosis.

Before adopting a modern feature, establish the product's actual browser targets and inspect current support for the exact API or syntax. Use Baseline, Browser Compatibility Data, Web Features, Browserslist, feature detection, and the project's policy together. Baseline is useful shared evidence, not the product's complete support contract. For limited or newly available support, ship a working base behavior and enhance it when supported; add a polyfill only when it is sound, maintained, and worth its download and runtime cost.

Separate ECMAScript language features, browser APIs, and runtime-specific APIs. Distinguish stable interoperable behavior from draft, origin-trial, experimental, permission-gated, secure-context-only, and hardware-dependent behavior. Recheck fast-moving information when the recommendation depends on current browser or framework versions.

## Implement and validate

Use semantic HTML and native control behavior as the base. Preserve keyboard operation, accessible names, focus, validation, zoom/reflow, system preferences, and meaningful states through responsive layouts and motion. Keep main-thread work short; select rendering, caching, concurrency, and compute strategies from measured bottlenecks and user constraints.

Validate user-observable behavior, not a prescribed DOM or implementation shape. Use the repository's test system and, when available, Chromium, Firefox, and WebKit through Playwright. Add manual keyboard, assistive-technology, zoom, and reduced-motion checks where automation cannot establish the result. Automated accessibility checks are useful defect detectors, not WCAG conformance evidence. Never claim performance improvement without comparable measurements and representative field or lab evidence.

## Load only relevant references

Read [compatibility](references/compatibility.md) for support decisions and the [capability matrix](references/capability-matrix.md) to route topic references. Load only the references required by the chosen workflow. The upstream technical guides, practical cases, and evaluation material are preserved under references/upstream/ and can be searched with normal repository tools. An optional upstream CLI is documented in [tooling and update guidance](references/modernization.md); this skill does not require it or network access.

Finish by reporting the implemented behavior, compatibility and fallback choices, accessibility and performance evidence, tests run, remaining limits, and any intentional trade-offs. If evidence is unavailable, state that precisely.

