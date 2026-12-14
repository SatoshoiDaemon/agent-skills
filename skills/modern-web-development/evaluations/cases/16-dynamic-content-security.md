# Case 16: Safely render dynamic content

## User request
Display user-provided rich text while preventing script execution and unsafe navigation. Preserve the allowed formatting.

## Observable acceptance
- Script/event-handler payloads and dangerous URL protocols do not execute or become active.
- Allowed formatting remains readable and disallowed markup is removed or rendered as text.
- CSP/Trusted Types, when used, are not weakened to make the content render.
- Sanitization is applied at the rendering boundary with a maintained parser/sanitizer or safe construction.
- The content remains accessible and links have safe behavior.

## Validation
Test malicious HTML, encoded payloads, malformed markup, javascript-like URLs, benign supported formatting, and CSP enforcement in a real browser. Check policy reports and console. Source inspection alone is not the security proof.

