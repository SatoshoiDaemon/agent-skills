# Workflow: compatibility audit

## 1. Information needed
Gather supported desktop/mobile browsers, minimum versions or Baseline target, embedded WebViews, OS versions, build targets, secure-context/deployment constraints, and fallback policy.

## 2. Initial inspection
Read Browserslist, package/build config, feature usage, runtime guards, polyfills, HTTP headers, and existing browser tests. Locate the smallest exact feature members involved and identify implicit user-activation, permission, device, or isolation requirements.

## 3. References to load
Read compatibility.md and the topic reference for each feature. Query current Web Features/Baseline and BCD, current Browserslist data, and official release notes/specifications. Record lookup date, package data versions, and exact feature IDs.

## 4. Decision criteria
Compare support evidence to the product's policy, not only Baseline. Decide whether the feature can be baseline, newly available with enhancement, limited with fallback, polyfilled, or redesigned. Test whether fallback preserves the task and whether the extra branch/dependency is maintainable.

## 5. Implementation
Add precise CSS @supports or JavaScript feature detection where useful. Keep the base path semantic and complete. Gate permission/model/hardware-dependent work separately from API presence. Keep the fallback narrowly scoped and explain its behavior.

## 6. Validation
Test positive and negative feature branches in relevant browsers. Include Safari/iOS, Firefox, Chromium/Edge, mobile WebViews, or older versions when required. Verify behavior rather than merely checking an API global. Test secure context, denied permission, unavailable hardware, and unsupported CSS where applicable.

## 7. Limits and completion
Finish with a dated evidence matrix, exact target policy, fallback description, and tests. State if a browser/runtime is unavailable. Do not generalize Baseline to unsupported WebViews or claim all versions are covered from a single browser test.

