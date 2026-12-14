# Workflow: feature development

## 1. Information needed
Clarify the user outcome, affected routes/components, data and failure states, accessibility needs, supported browser/runtime policy, and any performance/privacy constraints. If a constraint is unknown, record a bounded assumption and ask only if it changes the implementation materially.

## 2. Initial inspection
Trace the route and current interaction through markup, state, data fetching, styling, and tests. Identify framework/version, SSR boundaries, existing controls/design tokens, dependency owners, feature flags, telemetry, and behavior to preserve.

## 3. References to load
Load the matching rows from capability-matrix.md. Read compatibility.md for browser-facing features, then the focused topic reference and feature-development or component workflow as relevant. Search preserved upstream cases by capability phrase. Verify changing support status from official current sources.

## 4. Decision criteria
Compare native HTML/CSS/Web API, the project's existing library, and a new dependency against complete behavior, interoperability, accessibility, maintainability, complexity, bundle/runtime cost, privacy, and delivery time. Choose progressive enhancement when the modern branch is optional. Keep framework-specific advice tied to the installed version.

## 5. Implementation
Make the smallest cohesive change that satisfies the requested behavior. Keep semantic base behavior usable, include loading/empty/error/cancel states, clean up listeners/observers, and avoid unrelated abstractions or rewrites. Preserve public interfaces unless the task requires a change.

## 6. Validation
Run the relevant existing unit/integration tests and production build. Validate keyboard/focus and responsive states; use Chromium, Firefox, and WebKit when available and required by the support policy. Exercise supported and unsupported feature branches. Capture a performance baseline if the feature changes a measured path.

## 7. Limits and completion
Finish when the requested behavior is observable, existing behavior still works, the target browser policy is met, and relevant tests pass. Report assumptions, unsupported branches, unrun browsers, and any remaining product/security decisions. Do not claim an unmeasured metric improvement.

