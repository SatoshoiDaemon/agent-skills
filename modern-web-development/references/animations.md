# Animation and transition engineering

Motion should communicate state and continuity without delaying input, obscuring focus, or creating a motion barrier. Choose CSS transitions/animations for declarative effects, Web Animations API for runtime control, and View Transitions for snapshots of a state/navigation change. Measure before optimizing.

## Microinteractions

Use short, local feedback for direct actions such as press, selection, validation, save completion, and disclosure. Keep the state change immediate even when feedback animates; a microinteraction must not gate keyboard input, submission, navigation, or assistive-technology updates. Use a clear non-motion state cue as well, and reduce or remove nonessential motion under `prefers-reduced-motion`.

## Choose properties and mechanism

Opacity and transform often remain on the compositor, but this is not guaranteed by syntax alone. Animating width, height, top/left, margin, grid tracks, font properties, filters, shadows, or large clips can cause layout, paint, raster, or memory work. Verify with browser performance tooling on representative hardware. Avoid permanent will-change; it can consume memory and alter stacking.

Use CSS transitions for state changes driven by styles. Use keyframes for a timed sequence. Use the Web Animations API when an interaction needs explicit playback, reversal, current-time control, or cancellation. Retain the animation handle and cancel or finish it when the state changes; do not allow stale promises or callbacks to update a newer state.

For entry/exit of display:none or top-layer elements, combine the relevant discrete transition support, @starting-style, and transition-behavior: allow-discrete only when compatibility data supports it. Keep a functional non-animated state. Do not put an unsupported allow-discrete token in the transition shorthand if that causes the full shorthand to be discarded in target browsers.

interpolate-size or calc-size() can enable transitions between intrinsic and explicit sizes where supported. Use sparingly: intrinsic-size animation may trigger repeated layout. Prefer a transform/opacity effect when it produces the same clear interaction. Keep content available, non-overlapping, and focusable only in the intended state.

## View Transitions

Same-document transitions wrap a synchronous or asynchronous DOM update in document.startViewTransition(). Use stable, unique view-transition names only for elements that represent the same logical content. Avoid snapshotting sensitive or rapidly-changing content. Handle interrupted or superseded transitions and make navigation/state updates complete even if the animation is skipped.

Cross-document transitions use same-origin navigation support and CSS opt-in such as @view-transition. Treat navigation as the source of truth; a failed or unsupported transition must not block it. Test back/forward, direct navigation, reload, reduced motion, and pages without matching transition names. Framework routers may need their own coordination so captured DOM and hydration do not conflict.

A transition snapshot is not necessarily interactive DOM. Preserve focus in the live page, make controls respond during or after the transition predictably, and prevent an outgoing visual snapshot from confusing assistive technology. Never move focus to a visual pseudo-element.

## Scroll-driven animation

Scroll timelines and view timelines can link progress to scrolling without a JavaScript scroll handler. Verify the chosen scroller, axis, subject range, sticky behavior, and fallback. Do not tie essential content visibility or task completion solely to scroll motion. Avoid heavy paint properties and test reduced motion, scroll restoration, dynamic content, and nested scroll regions.

## Reduced motion and cancellation

Use prefers-reduced-motion to remove or substantially reduce nonessential movement, parallax, zooming, and long spatial transitions. Preserve state feedback using instant changes, subtle opacity, or other low-motion cues. System preference handling must be tested with the page's actual interaction.

Animations must not block dismissing a dialog, submitting a form, navigating, or changing state. Keep focus on the user's logical target; if a focused node is removed, move focus to a stable successor. For exit animation, disable interaction and expose the correct accessible state at the appropriate time; do not leave invisible controls tabbable. Cancel timers, animation frames, observers, and WAAPI animations when the component unmounts or the state is superseded.

