# Session and token lifecycle

**Scope.** Browser sessions, API tokens, cookies, CSRF defenses, JWTs, refresh/revocation behavior, logout, expiration, and concurrent-session semantics. Select a session architecture based on clients, revocation needs, consistency, operational dependencies, and threat model.

## Choose stateful, stateless, or hybrid deliberately

| Design | Useful properties | Costs and risks to account for |
| --- | --- | --- |
| Server-side opaque session | Central revocation, compact browser cookie, mutable risk/MFA/authorization state, simple per-session logout. | Session-store availability and consistency become part of authorization; store access and replication need protection; every request may need lookup. |
| Self-contained signed token | Local signature validation and reduced lookup load; useful across service boundaries when claims/audience are tightly scoped. | Claims are snapshots; immediate revocation and account-wide logout are difficult without state; token theft lasts until expiry; validation/key rotation/algorithm and claim policy are easy to get wrong. JWS does not encrypt claims. |
| Hybrid | Stateless access token with bounded lifetime plus server-side refresh/session state or revocation version. | More state transitions and race conditions; cache and revocation semantics must be tested across replicas. |

JWT is a token serialization format, not a session-management architecture or universal improvement. Opaque reference tokens can be preferable when online introspection, revocation, privacy, or simpler policy is needed. JWE adds confidentiality, but it does not establish authorization or replace proper claim validation. Use JWS/JWE only when a specified protocol needs them; follow JOSE algorithm guidance and maintained libraries.

## Browser session and cookie controls

For browser applications, cookies are generally the preferred session transport because the server controls their attributes. Configure `Secure` for HTTPS-only delivery, `HttpOnly` to limit script reads, a narrow `Path`/host scope, and `SameSite` according to the actual cross-site flow. `SameSite` is defense in depth, not a substitute for CSRF tokens or origin checks when cookies are sent automatically. Avoid `Domain` broadening unless sibling-subdomain sharing is required. A `__Host-` prefix can enforce host-only, secure cookie properties in supporting browsers. Confirm proxy/TLS termination behavior before setting `Secure` assumptions.

Rotate the session identifier after authentication and reauthentication, and when a transition changes assurance or session-bound claims in a way that would otherwise preserve weaker or stale authority. Where authorization is evaluated live, a role change may be enforced without rotating every session; document the chosen model and prevent stale claims from granting access. Invalidate or rotate old state in a way that cannot race with concurrent requests and leave the old bearer credential valid. `HttpOnly` does not prevent XSS from issuing same-origin requests; CSRF controls do not prevent XSS. Token storage in browser-accessible persistent storage expands the impact of script injection; consider the actual SPA/BFF architecture and document residual exposure rather than treating one storage choice as universally safe.

Use CSRF protection for state-changing actions authenticated by ambient browser credentials: unpredictable per-session/request tokens, strict Origin/Referer validation where the deployment supports it, Fetch Metadata signals as defense in depth, and safe same-site cookie policy. `GET` and other safe methods must not perform state changes. CORS governs whether browser scripts can read cross-origin responses; it is not a CSRF defense or authorization check.

## JWT and token validation

Treat every token as attacker-controlled bytes until validation completes. A decode-only inspection is not verification. For signed JWT use, configure an explicit algorithm allowlist independent of the token header; reject `none`, unexpected algorithms, key-type confusion, invalid signature, unknown issuer/key, and malformed encodings. Validate issuer and audience against the intended protocol/recipient, expiration and not-before with bounded clock skew, required claims, token purpose/type, tenant/action scope, and any transaction-binding claim required by the flow. Prevent ID-token/access-token substitution by separating issuer/audience/purpose and validation paths. Do not fetch arbitrary `jku`, `x5u`, or issuer URLs from an untrusted header/claim. Use trusted metadata and bounded JWKS refresh.

JWT claims are usually visible to the bearer and may be copied into telemetry, browser history, proxy logs, or crash dumps. Put no secret or unnecessary personal data in a JWS payload. Validate at each resource server that the token is intended for this server and this operation; never treat “valid signature” as “permitted action.” When a token is opaque, introspect with a trusted authenticated channel or use a local reference store with explicit lifecycle.

## Expiration, revocation, rotation, logout

Set idle and absolute lifetime from risk, client behavior, and step-up requirements; one global timeout does not fit all session types. Reassess freshness after credential changes, suspicious activity, MFA recovery, role/tenant changes, and high-risk transactions. Separate access-token and refresh-token lifetimes. Use refresh-token rotation with reuse detection or sender-constraining for public clients as required by OAuth Security BCP. A duplicate refresh request can be a legitimate concurrency retry or a theft signal; make its behavior deterministic and safe across nodes rather than accepting both successors or revoking the wrong family.

Define the meaning of logout: local browser state cleared, server-side session revoked, refresh family revoked, OAuth provider logout, or all of these. Do not claim global logout if access tokens remain accepted until expiry. For short-lived self-contained tokens, state the maximum residual access window and whether high-impact actions re-check live authorization/session state. Test key rotation with overlap and retirement, session store outage, replica lag, and clock skew. Fail closed for protected actions when required revocation/identity state cannot be established.

Use independent session records per device where users need device management, and give each one a distinct revoke action. Keep device labels descriptive but non-authoritative. Concurrency safety matters: session rotation, logout, password reset, role removal, and refresh reuse must be serialized or version-checked against in-flight requests whose authorization may outlive the event.

## State-transition model and tests

```mermaid
stateDiagram-v2
  [*] --> Anonymous
  Anonymous --> Authenticated: validated primary proof; issue fresh session
  Authenticated --> StepUpPending: protected action requires fresher/higher assurance
  StepUpPending --> Authenticated: valid independent step-up; rotate session and record assurance time
  StepUpPending --> Revoked: cancel / expiry / invalid or replayed factor
  Authenticated --> Rotating: refresh transaction begins
  Rotating --> Authenticated: atomic successor created; prior refresh consumed
  Rotating --> Revoked: reuse detected or invalid family state
  Authenticated --> Revoked: logout / admin revoke / credential recovery / risk policy
  Revoked --> [*]
```

Test at least: session fixation with attacker-chosen pre-login ID; unauthorized cross-user/tenant use; changed role or tenant; expired access and refresh token; wrong `iss`/`aud`/algorithm/type/nonce; signature tamper; replayed refresh; concurrent refresh from two instances; logout concurrent with mutation; password reset while token is in use; revoke during cache/replica delay; key rotation and unknown `kid`; clock skew; CSRF without/with origin/token; same-site cross-origin requests. A successful login test alone proves little about session boundaries.

## Requirements

### ASR-SESSION-001 — Rotate and revoke bearer sessions safely

- **Description:** An application MUST issue fresh session credentials after authentication or reauthentication. It MUST invalidate or rotate credentials when required to prevent a session from retaining weaker assurance or stale session-bound authority, and MUST provide a defined termination path for logout and security events appropriate to the selected session design. A revoked credential MUST NOT remain accepted beyond the documented and approved residual window.
- **Justification:** Fixation, stolen tokens, stale privileges, and recovery events otherwise leave long-lived authority usable.
- **Related threat model:** Session fixation/hijack, replay, token theft, stale roles, race with logout/revocation, replica inconsistency.
- **Scope:** Browser sessions, refresh families, personal access credentials, logout, account recovery, role/tenant changes, and admin revocation.
- **Verification:** Test pre/post-login identifier change; step-up, recovery, and stale session-bound claim handling; revoked/expired token use; concurrent revocation and protected mutation; replica/cache consistency; refresh replay/rotation; document idle/absolute lifetime.
- **Expected evidence:** Session lifecycle/state diagram, configuration and store semantics, negative/concurrency test results, measured or contractually bounded revocation propagation, sanitized event evidence.
- **Normative references:** OWASP ASVS 5.0.0 V7.2.4, V7.3, and V7.4 (select level by context); OWASP Session Management Cheat Sheet; RFC 9700 §§2.2 and 4.14 for OAuth access/refresh token replay controls when applicable.
- **Exceptions:** An explicitly bounded residual acceptance period may be excepted only for named low-impact actions and session types, with risk owner, compensating controls, expiry, monitoring, and measured worst-case propagation. A protected high-impact operation must not rely on an expired/revoked credential.

### ASR-SESSION-002 — Prevent ambient-cookie request forgery

- **Description:** State-changing browser operations authenticated by ambient cookies MUST be protected against cross-site request forgery using controls appropriate to the flow; safe HTTP methods MUST NOT cause state changes. Cookie attributes MUST be selected and verified for the actual deployment.
- **Justification:** Browsers attach cookies without a same-origin script needing to read them; a victim can therefore be induced to submit an authenticated action.
- **Related threat model:** CSRF, cross-site form submission, sibling-subdomain compromise, login CSRF, state-changing GET, cookie scope leakage.
- **Scope:** Browser session cookies and any endpoint that accepts them, including login, account/security changes, and state-changing APIs.
- **Verification:** Cross-site form/fetch tests, missing/invalid token tests, Origin validation cases, SameSite behavior in supported browsers, safe-method behavior, and cookie/header inspection through the deployed proxy path.
- **Expected evidence:** Cookie configuration, CSRF token/origin strategy, browser test trace, state-changing route inventory, and deployment-observed header values.
- **Normative references:** OWASP ASVS 5.0.0 V3.3.1–V3.3.4 (cookie attributes) and V3.5.1–V3.5.3 (browser-origin/CSRF controls); OWASP CSRF Prevention and Session Management Cheat Sheets. RFC 6265bis is draft-only at the date last checked; verify the current IETF datatracker status before relying on draft-only behavior.
- **Exceptions:** Exempt only endpoints whose authentication is non-ambient or whose operation is provably read-only/idempotent with no sensitive side effects; document the proof and exact route. Do not blanket-exempt APIs solely because they return JSON.

### ASR-SESSION-003 — Validate tokens for intended protocol, issuer, and recipient

- **Description:** A resource or relying party MUST validate a token using the intended protocol profile before treating its claims as authenticated. For JWTs, validation MUST enforce a configured algorithm/key/issuer/audience/type policy plus required time and transaction claims; decoding alone MUST NOT establish trust.
- **Justification:** Valid syntax or a trusted-looking claim can be attacker-controlled; cross-protocol substitution, algorithm confusion, and wrong-audience acceptance can turn another token into authority.
- **Related threat model:** Token substitution, key/issuer confusion, forged JWT, ID/access token confusion, replay, remote key-fetch SSRF, claim tampering.
- **Scope:** JWT/JWS/JWE and opaque tokens used for browser sessions, APIs, service identity, OAuth/OIDC, and delegated actions.
- **Verification:** Negative token matrix covering wrong signature/key/algorithm/issuer/audience/type/expiry/not-before/nonce, malformed JOSE headers, unknown key, remote-key URL, replay, and proper key rollover; inspect separate validators per token purpose.
- **Expected evidence:** Protocol profile, issuer/audience and algorithm allowlists, trusted key-source configuration, sanitized validation test output, key-rotation behavior, and token-redacted telemetry review.
- **Normative references:** OWASP ASVS 5.0.0 V9.1.1–V9.1.3 and V9.2.1–V9.2.4 for self-contained tokens; RFC 8725 (JWT Best Current Practices); RFC 7515 (JWS); RFC 7516 (JWE) if used; RFC 7519 (JWT); RFC 9700 for OAuth; OpenID Connect Core 1.0 for ID Tokens.
- **Exceptions:** No exception permits accepting an unvalidated token. A non-JWT opaque-token path is valid when its own trusted authentication/introspection and scope validation is evidenced.

## Sources and version/licensing record

Research checked **2026-12-14**. Source expression is paraphrased.

| Source | Version/date and scope | License/rights note |
| --- | --- | --- |
| [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) | Stable release May 2025; V3.3/V3.5 browser cookies and CSRF, V7 session management, V9 self-contained-token verification. Select requirements and verification level by application context and assurance. | CC BY-SA 4.0; identifiers are referenced, not reproduced verbatim. |
| [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) | Living Cheat Sheet Series pages, accessed 2026-12-14. | CC BY-SA 4.0; paraphrased and linked. |
| [OAuth Security BCP, RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html), [JWT BCP, RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html), [JWS RFC 7515](https://www.rfc-editor.org/rfc/rfc7515.html), [JWE RFC 7516](https://www.rfc-editor.org/rfc/rfc7516.html), [JWT RFC 7519](https://www.rfc-editor.org/rfc/rfc7519.html) | Published RFCs; OAuth BCP January 2025; JOSE/JWT protocol specs and security guidance. | IETF Trust terms under BCP 78/RFC 5378; linked and paraphrased. |
| [OpenID Connect Core 1.0, Errata Set 2](https://openid.net/specs/openid-connect-core-1_0.html) | Final specification; ID Token and relying-party validation. | OIDF IPR Policy grants a non-exclusive royalty-free worldwide copyright license for specification development/implementation with attribution; linked and paraphrased. |
