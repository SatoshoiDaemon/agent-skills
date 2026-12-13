# Workflow: component implementation

## 1. Information needed
Identify purpose, states, inputs/outputs, reuse boundary, content, expected keyboard/touch behavior, form participation, and design-system variants. Clarify whether the component is modal, navigational, selectable, or merely presentational.

## 2. Initial inspection
Find equivalent components and their callers. Inspect semantics, styling layers/tokens, component framework lifecycle, SSR/hydration behavior, event conventions, focus utilities, and tests. Determine if a browser-native element already owns the required behavior.

## 3. References to load
Read semantic-html.md and the relevant native-ui.md or forms.md section. Load css-modern.md, responsive-layout.md, typography-and-colors.md, animations.md, accessibility.md, and compatibility.md only as the component requires. Consult APG for custom composite widgets.

## 4. Decision criteria
Prefer native controls when their interaction and presentation meet the requirement. A custom component needs a written contract for name/role/state/value, keyboard model, focus entry/exit, disabled/error behavior, responsive layout, and fallback. Use Web Components or framework components only when the reuse and ownership boundary is clear.

## 5. Implementation
Implement one source of truth for component state. Keep labels, instructions, errors, and status in semantic DOM. Use design tokens and container-aware layout. Give every observer, listener, timer, and animation a cleanup path. Keep transitions interruptible and nonessential motion reducible.

## 6. Validation
Test keyboard order and activation, focus restoration, screen-reader names/states, touch, form reset/validation, zoom/reflow, forced colors, reduced motion, and all documented component states. Run component and browser tests in the repository. Check at least one narrow and one wide container independent of viewport size.

## 7. Limits and completion
Complete when the contract works through public behavior in the supported frameworks/browsers and no required accessibility state is implicit in visual styling alone. Document any native feature or browser branch that cannot be exercised in the local environment.

