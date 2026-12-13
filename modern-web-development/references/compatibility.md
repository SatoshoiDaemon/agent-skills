# Compatibility and progressive enhancement

Compatibility is a product decision based on the supported audience and runtime, not a property inferred from a feature's age or API name. Check the exact syntax and behavior before recommending it.

## Establish the target

Inspect the project's Browserslist configuration, analytics/support policy, framework and bundler targets, deployment constraints, embedded browsers, mobile WebViews, and assistive-technology needs. Confirm the minimum supported versions with the owner when this is not written down; meanwhile document a conservative assumption and avoid silently narrowing support.

Baseline summarizes availability across a shared set of major browsers:

- Limited availability: the feature does not meet the interoperable Newly Available bar.
- Newly Available: the feature is available across the Baseline core browser set.
- Widely Available: the feature has remained in the interoperable set for roughly 30 months.

Baseline is useful vocabulary, not a complete product policy. It does not guarantee support in older releases, every embedded WebView, assistive technology, hardware, permission state, or a particular partial syntax. A Widely Available decision may still exclude the product's actual legacy target.

## Query the exact capability

1. Identify the exact property, selector, syntax, HTML attribute, event, or API method. A broad feature name can group multiple pieces that shipped at different times.
2. Query Web Features for the Baseline status and cross-references, and BCD for browser-by-browser support and partial/flag notes. Record dataset versions and date for an audit.
3. Run the project's Browserslist query against its current caniuse-lite dataset. This gives build-target information, not a promise that a runtime WebView is identical.
4. Check official release notes or specifications for known behavior differences. Verify Chrome, Firefox, Safari, and Edge separately when a behavior is critical; test iOS Safari and Android/WebView variants independently where they are product targets.
5. Check whether the API requires HTTPS/secure context, permission, transient user activation, same-origin or cross-origin isolation headers, OS integration, device hardware, or a model download.
6. Probe actual behavior in target engines. Feature detection reports presence; it does not prove that all relevant semantics or edge cases work.

Avoid copying browser-version tables into maintained guidance without a dated source. The current status can be queried at implementation time.

## Progressive enhancement

Start with content and behavior that fulfill the user task. Layer a modern feature when supported:

- CSS: use @supports for the exact property/value or selector syntax, and keep the default layout/interaction complete. CSS.supports() can gate a stylesheet or class branch at runtime.
- JavaScript: feature-detect the specific method/constructor and any required capability. Guard for SSR where window/document are absent. Handle denied permission, rejection, cancellation, and missing hardware.
- HTML: unknown attributes generally do not add native behavior. Preserve a semantic element and add a scripted enhancement only when feature detection succeeds.

The fallback should preserve the essential job, data, navigation, and operability. It need not look identical. Consider a simpler in-flow popover instead of anchored placement, a native select instead of a customizable picker, a conventional navigation path instead of View Transitions, and server or main-thread alternatives for optional compute.

## Polyfills and bundles

Use a polyfill only if the behavior can be implemented safely and equivalently, the package is maintained and trusted, it matches license/security needs, and its transfer/parse/runtime cost is justified. Rendering, permission, GPU, OS, and accessibility semantics cannot always be polyfilled correctly. Prefer redesign or feature-gated enhancement when the shim would be large or misleading.

Check that polyfills load before use, are split to unsupported targets where possible, do not introduce duplicate globals or CSP problems, and are included in support tests. A transpiler can transform syntax; it cannot provide every browser API.

## Compatibility evidence matrix

| Question | Preferred evidence | What it does not prove |
| --- | --- | --- |
| Is a named feature interoperable? | Current Web Features/Baseline data | Product target, all subfeatures, mobile/WebView behavior |
| Which browser/version supports this member? | BCD entry and browser release notes | Runtime bugs or device/permission availability |
| What syntax will the build emit? | Browserslist plus current build configuration | Runtime APIs or unconfigured WebViews |
| Is this API present here? | Runtime feature detection | Full behavior, permissions, secure context, usability |
| Does this fallback preserve the task? | Behavioral tests in supported engines | Every assistive technology or field condition |

## Updating support records

Record the feature identifier and subfeature, baseline status, BCD path/version, Browserslist query and data version, date checked, target browser/WebView matrix, fallback, and validation. Recheck limited/experimental features immediately before release and whenever the support policy or dependency data changes.

