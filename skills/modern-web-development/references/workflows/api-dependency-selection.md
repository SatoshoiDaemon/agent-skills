# Workflow: API and dependency selection

## 1. Information needed
Gather the required behavior, browser matrix, device/permission constraints, bundle/runtime budget, security/privacy requirements, maintenance horizon, and deployment model.

## 2. Initial inspection
Search the repository for current implementations and dependencies. Trace transitive use, license, bundle weight, maintenance/upgrade activity, tree-shaking, SSR compatibility, and overlap with native platform behavior. Read the project's package policy.

## 3. References to load
Read compatibility.md and the relevant topic reference. Check exact Web Features/BCD data and current official API docs. For a framework abstraction, inspect the installed framework/version documentation and its browser support policy.

## 4. Decision criteria
Compare native API, existing dependency, new dependency, and simpler redesign. Score total functionality, accessibility, interoperability, runtime size, parse cost, security, maintenance, integration, and fallback burden. Keep a library when it solves meaningful requirements better than a small custom or native alternative. Do not choose by popularity alone.

## 5. Implementation
Prefer the least complex supported option that meets the whole contract. Pin and configure dependencies according to repository policy. Add only required polyfills and load them conditionally where practical. Keep feature-specific code behind a small boundary.

## 6. Validation
Inspect production bundle delta and license/security information. Test exact API behavior in target engines, SSR/build, permission failure, and fallback. Run relevant dependency audit already available in the project; do not add tooling solely to confirm an unsubstantiated claim.

## 7. Limits and completion
Complete when the choice and rejected alternatives have evidence tied to requirements and tests pass. Document compatibility, costs, maintenance owner, and any unsupported behavior. State uncertainty when package or browser data could not be verified.

