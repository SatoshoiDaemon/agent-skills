# Web security and privacy

Apply browser security controls as design constraints. Do not disable security headers or browser checks to make a feature appear compatible.

## DOM injection and content safety

Treat URL parameters, server data, postMessage payloads, user input, and model output as untrusted. Prefer textContent and DOM construction. When rendering rich HTML is necessary, use a maintained sanitizer with a narrow allowlist and validate URL protocols. Do not rely on regular expressions to sanitize HTML. The HTML Sanitizer API and Trusted Types can add defense where supported, but they do not replace safe data flow and compatibility checks.

Trusted Types with a strict Content Security Policy can prevent many DOM XSS sink assignments in supporting browsers. Roll it out in report-only/monitoring stages, map sinks, and use reviewed policies. Avoid a permissive policy that returns arbitrary input as trusted. A strict CSP should use nonce/hash-based script allowlists where feasible; avoid unsafe-inline/unsafe-eval unless a documented constraint and risk decision requires them. Test report delivery and third-party script behavior.

## Origins, cross-origin loading, and headers

The same-origin policy limits script access across origins. CORS is a server opt-in for cross-origin reads; it is not authentication and does not make an endpoint safe. Validate origin allowlists exactly, including scheme, host, and port; do not use substring matching.

Use Subresource Integrity for pinned cross-origin static assets when the delivery model allows it, together with correct CORS mode. Set an intentional Referrer-Policy and avoid leaking sensitive query data. COOP, COEP, and CORP serve different isolation/resource-loading roles; cross-origin isolation enables some capabilities such as SharedArrayBuffer but can break embedded content. Map every script, image, worker, font, iframe, and CDN dependency before deploying headers. Permissions Policy limits selected capabilities in documents/iframes; it does not grant user permission.

## Credentials and browser crypto

Set cookies with Secure, HttpOnly where JavaScript access is unnecessary, and an appropriate SameSite policy; scope Domain and Path narrowly. Choose session storage, rotation, CSRF defense, and logout behavior from the server's authentication design. Avoid storing long-lived credentials in localStorage.

WebAuthn/passkeys depend on secure context, origin and relying-party ID rules, user verification, authenticator availability, and recovery UX. Handle cancellation, unsupported platforms, account changes, and device loss. Use HTTPS in production.

Use Web Crypto for standard cryptographic primitives and carefully reviewed protocols; do not invent encryption, signature, key exchange, or randomness schemes. Define key creation, storage, rotation, recovery, and threat model. Browser-local encryption does not protect data from same-origin XSS or a compromised client.

## Permissions and privacy

Request permissions only in context and explain the user benefit. Handle denial and revocation. Check secure-context and transient-activation requirements. Minimize data collection, retention, and third-party access; do not send sensitive content to an API/model without explicit product authorization and a clear privacy policy. Security controls should be tested as deployed headers and runtime behavior, not inferred from source code.

