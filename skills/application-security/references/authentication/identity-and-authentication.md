# Identity and authentication

**Scope.** Identity proofing, enrollment, authentication, credential recovery, federation, and service identities. This document is implementation guidance; applicability and assurance level come from the system's threat model, user population, business impact, and any binding sector or jurisdictional policy.

## Concepts that must remain separate

- **Identity proofing** establishes or checks claims about a real-world or organizational identity. An account may instead be pseudonymous; proofing is not a prerequisite for every application.
- **Authentication** verifies control of one or more authenticators bound to an account or workload. It answers which account or principal is acting, with what assurance and freshness.
- **Authorization** decides whether that principal may perform this action on this resource now. A successful login is never a general permission grant; see [authorization](../authorization/access-control.md).
- **Delegation** gives a client or service constrained authority derived from another principal's grant. The delegating subject, recipient, audience, scopes/actions, resources, expiry, and revocation behavior must remain distinguishable.
- **Federation** conveys identity/authentication assertions between separately administered parties. The relying party still validates the assertion and makes its own authorization decision.

An email address, phone number, device fingerprint, IP address, passkey label, or OAuth client ID is an attribute or authenticator identifier, not proof of authorization. A service identity represents a workload, not a human acting through that workload.

## Select assurance from risk

Choose authentication assurance by the assets, likely attackers, recovery cost, transaction sensitivity, and compromise impact. NIST SP 800-63-4 and its parts define assurance requirements for their stated digital-identity context; they are useful evidence and a binding source where adopted, not a universal regulatory mandate. Record the chosen assurance target and what it does not prove. Risk signals such as location or device reputation may trigger step-up or investigation but are not authentication factors. MFA means independent factor types; two passwords/PINs remain one factor family.

WebAuthn is the browser public-key credential API; together with the FIDO Alliance's Client-to-Authenticator Protocol (CTAP), it is commonly called FIDO2. Passkeys/WebAuthn are origin and relying-party scoped public-key credentials and can provide phishing-resistant authentication. Synchronized passkeys improve recovery and portability but have a different device-control and recovery threat model from a device-bound credential. Do not infer a device's integrity, user proofing, non-exportability, or organizational ownership from “passkey” alone. Attestation can create privacy, compatibility, and supply-chain costs; require and validate it only when a documented threat model needs those properties.

TOTP is a shared-secret, time-based one-time code. It is not phishing-resistant, and the seed is a reusable authenticator secret: display it only during controlled enrollment, protect it at rest, avoid logs/backups outside its protection boundary, verify a bounded time window, and prevent accepted-code replay. Email codes establish access to an email channel, not strong identity proof; SMS and voice have account-reassignment and interception risks. Offer stronger authenticators for privileged or high-impact actions when the impact warrants them.

Email verification establishes that a party could receive a message at an address at a point in time; it does not establish the person's identity, exclusive control, continued ownership, or authority over an existing account. Use a random, purpose-bound, expiring, single-use verifier; do not let email changes take effect until the new address is verified and any required reauthentication succeeds. Avoid exposing account existence in the request/verification response and notify the previous address about a sensitive change where it remains safe and appropriate.

## Password verification

Passwords are low-entropy, user-selected secrets. Store only a password-verifier record produced by a maintained password-hashing library. A fast digest (including plain SHA-256), reversible encryption, encryption with a shared application key, or a single iteration of a general-purpose hash is not password hashing. Use a unique random salt per verifier and store algorithm/version/cost parameters with it so records can be migrated. A pepper is optional defense in depth only when it is separately protected, has a rotation/recovery design, and does not become a single unbacked point of failure.

The OWASP Password Storage Cheat Sheet's current baseline (checked 2026-12-14) recommends Argon2id first, scrypt when Argon2id is unavailable, bcrypt for legacy use, and PBKDF2-HMAC-SHA-256 when FIPS-140 compliance is required. It gives parameter floors for those conditions. These figures are a dated baseline, not a timeless universal setting: establish a latency and resource budget on production-class hardware, cap parallel verification to control denial-of-service, and review after hardware, library, assurance, threat, or policy changes. A regulator or system policy may constrain algorithm choice. Prefer a library's encoded format and supported upgrade mechanism; reject unsupported or attacker-controlled cost parameters before expensive work.

When a user authenticates with an older supported hash, rehash after successful verification under the current policy where operationally safe. Preserve migration provenance and ensure a database dump cannot turn legacy plain or fast hashes into an accepted fallback. Password reset or recovery is another way to take over the account and deserves at least the same threat analysis as login.

## MFA and credential lifecycle

Enroll a factor only after authenticating the existing account at an appropriate strength or completing an explicit recovery/proofing ceremony. Notify the user about enrollment, removal, recovery, and credential changes through a channel not controlled solely by the newly added credential. Require step-up or existing-factor confirmation for high-impact authenticator changes where the threat model warrants it. Recovery codes are bearer secrets: generate with a CSPRNG, display once, store only verifiers if practical, invalidate atomically on use, and make replacement invalidate prior codes.

Avoid authentication downgrade: an unavailable strong factor must not silently permit a weaker method unless a documented alternative flow independently satisfies the selected assurance and is observable. Provide accessible recovery and loss-of-device paths. A high-friction “security” flow that locks out legitimate users may cause unsafe workarounds; balance fraud controls with support channels, rate limits, abuse monitoring, and recoverability.

Device recognition is a risk signal, not a credential. Fingerprints are unstable, privacy-sensitive, spoofable, and shared across users; do not use them as the sole authentication or authorization factor. Apply bounded rate controls across account, authenticator, network, device, and behavior dimensions where feasible; IP-only throttling creates bypass and shared-network lockout problems. Add progressive challenges or delays carefully so an attacker cannot deny service by locking out a victim. Responses for existing and nonexistent accounts should not reveal account existence by content, status, or materially different timing.

## Identity lifecycle

Model identity creation, activation, verification, suspension, reactivation, authenticator changes, role/tenant movement, federation-link changes, and deletion as distinct state transitions with named owners and audit events. A disabled or suspended identity must not remain usable through a forgotten local session, API token, federated link, recovery route, service account, or background queue. Define how account deletion affects credentials, refresh sessions, delegated grants, audit records, backups, and legal retention; data-retention rules do not justify keeping usable authority. Provision and deprovision human identities from authoritative lifecycle events where available, reconcile stale accounts, and separately review privileged/service identities that do not have a natural end date.

## OAuth 2.0 and OpenID Connect

OAuth is an authorization/delegation framework, not an authentication protocol. OpenID Connect (OIDC) defines an authentication layer on OAuth and introduces an ID Token. Keep access tokens, refresh tokens, authorization codes, and ID Tokens distinct by audience, use, storage, and validation. An ID Token is not an API access token. Do not accept a token merely because it parses as a JWT or because the issuer is familiar.

For browser and native clients, start from authorization code flow with PKCE (`S256`) and a redirect URI policy that exactly binds the transaction to the intended client. Public clients require PKCE under OAuth Security BCP; confidential clients are also strongly advised to use it when interoperable. Generate transaction-bound state; use OIDC nonce where required by the selected OIDC flow and validate it against the initiating browser/session. Avoid implicit and resource-owner-password flows per current OAuth Security BCP. Do not treat a confidential-client secret embedded in a distributed app as confidential.

At the callback, bind the response to the initiating flow and validate the authorization server/issuer, redirect URI, state, PKCE verifier, code single-use behavior, and OIDC nonce as applicable. Validate ID Token signature using keys obtained only from trusted issuer metadata; enforce an explicit allowed algorithm set, issuer, audience (and `azp` where applicable), expiry and time claims, nonce, and flow-specific requirements. Validate provider claims and link identities using a stable issuer-subject pair, not email alone. Email may be unverified, mutable, recycled, or represented differently across issuers.

Discovery, dynamic client registration, redirect handling, key rotation, logout, and account linking expand trust boundaries. Pin or allowlist trusted issuers; don't derive issuer or JWKS URLs from untrusted token claims; defend outbound metadata retrieval against SSRF and DNS rebinding. If one issuer key rotates, refresh trusted metadata with bounded caching; do not fall back to “accept any key.” Pairwise identifiers and minimum requested claims reduce correlation and data collection.

## Account recovery and identity linking state machines

Recovery tokens/codes are transaction capabilities, not merely notification links. Use high-entropy CSPRNG output, bind it to one account and one purpose, store a one-way verifier where feasible, expire it, and consume it once in an atomic operation. Do not alter password, email, MFA, or session state when recovery is requested; change only after the proof is successfully redeemed. Avoid embedding sensitive state in a URL and use referrer/log protections around callback pages. Rate-limit issuance and redemption without disclosing account existence. Notify the account after successful recovery, and revoke or reauthenticate affected sessions and authenticators according to an explicit recovery policy.

```mermaid
stateDiagram-v2
  [*] --> Active
  Active --> RecoveryPending: request (no account mutation)
  RecoveryPending --> Active: cancel / expire
  RecoveryPending --> RecoveryVerified: valid proof, bound account and purpose
  RecoveryVerified --> Active: atomic credential update + consume token + invalidate affected sessions
  RecoveryPending --> ProofRejected: invalid or replayed proof (no account mutation)
  ProofRejected --> RecoveryPending: issue a new bound proof under rate policy
```

Identity linking must start from an already authenticated local account and a fresh, transaction-bound authentication with the external provider. Compare the issuer-subject pair to an existing link before mutation. Never silently merge solely on matching email. Require explicit user intent and confirmation, preserve a recovery route if a link is removed, and use an atomic uniqueness check so concurrent requests cannot attach one external identity to two accounts.

```mermaid
stateDiagram-v2
  [*] --> Unlinked
  Unlinked --> LinkPending: authenticated local session + explicit intent
  LinkPending --> Unlinked: cancel / expire / invalid state
  LinkPending --> ProviderVerified: verified issuer, subject, nonce/state, intended account
  ProviderVerified --> Linked: atomic unique insert and audit event
  Linked --> UnlinkPending: reauthenticate / policy guard
  UnlinkPending --> Linked: guard fails or recovery route absent
  UnlinkPending --> Unlinked: atomic removal, notification, session/policy refresh
```

For MFA, keep the pending challenge distinct from an authenticated session. Bind the challenge to the account, initiating client/session, requested assurance and action, authenticator, and expiry; accept a proof once, atomically, and then issue a fresh session or step-up grant with the measured assurance. Invalid, expired, cancelled, or replayed proof must not fall through to password-only success. If recovery is an allowed alternate path, enter the separate recovery machine above rather than marking the factor verified.

```mermaid
stateDiagram-v2
  [*] --> PrimaryProofPending
  PrimaryProofPending --> FactorPending: primary proof valid; stronger assurance required
  PrimaryProofPending --> Denied: invalid proof / rate policy
  FactorPending --> Authenticated: valid bound factor proof; atomically consume challenge; rotate session
  FactorPending --> Denied: invalid, expired, cancelled, or replayed proof
  FactorPending --> RecoveryPending: explicit recovery policy branch only
  RecoveryPending --> Authenticated: recovery machine completes; issue scoped fresh session
  RecoveryPending --> Denied: recovery fails or expires
  Authenticated --> [*]
  Denied --> [*]
```

Authenticator enrollment/removal is also an identity lifecycle, not a profile edit:

```mermaid
stateDiagram-v2
  Unenrolled --> EnrollmentPending: fresh existing-account proof + explicit intent
  EnrollmentPending --> Enrolled: prove possession; atomic binding; notify account
  EnrollmentPending --> Unenrolled: cancel / expiry / invalid proof
  Enrolled --> RemovalPending: reauthenticate with a remaining factor or documented recovery
  RemovalPending --> Enrolled: policy guard fails / last usable recovery route absent
  RemovalPending --> Revoked: atomic revoke; notify; invalidate dependent sessions/grants as policy requires
  Revoked --> [*]
```

MFA enrollment, reset, and recovery should be modeled as account-security state transitions too. Model-based tests should attempt replayed links/recovery tokens, token swapping across accounts, concurrent redemption/linking, duplicate provider callbacks, stale browser tabs, expired pending state, and a crash between database write and notification. The durable state transition is the security decision; notifications and analytics are side effects and must not decide it.

## Service and workload identities

Give each independently deployed workload a distinct identity and narrowly scoped permissions. Prefer platform workload identity or short-lived credentials over shared static credentials when the deployment supports it. Bind identity issuance to workload provenance and environment where available; authenticate service-to-service traffic and authorize each requested resource/action. Rotate/revoke credentials with overlap and recovery behavior that is tested, not with an undocumented manual emergency. Human account recovery and workload credential recovery are different processes and should not share a channel or token class.

## Requirements

Each requirement below uses the shared fields in `assets/contracts.md`. Exceptions follow `appsec.exception/v1`; they never convert a missing control into a verified one.

### ASR-AUTH-005 — Store password verifiers with a password-hashing scheme

- **Description:** A password-backed system MUST NOT store plaintext, reversibly encrypted passwords, or fast general-purpose hashes as password verifiers. It MUST use a maintained, purpose-built password-hashing scheme with a per-password unique salt and stored parameters.
- **Justification:** Database disclosure otherwise permits fast offline guessing or direct credential recovery and reuse.
- **Related threat model:** Credential database theft, offline cracking, credential stuffing, insider access, backup exposure; STRIDE information disclosure/elevation of privilege.
- **Scope:** Every password verifier, migration path, backup, reset/import flow, and authentication fallback in scope.
- **Verification:** Inspect persistence and authentication code/config; seed synthetic credentials; verify salts/parameters differ; test successful and failed verification and legacy rehash; inspect logs/errors for password material. Confirm chosen work factor under the service's latency/resource budget and concurrency limit.
- **Expected evidence:** Sanitized verifier-format sample, dependency/version, configuration, migration test result, benchmark environment/result, and a storage/logging trace showing no plaintext.
- **Normative references:** OWASP ASVS 5.0.0 V6.2 (select level by context); OWASP Password Storage Cheat Sheet (living guidance; see sources below); NIST SP 800-63B-4 where adopted; RFC 9106 for Argon2 algorithm details, not a universal policy mandate.
- **Exceptions:** Plaintext/reversible storage and fast hashes are not eligible for ordinary exceptions. A legacy migration gap must be isolated, time-limited, non-default, owner-assigned, and accompanied by compensating controls and a migration deadline.

### ASR-AUTH-002 — Bind recovery and authenticator changes to valid proof

- **Description:** Recovery and authenticator enrollment/removal flows MUST require a valid, purpose-bound proof before account-security state changes; single-use tokens MUST be consumed atomically. Recovery requests MUST NOT themselves alter account credentials or disclose whether the account exists.
- **Justification:** Recovery is a direct account-takeover path; races, replay, and enumeration defeat the primary login mechanism.
- **Related threat model:** Account takeover, token replay/swapping, race condition, notification flooding, enumeration, SIM/email compromise.
- **Scope:** Password/MFA/passkey resets, recovery codes, email/phone verification where used for account control, identity linking/unlinking, and their concurrent callbacks.
- **Verification:** Exercise invalid, expired, reused, cross-account, cross-purpose, and concurrent redemption; compare responses for known/unknown accounts; test session invalidation and notifications after commit.
- **Expected evidence:** State-transition model, atomic transaction or equivalent consistency proof, negative/concurrency test output, and sanitized event trace.
- **Normative references:** OWASP ASVS 5.0.0 V6.4 and V6.5 (select level by context); OWASP Forgot Password and MFA Cheat Sheets; NIST SP 800-63B-4 account recovery/authenticator lifecycle requirements where the selected assurance applies; W3C WebAuthn Level 3 for WebAuthn ceremonies.
- **Exceptions:** No exception for reusable or cross-account recovery capabilities. A constrained legacy flow requires a valid formal exception, isolated affected population, compensating step-up/manual verification, monitoring, and a dated replacement plan.

### ASR-AUTH-003 — Validate federated identity and OAuth transactions

- **Description:** An OAuth/OIDC relying party MUST bind callbacks to the initiated client transaction and validate tokens/assertions according to the trusted issuer and selected protocol profile before establishing an authenticated identity. It MUST link external identities by stable trusted issuer plus subject, never by email equality alone.
- **Justification:** Unbound authorization responses, issuer/key confusion, token substitution, or email-only linking can bind an attacker-controlled identity to a victim account.
- **Related threat model:** Authorization response injection, CSRF, mix-up, issuer confusion, account takeover, token substitution, SSRF via metadata/JWKS discovery.
- **Scope:** OAuth/OIDC authorization clients, callbacks, token exchange, ID Token consumption, account linking, issuer discovery and key rotation.
- **Verification:** Use a protocol test suite and negative fixtures for wrong state/nonce/issuer/audience/algorithm/signature/expiry, reused code, redirect mismatch, key rotation, and swapped account; inspect issuer/JWKS trust configuration.
- **Expected evidence:** Sanitized trust configuration, dependency/provider profile, protocol-test output, callback trace with tokens redacted, and issuer/key-rotation procedure.
- **Normative references:** OWASP ASVS 5.0.0 V6.8 (select level by context); RFC 9700 (OAuth 2.0 Security BCP); RFC 7636 (PKCE); OpenID Connect Core 1.0 incorporating Errata Set 2; RFC 8414 where authorization-server metadata is used.
- **Exceptions:** Deprecated grant types or issuer shortcuts require a narrowly scoped, formally approved interoperability exception with a compensating binding control and removal date. No exception permits accepting an unverified token or using email equality as the sole account-link key.

### ASR-AUTH-004 — Enforce the selected authentication assurance without silent downgrade

- **Description:** A protected authentication flow MUST enforce its declared assurance and MUST NOT silently downgrade to a weaker authenticator when a stronger method fails or is unavailable. If alternate recovery or step-up paths exist, each MUST have an explicitly analyzed proof strength and account impact.
- **Justification:** Attackers target fallback paths, where primary MFA/passkey protections are often bypassed.
- **Related threat model:** Authentication downgrade, phishing, brute force, credential stuffing, factor removal, device loss, account recovery abuse.
- **Scope:** Login, step-up, MFA enrollment/removal, passkey lifecycle, remembered-device flows, and fallback/recovery paths for principals with protected actions.
- **Verification:** Enumerate all transitions and fallback branches; test each with unauthenticated, password-only, wrong-factor, replayed-code, lost-device, and suspicious-activity cases; review rate controls and lockout behavior.
- **Expected evidence:** Assurance rationale, flow/state diagram, successful/negative test cases, rate-limit configuration, and user-notification evidence.
- **Normative references:** OWASP ASVS 5.0.0 V6.3, V6.5, and V6.7 (select level by context); NIST SP 800-63-4/63B-4 within adopted assurance scope; OWASP Authentication and Multifactor Authentication Cheat Sheets; W3C WebAuthn Level 3 for passkey ceremony semantics.
- **Exceptions:** Any exception must be limited to the named low-risk action, principal group, and duration; demonstrate a separate proof/control path, residual risk, accountable owner, user notification, and review date. No exception may silently reclassify assurance.

## Sources and version/licensing record

Research checked **2026-12-14**. Sources below are linked for reference; the skill paraphrases rather than reproduces the source material.

| Source | Version/date and scope | License/rights note |
| --- | --- | --- |
| [NIST SP 800-63-4 Digital Identity Guidelines](https://csrc.nist.gov/pubs/sp/800/63/4/final) and [SP 800-63B-4](https://csrc.nist.gov/pubs/sp/800/63/B/4/final) | Final, 2025-07-31; identity, authentication, authenticator lifecycle, assurance levels, and federation for the specified NIST context. | U.S. federal work is generally public domain in the U.S.; check each publication for third-party material and credit NIST. |
| [OAuth 2.0 Security Best Current Practice, RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) | January 2025; current OAuth security BCP at research date. | IETF Trust terms under BCP 78/RFC 5378; link and paraphrase. |
| [PKCE, RFC 7636](https://www.rfc-editor.org/rfc/rfc7636.html) and [OAuth AS Metadata, RFC 8414](https://www.rfc-editor.org/rfc/rfc8414.html) | Final RFCs; protocol-specific client binding and discovery metadata. | IETF Trust terms under BCP 78/RFC 5378; link and paraphrase. |
| [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) | Final Core 1.0 incorporating Errata Set 2; authentication layer on OAuth 2.0. | OIDF IPR Policy grants a non-exclusive royalty-free worldwide copyright license for specification development/implementation with attribution; link and paraphrase only. |
| [W3C Web Authentication Level 3](https://www.w3.org/TR/webauthn-3/) | W3C Recommendation 2026-08-25; browser public-key credential ceremonies and relying-party operations. | W3C Recommendation licensing/patent policy; link and paraphrase. |
| [FIDO Alliance authentication specifications](https://fidoalliance.org/specifications/download/) and [CTAP 2.3](https://fidoalliance.org/specs/fido-v2.3-ps-20260226/fido-client-to-authenticator-protocol-v2.3-ps-20260226.html) | FIDO2 comprises W3C WebAuthn and FIDO CTAP; CTAP 2.3 Proposed Standard (2026-02-26) at research date. | FIDO specification notices reserve rights; link and paraphrase, do not reproduce. |
| [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [MFA](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html), [Forgot Password](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) | Living Cheat Sheet Series pages; accessed 2026-12-14. Practical guidance, not a complete normative standard. | OWASP Cheat Sheet Series: CC BY-SA 4.0; attribution/share-alike applies if source expression is reused. This file paraphrases and links only. |
| [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) | Stable release May 2025; V6 authentication and factor lifecycle requirements, with level selected per context. | CC BY-SA 4.0; requirement identifiers are referenced, not reproduced verbatim. |
| [Argon2, RFC 9106](https://www.rfc-editor.org/rfc/rfc9106.html) | September 2021, informational RFC; Argon2 v1.3 algorithm and test vectors. | IETF Trust terms under BCP 78/RFC 5378; link and paraphrase. |
