# Typography, color, and visual tokens

## Type that respects content and user settings

Use rem-based body and control sizes so browser text zoom and root sizing remain useful. Use em where a component should scale with its own font size. Fluid type can use clamp() with a readable minimum and a deliberately bounded maximum; avoid making typography depend on viewport width alone when the text column is the real constraint.

Use line-height without fixed line boxes, and size text containers by measure where appropriate. text-wrap: balance is suited to short headings; pretty and other newer wrapping controls have different goals and support. Keep a natural wrap fallback. Do not apply no-wrap to meaningful prose to preserve a screenshot.

For web fonts, subset and serve only required character ranges, use modern formats, and choose font-display according to the content role. Define robust fallback stacks and metric overrides (size-adjust, ascent-override, descent-override, line-gap-override) when they demonstrably reduce layout shifts without making fallback text unreadable. Preload only a critical font file actually used in the initial viewport; excess preloads compete with the LCP resource.

## Color system

Define semantic tokens for text, surfaces, borders, focus, status, and interaction. Keep token values consistent across light/dark schemes and forced-colors behavior. Prefer OKLCH for palette authoring when it simplifies perceptual steps, but validate actual contrast after gamut mapping and blending. color-mix() and relative color syntax can derive related states; retain a fallback when target support requires one.

Contrast requirements depend on text size, weight, UI purpose, and WCAG exceptions. Do not infer passing contrast from a palette formula. Check the rendered pair and state. Provide non-color cues such as text, icons, pattern, or shape for errors and selected states. Focus indicators must remain visible against adjacent colors and in high-contrast modes.

Use color-scheme to signal supported native control themes to the browser. Respect prefers-color-scheme by default. A user-selected theme may override it; keep that choice explicit and synchronize browser-native controls. Test forced-colors rather than assuming dark mode covers accessibility preferences. Avoid hardcoded shadows, borders, or background images that vanish or become noisy in high contrast.

## Tokens and components

Separate tokens into primitive scales and semantic aliases. Components consume semantic tokens; they should not invent unrelated values. Document ownership and supported variants. Use custom properties for runtime theme changes and inheritance. Register a property with @property only when a type, initial value, inheritance rule, or interpolable transition is valuable; registration changes semantics and needs a support check.

Keep tokens testable: verify contrast pairs, light and dark themes, forced colors, focus, disabled, invalid, hover, and selected states. Design tokens are not a reason to add a large runtime theming framework when CSS custom properties already cover the product's needs.

