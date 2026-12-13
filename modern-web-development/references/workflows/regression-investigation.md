# Workflow: regression investigation

## 1. Information needed
Capture the observed failure, first known bad release/commit, affected routes/browsers/devices, reproduction steps, expected behavior, and error/performance evidence.

## 2. Initial inspection
Reproduce against good and bad versions where possible. Inspect recent changes to DOM, CSS, data, rendering/hydration, headers, dependencies, and browser targets. Check console, network, accessibility tree, and performance trace. Identify a minimal failing case.

## 3. References to load
Load the affected platform reference and compatibility.md. Use accessibility.md, performance.md, web-security.md, or progressive-web-apps.md when the regression crosses those areas. Consult browser/framework release notes if behavior changed externally.

## 4. Decision criteria
Separate application regression from browser-specific behavior, stale data/cache, server response, permission denial, and test flakiness. Use a bisect or feature flag if it narrows cause safely. Avoid broad speculative rewrites.

## 5. Implementation
Fix the smallest responsible layer. Keep rollback safe and avoid changing browser policy or disabling security controls. If cache/version skew is involved, make recovery bounded and preserve user work.

## 6. Validation
Add or update a regression test that reproduces the user-visible failure. Run target browser and device cases, including older supported engines if relevant. Repeat navigation/unmount flows to find leaks or stale state.

## 7. Limits and completion
Complete when reproduction no longer occurs across the affected matrix and no neighboring behavior regresses. Report cause, fix, tests, and any browser vendor issue or deployment mitigation still outstanding.

