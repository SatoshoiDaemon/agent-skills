# Modern CSS and visual architecture

Use CSS as a constraint system. Start from semantic structure and intrinsic sizing; add rules for the information and behaviors the design needs rather than encoding one viewport's coordinates.

## Layout and containment

- Use Flexbox for one-dimensional alignment and distribution; use Grid for two-dimensional tracks and explicit placement. Let min-content and max-content sizes participate, then constrain overflow intentionally.
- Use Subgrid when nested items need to align to ancestor grid tracks. Confirm the support target and retain a coherent local grid fallback if required.
- Prefer intrinsic patterns such as minmax(), min(), max(), and clamp() over device-specific fixed widths. Avoid fixed heights for text-bearing regions.
- Container size queries express component behavior relative to its containing box, not the viewport. Establish a named or nearest eligible query container deliberately; container-type may create containment and stacking/layout effects.
- Style queries can branch on supported custom-property state; scroll-state queries can react to sticky or scrollable state. Both are enhancement tools whose current syntax and support must be checked. Their absence should leave the content usable.
- Use content-visibility: auto for substantial offscreen subtrees when rendering cost is real. Supply contain-intrinsic-size or equivalent size estimates to avoid placeholder shifts. Remember that skipped content can affect find-in-page, focus, accessibility-tree timing, and measurement.
- Apply containment only after understanding its effects on intrinsic sizing, positioning, stacking contexts, counters, and overflow. It is not a universal speed flag.

## Cascade and selector architecture

- Establish predictable layer order with @layer for reset, vendor/base, components, utilities, and overrides. A layered rule has lower precedence than unlayered normal author rules; define the order intentionally and keep important declarations rare.
- Use native CSS nesting when it improves locality without making selectors unexpectedly specific. Keep nested selectors shallow and inspect the expanded selector's specificity.
- Use @scope to bound rules when component ownership benefits from explicit scope. It affects selector matching, not DOM encapsulation or Shadow DOM isolation.
- Use :is() to group alternatives while inheriting the most specific argument's specificity. Use :where() for grouping with zero specificity. Use :has() for relational conditions where it removes markup coupling; keep its subject and scope narrow and verify cost in the real DOM.
- Prefer explicit state attributes/classes where they improve clarity. Do not encode application state in fragile DOM shape merely because :has() makes it possible.
- Treat custom properties as tokens and runtime inputs. Use @property when typed values, inheritance choice, or animation interpolation are needed; provide syntax, inherits, and initial-value and check browser support.

## Logical and fluid values

Use inline/block and start/end logical properties for writing-mode and direction resilience. Combine rem for user-scalable type and spacing, em for local component scaling, and viewport/container units only when the design truly follows those dimensions.

Small (svh), large (lvh), and dynamic (dvh) viewport units have different browser-chrome behavior. Pick the intended behavior, include a conventional fallback when required, and test mobile browser UI expansion, safe-area insets, keyboard display, and orientation changes. Prefer min(), max(), clamp(), calc(), and CSS math functions to keep constraints explicit.

Anchor Positioning can attach a positioned element to an anchor and try fallback positions. Treat it as an enhancement for tethered UI, not as the sole collision or accessibility strategy. Verify exact syntax, support, clipping/containing blocks, and fallback placement. See native-ui.md and compatibility.md.

## Modern color

Use color spaces according to intent. OKLCH supports perceptually-oriented palette steps; color-mix() and relative colors can derive component states. Still test the rendered colors: equal numeric changes are not guaranteed to meet a contrast target, and gamut mapping varies. Provide sRGB fallbacks when the project target requires them.

Pair theme tokens with color-scheme so browser controls match the active theme. Honor prefers-color-scheme unless the product has a clear reason to offer a user override; persist only that explicit choice. Use system colors under forced-colors where appropriate and do not suppress forced-color adjustments without a tested accessible replacement. Never communicate state with color alone.

## Scrolling and reusable components

Scroll snap should assist a natural scroll, not trap it. Choose proximity or mandatory from content and interaction evidence; support keyboard navigation and reduced motion. Use overscroll-behavior to contain scroll chaining only where expected. Style scrollbars sparingly and preserve discoverability and contrast; avoid scrollbar-width: none for content users must scroll.

Express design tokens semantically (surface, text, border, focus, spacing, type scale, motion) rather than by component-specific color names. Define ownership, fallback values, and theme variants centrally. Keep component variations explicit and accessible. Add @supports or feature detection only for a meaningful enhanced branch; it should not duplicate the base layout unnecessarily.

