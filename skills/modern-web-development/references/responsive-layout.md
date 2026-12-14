# Responsive and adaptive layout

Responsive design follows available space, content, input modality, and user settings. A viewport breakpoint is only one possible signal.

## Build from constraints

1. Establish the content order and semantic relationships before choosing visual placement.
2. Start with an intrinsic single-column or compact layout that works at narrow widths and zoom.
3. Use Grid for two-dimensional relationships and Flexbox for a single axis. Use minmax(), auto-fit/auto-fill, min(), max(), and clamp() to make tracks adapt continuously when feasible.
4. Add viewport breakpoints only when the page composition genuinely changes. Add container queries when a component's own available space changes its arrangement independent of the page.
5. Test long labels, localization, user text scaling, empty/loading/error states, and unusually narrow or wide containers.

Avoid fixed pixel widths and heights for primary content. Set min/max constraints and allow wrapping. Use min-width: 0 and min-inline-size: 0 where flex/grid min-content sizing otherwise causes unwanted overflow. Choose overflow behavior intentionally; clipping must not hide focus rings or essential content.

## Container and grid patterns

A card reused in a sidebar and main column should respond to its container, not a guessed screen class. A query container is established by container-type or container-name/type; size containment changes layout participation, so inspect intrinsic size and stacking implications. Use container query units only inside the intended container and provide a fallback for unsupported browsers.

Subgrid can align child tracks across repeated cards or editorial rows. It is useful when shared alignment is a real design requirement; ordinary nested grids are simpler when they are not. Do not add redundant wrappers solely to satisfy a layout feature.

## Input and device adaptation

Use media queries such as hover, pointer, any-pointer, prefers-reduced-motion, prefers-contrast, forced-colors, and prefers-color-scheme to respond to user or input capabilities where support is needed. Never make hover the only way to reveal a control. Touch targets should remain usable without precision input; WCAG 2.2 target-size criteria apply according to their exceptions and context.

For mobile viewport sizing, distinguish svh (small), lvh (large), and dvh (dynamic) behavior. On full-screen layouts account for safe-area insets and virtual keyboard behavior. Do not assume visual viewport equals layout viewport. Ensure fixed/sticky controls do not obscure focused items or anchored navigation targets.

## Test matrix

- Narrow phone, typical phone, tablet, desktop, and wide desktop widths; test the actual supported device matrix where provided.
- Browser zoom at 200% and reflow at 400% of a 1280 CSS pixel viewport for WCAG 2.2 reflow checks, except content that needs two-dimensional layout.
- Portrait and landscape, text-only zoom or OS text scaling, keyboard-only navigation, touch, and reduced motion.
- Dynamic content: longer localization, validation, no results, loading, and live updates.
- CSS feature absent: base structure remains usable and no content is clipped.

Record tested dimensions and device/browser. A screenshot at one width cannot establish responsiveness or accessibility.

