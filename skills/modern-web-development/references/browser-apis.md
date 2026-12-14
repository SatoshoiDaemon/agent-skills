# Browser APIs and lifecycle

Browser APIs are host capabilities, not language syntax. Check secure-context, permission, user-activation, origin, lifecycle, and availability requirements separately from feature presence.

## Observers and visibility

Use IntersectionObserver for visibility thresholds and lazy work; disconnect it when no longer needed. Avoid using scroll listeners for each element when an observer expresses the condition. ResizeObserver reports element-size changes; batch writes to avoid feedback loops and the loop-limit error. MutationObserver is a last resort for observing DOM changes you do not own; disconnect it and filter records narrowly rather than watching the whole document indefinitely.

Page Visibility lets work pause when a document is hidden. Respect background throttling and page lifecycle events. Use visibilitychange for analytics flushes and pausing media or visual computation, but do not assume it fires before termination. Persist essential state incrementally and make cleanup idempotent.

## Events and input

Pointer Events provide a unified model for mouse, pen, and touch. Use pointer capture for a drag that must track beyond its initial target; handle pointercancel, lostpointercapture, page scroll, and multi-touch. Preserve browser gestures unless the interaction needs a specific touch-action value. Do not use synthetic click as the only input path or infer a single pointer type.

Bind listener lifetime through AbortController signals where supported, or remove listeners deterministically. This reduces leaks and stale callbacks. Use passive listeners for scroll/touch paths that never call preventDefault. Keep event handlers short; defer expensive work until after the immediate visual response.

## Navigation and clipboard

The Navigation API offers higher-level same-document navigation and interception for supported engines and contexts, but app routers and History API behavior remain important fallbacks. Check form submissions, hash changes, redirects, back/forward, scroll restoration, and cross-origin navigation. Do not intercept a navigation that should be a normal link.

Clipboard read/write requires a secure context and often a user gesture or permission. Request access only in response to an explicit user action, handle denial/unavailability, and provide a selectable fallback or visible result. Never silently read clipboard contents.

## Scheduler and resource ownership

Scheduler.postTask and scheduler.yield can prioritize or cooperatively yield tasks where available. As of the referenced 2026 documentation, scheduler.yield remains limited availability; feature-detect it and use a task-yield fallback appropriate to the work (for example, a MessageChannel or task scheduling strategy), not a microtask loop that prevents rendering. requestAnimationFrame is for visual work before paint, not for arbitrary background computation.

Every observer, listener, timer, animation frame, stream reader, worker, object URL, and socket has an owner and teardown path. On abort or disposal, stop callbacks and release large references. A component lifecycle should tolerate repeated mount/unmount and stale asynchronous completion.

