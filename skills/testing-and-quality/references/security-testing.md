# Security testing

Derive tests from a threat model, authorization policy and applicable requirements. Use synthetic accounts and data in controlled environments. Pin the versions of security standards used in audit evidence.

## Authorization matrix

Represent each relevant row as identity × action × resource × context. Include tenant, ownership, role/attribute, resource state, session/token status, network or device context if policy uses it. Assert allowed and denied outcomes, not only UI visibility.

For a denied operation, verify:

- The API response and error contract disclose no protected content.
- No protected row was read into an observable response.
- No write, event, charge, job, notification or audit payload with sensitive data was produced.
- The denial remains true for direct object references, guessed IDs, bulk routes and alternate API versions.

## Areas to cover

- Authentication: absent, invalid, expired, revoked and wrong-audience credentials; session rotation and logout.
- Authorization: RBAC/ABAC combinations, privilege escalation, IDOR/BOLA, cross-tenant access and background roles.
- Input and output: SQL injection, XSS contexts, unsafe redirects, deserialization and validation gaps.
- Request protections: CSRF, SSRF, replay, request smuggling and rate limiting where architecture makes them relevant.
- Data handling: secret exposure, log leakage, cache keys, error messages, exports, backups and test fixtures.
- Persistence: PostgreSQL RLS with realistic roles; policy bypass by superuser/table owner must be understood.

Use ASVS or WSTG to make the checklist versioned and traceable. Static scanners and fuzzers are useful inputs but do not replace business-logic authorization tests.

## Failure semantics

Do not treat a 401/403/404 response as proof of safety. A request can return an error after changing the database or queue. Inspect durable state and relevant emitted messages. Test transaction rollback and idempotency after the rejected attempt.

Security testing can cause state changes or load. Confirm the target environment and authorization before active scans, fuzzing, brute force, destructive payloads or load testing.
