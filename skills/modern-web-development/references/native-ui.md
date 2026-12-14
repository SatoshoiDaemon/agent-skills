# Native UI, top layer, and Web Components

Start with platform widgets when they cover the user's interaction contract. Native controls bring keyboard behavior, focus handling, platform conventions, form integration, and assistive-technology semantics. Custom UI is justified when a real requirement is not met by native behavior or presentation, and its complete interaction contract can be owned and tested.

## Dialog

Use dialog for dialog content. showModal() places it in the top layer and makes the rest of the document inert; show() opens a nonmodal dialog. Give it an accessible name through a visible heading and aria-labelledby or an appropriate label. Choose initial focus based on content and risk: a static heading for long structured content, the least destructive action for consequential confirmation, or the primary field for a short task. Restore focus to the invoker or a logical successor on close.

Handle the cancel event and close paths deliberately. Escape, an explicit close control, platform back/dismiss gestures, and optional light dismissal should behave consistently with the use case. Newer closedby behavior and declarative commands need support checks; preserve the base dialog path. Do not rebuild modal focus trapping, inertness, and top-layer behavior with a generic div unless a concrete environment limitation demands it.

A dialog may stay open through asynchronous work, but keep cancellation and busy/error states visible. Do not remove the active control before focus is placed somewhere valid. Confirm that background content cannot be operated while modal, and that closing returns the user's context.

## Inert subtrees

Use the `inert` attribute or `HTMLElement.inert` for a subtree that must temporarily leave sequential focus navigation and normal user interaction, such as inactive application panels during a custom modal flow. Inert content is also excluded from the accessibility tree. Keep the inert boundary and its lifetime synchronized with the visible state, and restore the user's focus when it is removed. Prefer `showModal()` for a modal dialog because it provides modal top-layer behavior and inerts the rest of the document; do not apply `inert` to the active dialog or its ancestors.

## Popover and Anchor Positioning

The Popover API is suited to nonmodal transient content with light-dismiss or manual lifetime. Declarative popovertarget relationships reduce JavaScript and expose browser activation behavior. Choose auto, hint, or manual based on dismissal and nesting requirements; these modes are not interchangeable. A popover does not automatically become a menu, tooltip, or dialog. Give the content appropriate semantics and keyboard behavior for its actual role.

CSS Anchor Positioning can tether popovers to triggers and try fallback positions near viewport edges. It does not fix every clipping ancestor, stacking context, zoom, or mobile keyboard issue. Check support and use a readable in-flow or otherwise positioned fallback. Avoid JavaScript geometry loops unless browser behavior is insufficient.

A tooltip is brief supplemental description associated with a trigger; it should be reachable by focus and hover, remain available long enough to read, and not contain interactive controls. For interactive content, use an appropriate popover/dialog pattern instead. Support touch and keyboard, not hover alone.

## Details, select, and invoker commands

Use details/summary for disclosure where its native toggle behavior matches the design. Keep the summary's label stable and meaningful. The name attribute for mutually exclusive details has varying support and must be checked if used.

A native select remains the default for option selection, especially for forms and mobile. Customizable select and picker pseudo-elements can support richer visuals while retaining native selection behavior, but they are evolving and need current compatibility checks and a functional native fallback. Avoid a custom listbox merely for brand styling.

Invoker commands connect buttons/inputs to built-in actions such as dialog or popover behavior without custom event wiring. Verify exact supported command values, form interactions, and framework attribute handling. Unknown attributes may need framework-specific passthrough; do not remove the native feature to satisfy a type definition without investigating a safe adapter.

## Custom elements

Define an element when it has a coherent public API, lifecycle, and reuse across consumers. Keep rendering and side effects idempotent through connect/disconnect cycles. Abort listeners and observers when disconnected. Use slots intentionally and expose state through attributes/properties, not undocumented internal DOM. Use Shadow DOM when scoped styles, encapsulated implementation details, or slot composition provide real value; account for event retargeting, styling/customization APIs, form association, and focus delegation because encapsulation changes integration behavior. Light DOM is often simpler for framework-owned components. Test keyboard/focus and form behavior in each host framework. Do not create a component abstraction for a one-off element whose native behavior already fits.

