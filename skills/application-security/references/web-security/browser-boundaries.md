# Browser and web application security

The browser is a multi-origin execution environment with ambient credentials, parsers, caches, workers, frames and storage. Establish which origins, frames, scripts, network destinations and browser contexts are trusted. Client-side controls improve user safety and reduce exposure but do not establish server authorization (`INV-08`). A browser's same-origin policy constrains many reads; it does not automatically prevent cross-site requests, XSS, CSRF or server-side access.

Apply `INV-03` complete mediation, `INV-05` secure defaults, `INV-08` server-side authority, `INV-09` explicit trust boundaries, `INV-13` data minimization and `INV-15` no silent security bypass.

## Threat analysis

For each browser route and rendered value, identify attacker-controlled sources (URL, form, stored content, API response, postMessage, third-party script, service worker) and sinks (HTML, JS, CSS, URL, DOM, navigation, storage, network). Track encoding context and sanitizer assumptions. A value escaped for HTML text may still be unsafe in an attribute, URL, script, CSS or DOM API. Prefer safe DOM/text APIs and context-aware framework primitives; avoid unsafe HTML sinks and generic string concatenation.

Treat origin as a security boundary with exact scheme/host/port semantics. CORS controls whether browser JavaScript can read a cross-origin response; it is not endpoint authorization and does not stop non-browser clients. Credentialed CORS requires a specific origin policy; wildcard-origin behavior is not a safe substitute. Do not reflect arbitrary `Origin` values.

Use CSRF protections when browsers automatically attach credentials to a state-changing request. SameSite cookies reduce some cross-site request contexts but are not a full CSRF design: account for legacy clients, same-site subdomains, GET mutations, OAuth redirects and non-browser clients. Use anti-CSRF tokens or other request-binding controls appropriate to the architecture, and verify origin/referrer signals as defense in depth where reliable.

## Configuration profiles

Apply settings only after tracing dependencies and deployment topology:

- **Session cookie profile:** set `Secure` for HTTPS-only deployment, `HttpOnly` when JavaScript does not need access, and an explicit `SameSite` value chosen against sign-in, federation and cross-site flows. Narrow `Domain` and `Path`; consider host-only `__Host-` cookies where supported and compatible. Rotate the session identifier after authentication/privilege change. Cookie flags do not prevent XSS from using the authenticated browser context.
- **CSP profile:** begin with a report-only policy derived from observed script/style/connect/frame requirements, then enforce a narrow policy with nonces or hashes where practical. Avoid broad `unsafe-inline`, `unsafe-eval` and permissive wildcards. Ensure nonce generation, caching and HTML reuse cannot mismatch users. CSP is a mitigation layer, not a substitute for safe rendering.
- **Transport and framing:** use HSTS only after confirming HTTPS coverage, subdomains and preload implications. Restrict embedding with CSP `frame-ancestors` or compatible framing policy where required. Do not publish contradictory headers through app, proxy and CDN layers.
- **Integrity and isolation:** use Subresource Integrity for eligible immutable cross-origin scripts/styles; inventory exceptions and update behavior. Consider Trusted Types when supported and compatible for complex DOM applications. Use iframe sandbox and restrictive `postMessage` origin/source checks. Use COOP/COEP/CORP only after verifying the required cross-origin resource graph and isolation compatibility.
- **Storage and caching:** do not place secrets or long-lived bearer tokens in browser-readable storage without a deliberate threat analysis. Set cache directives based on data sensitivity and shared-cache behavior. Clear or scope service-worker caches on logout, account change and tenant change.

## Requirements

### ASR-WEB-003 — Untrusted browser data is safe at each execution sink

- **Description:** The application MUST prevent attacker-controlled values from being interpreted as executable markup, script, style, navigation or code in the selected browser context. It MUST use context-appropriate encoding or a vetted sanitization/DOM API at the final sink; validation alone does not replace output handling.
- **Justification:** Injection occurs when data crosses from inert representation into an executable parser context.
- **Threat model:** Stored/reflected/DOM XSS, script injection, clickjacking-assisted action, unsafe URL navigation.
- **Scope:** Server-rendered and client-rendered web surfaces, embedded frames, message handlers, markdown/rich text and third-party widgets.
- **Verification:** Trace source-to-sink flows; test harmless synthetic payloads in each context; inspect CSP and sanitizer behavior; verify no script execution or unsafe navigation and check browser-specific compatibility.
- **Evidence:** Route/component and sink location, fixture, browser/version, test oracle, enforced CSP where relevant, and sanitizer/tool limitations.
- **Normative references:** OWASP ASVS 5.0.0; OWASP WSTG 4.2 client-side testing; OWASP Cross Site Scripting Prevention Cheat Sheet; CSP Level 3.
- **Exception:** A legitimate rich-content feature requires an allowlisted content model, sanitizer provenance, explicitly permitted elements/attributes/protocols, safe rendering and regression tests. Arbitrary executable content has no exception in a shared user context.

### ASR-WEB-002 — Ambient browser credentials are protected against cross-site action

- **Description:** When browser-managed credentials authorize state changes, the application MUST bind sensitive requests to the intended user interaction or an equivalent architecture-specific anti-CSRF control, and MUST use cookie scope/flags consistent with its identity flow.
- **Justification:** Browsers can attach credentials to requests initiated by hostile origins.
- **Threat model:** CSRF, login CSRF, clickjacking, session theft and cross-origin confusion.
- **Scope:** Cookie-authenticated browser applications and flows involving redirects, embedded origins or cross-site identity providers.
- **Verification:** Test cross-origin form/navigation/fetch scenarios, login and logout CSRF, SameSite edge cases and authorization after cookie changes; inspect CORS separately from authz.
- **Evidence:** Browser test cases, cookie and CSRF configuration, origin allowlist, protected operation outcomes and excluded browser contexts.
- **Normative references:** OWASP ASVS 5.0.0; OWASP CSRF Prevention Cheat Sheet; RFC 6265 and current browser cookie behavior.
- **Exception:** If the application proves that the credential is not automatically sent by the browser or uses an alternative request-binding design, record the evidence and applicable flows; do not assume bearer token placement is safe without analyzing XSS and storage.

## Verification notes

Automated scanners can identify some headers, reflected payloads and known sink patterns but often miss DOM flows, business context, nonce caching, browser extensions and cross-origin state. A header report is not proof the header is effective across redirects and error paths. Test production-equivalent CDN/proxy behavior only with explicit scoped authorization; otherwise use a local browser fixture.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable; web controls and verification | OWASP project license; linked and paraphrased |
| [OWASP WSTG](https://wstg.owasp.org/v4.2/) | v4.2 stable; testing methodology | CC BY-SA 4.0; no substantial reproduction |
| [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) | Rolling collection, checked 2026-12-14; XSS, CSRF, CSP, cookies and CORS topics | CC BY-SA 4.0; link and summarize |
| [Content Security Policy Level 3](https://www.w3.org/TR/CSP3/) | W3C specification; browser policy semantics | W3C document license; link and summarize |
| [HTTP State Management Mechanism, RFC 6265](https://www.rfc-editor.org/rfc/rfc6265) | RFC 6265; cookie semantics baseline, consult browser behavior for newer features | RFC Trust/legal provisions; cite, do not reproduce |
