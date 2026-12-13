# Semantic HTML and document structure

HTML carries behavior and meaning across browsers, assistive technology, autofill, search, translation, and no-script conditions. Choose elements by their native contract rather than their visual appearance.

## Structure and names

Use header, nav, main, footer, search, article, section, figure, and lists according to their semantics. Give each landmark a useful accessible name when a page contains multiple landmarks of the same type. Maintain a logical heading hierarchy based on document structure, not font size. Use a button for an in-page action and an anchor for navigation. Give icon-only controls an accessible name and expose state such as expanded, pressed, or selected only when it is meaningful.

Prefer native input, select, textarea, button, output, progress, meter, details/summary, and table semantics. Use table headers, scope, captions, and row/column relationships for data tables. Do not use ARIA to recreate semantics already provided by native HTML. A role can replace a native role and lose native behavior; ARIA does not implement keyboard interaction for you.

For images, choose alt text by purpose: describe meaningful information, use empty alt for purely decorative images, and avoid repeating adjacent text. Use picture/srcset/sizes for art direction and resolution selection. Supply intrinsic dimensions or aspect-ratio to reserve space. A video or audio control needs captions, transcripts, or alternatives appropriate to its content; native controls are often the most interoperable default.

## Custom elements and Shadow DOM

Use Custom Elements when a reusable browser-level component needs encapsulated lifecycle and integration across frameworks. Use Shadow DOM when style/DOM encapsulation is useful, while explicitly managing slots, accessible names, focus, form participation, and event retargeting. Shadow DOM is not a security boundary. Keep custom elements progressively usable when possible, and consider declarative shadow DOM for server-rendered components only after checking support and hydration behavior.

A custom element should not conceal semantic structure from assistive technology or create duplicate tab stops. Form-associated custom elements require ElementInternals and a deliberate contract for labels, form value, disabled state, validity, reset, and restore. Test composed event behavior across the shadow boundary.

## Validate semantics

Inspect the accessibility tree and computed roles, names, states, and relationships in the browser. Test keyboard order, native activation, browser find, copy/paste, autofill, zoom, and no-JavaScript behavior where relevant. Validate with a screen reader on supported platform/browser combinations when custom semantics or live updates are important. See native-ui.md, forms.md, and accessibility.md.

