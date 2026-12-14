---
name: api-security-practices
description: Automatically apply security, versioning, route-naming, clean-code, and implementation practices when editing an API or its contracts. Do not activate for unrelated frontend or backend work.
metadata:
  short-description: Secure and structure API changes
---

# API Security practices

Apply this skill automatically whenever a task creates, edits, removes, reviews, or tests an API route, handler, controller, middleware, schema, serializer, authentication flow, API client contract, OpenAPI document, webhook, or API-facing worker. It is guidance for implementation, not permission to expand the task or introduce infrastructure the codebase does not need.

Use the repository's local instructions, existing architecture, schema, tests, and documented domain boundaries first. Treat the article [API Security](https://www.geeksforgeeks.org/blogs/api-security-best-practices/) as the source of the security checklist, adapting it to the actual stack and threat model. Do not copy its example dependencies or assume Express, OAuth, JWT, a gateway, a WAF, or mTLS exists or is required.

## Before editing

Inspect the existing API surface and its real consumers. Locate route registration, authentication and authorization middleware, request schemas, response serializers, error handling, API documentation, tests, and persistence ownership. Check for public or external consumers before changing a contract or introducing a version.

Write down the affected resources, operations, identities, tenant/server ownership, sensitive fields, trust boundaries, and abuse-sensitive business flows. Preserve concrete security already present, including CSRF protection where applicable, backend authorization, idempotency, audit events, transactions, and server-side provider confirmation.

If the API contract is undocumented or the security boundary is unclear, investigate before editing. Do not hide uncertainty with a compatibility alias, permissive fallback, or unvalidated endpoint.

## Versioning

- Do not add `/v1`, `/v2`, or another version prefix merely as convention. Version only when incompatible contracts must coexist for confirmed external consumers or a provider contract requires it.
- Prefer domain-oriented paths such as `/api/orders` or `/api/servers` when there is one current contract.
- For a real breaking version, define the changed contract, consumers, migration/deprecation window, and removal condition. Keep authentication, authorization, validation, and audit behavior equivalent or explicitly document the security change.
- Do not maintain old routes, aliases, redirects, dual payloads, or deprecated wrappers for internal consumers by default. Update internal consumers and remove the old contract when the repository permits breaking changes.
- Keep API inventory and OpenAPI/Swagger documentation synchronized with the routes that are actually reachable. Mark genuinely deprecated external versions with an explicit sunset plan rather than leaving them undocumented.
- Never use versioning to conceal an unauthorized domain change or to avoid updating tests and consumers.

## Route and resource naming

- Name routes after domain resources, normally with plural nouns: `/users`, `/orders/:orderId`, `/servers/:serverId/analytics`.
- Use stable, lowercase, hyphen-separated path segments. Keep identifiers in predictable parameter positions and avoid leaking database implementation details.
- Use HTTP methods for ordinary CRUD semantics. Use an action subresource only for a real domain command that cannot be expressed clearly as resource state, such as `/orders/:orderId/cancel`.
- Keep nesting shallow and meaningful. A nested route must enforce authorization for every parent and child resource, not merely validate that the IDs are syntactically valid.
- Do not expose admin, internal, runner, debug, provider, or database terminology in a customer-facing route unless that is the actual supported contract.
- Keep route registration thin: routing selects the operation and security boundary; validation, domain behavior, and serialization belong in the existing appropriate layer.
- Use consistent status codes, content types, error shape, pagination, filtering, sorting, and cursor semantics already established by the codebase. Do not silently create a second convention.

## Security requirements

For every protected operation, verify both authentication and authorization server-side:

- Authenticate the caller using the repository's established mechanism. Validate token signature, algorithm, issuer, audience, expiration, and required claims when JWTs are used; never trust decoded claims without verification.
- Apply least privilege through scopes, roles, permissions, or policy checks. Enforce object-level authorization for every resource ID (BOLA), function-level authorization for privileged operations (BFLA), and property-level authorization for fields that may be read or written.
- Do not rely on frontend visibility, route obscurity, IDs being hard to guess, or a gateway alone as authorization.
- Validate and normalize every path parameter, query parameter, header, and body with explicit schemas and bounded sizes. Reject unknown or unsafe fields where mass assignment could expose data or privileges.
- Return only fields the caller is allowed to see. Never return access tokens, refresh tokens, provider payloads, secrets, passwords, private keys, or unnecessary personal data.
- Use HTTPS for API traffic. Use mTLS only when the actual service-to-service trust boundary requires it and the project supports operating it.
- Apply rate limits and resource quotas appropriate to the endpoint. Add idempotency for retried state-changing operations, especially payments, fulfillment, webhooks, and other financial or irreversible actions.
- Protect sensitive business flows from automation and replay; do not treat a syntactically valid request as proof that a business event occurred.
- For user-supplied URLs, use an allowlist where possible, validate the scheme and destination, block loopback/private/link-local/metadata ranges, and defend against redirects and DNS rebinding. Do not create SSRF-capable fetches casually.
- Treat third-party API responses as untrusted input. Validate shape, bounds, signatures, status, and provider state before persisting or acting on them.
- Keep secrets in the established secret store or protected environment mechanism. Never commit them, send them to clients, log them, or add a second environment-variable name as an unneeded alias.
- Use safe defaults in production: no debug traces, stack traces, permissive CORS, default credentials, or insecure fallback behavior. Set relevant security headers where the stack supports them.
- Log security-relevant events and request metadata without authorization headers, tokens, passwords, full payment data, or sensitive payloads. Monitor anomalies and preserve enough context for incident response.

## Implementation and clean code

- Keep the route handler understandable and small: authenticate, authorize, validate, call the existing domain operation, and serialize the result. Avoid a chain of controllers, managers, factories, repositories, and adapters without a concrete boundary.
- Put business rules in the domain/service code that already owns them. Do not duplicate authorization, pricing, ownership, payment confirmation, or state-transition rules in multiple routes.
- Prefer one canonical contract, one canonical configuration name, and one clear error path. Do not introduce compatibility shims, broad catch-all fallbacks, or duplicate DTOs without a real consumer.
- Use names that describe current behavior. Avoid `new`, `old`, `legacy`, `v2`, `final`, or vague names when the code is being established or renamed.
- Make invalid states difficult to represent: parse at the boundary, use narrow types/enums, constrain numeric and string ranges, and pass validated values inward.
- Keep provider-specific parsing at the integration boundary. Do not spread raw provider payloads or provider terminology through unrelated domain code.
- Prefer structured errors with stable machine-readable codes and safe human-readable messages. Do not reveal whether a sensitive resource exists when that distinction creates an enumeration risk.
- Preserve transactionality and idempotency for mutations. Make retries, timeout behavior, and partial failure explicit in tests.
- Add focused tests for authentication failure, authorization failure, object/property access, malformed input, oversized input, rate limits where applicable, replay/idempotency, sensitive-field omission, and the successful path. Include cross-user or cross-tenant ID-substitution tests for every ID-based resource.
- Update API documentation and tests with the final contract. Remove tests for contracts that were intentionally removed; do not preserve insecure behavior just to keep legacy tests passing.

## Final API change gate

Before declaring the work complete, verify:

1. the route has a clear resource name and method;
2. versioning is justified by a real consumer or provider contract;
3. authentication and every required authorization level are enforced in the backend;
4. inputs and outputs are explicitly bounded and validated;
5. secrets and sensitive data cannot leak through responses or logs;
6. SSRF, unsafe third-party data, abuse/rate, replay, and business-flow risks were considered where relevant;
7. tests cover negative security cases, especially BOLA/BFLA/property authorization;
8. API inventory and documentation match the reachable implementation;
9. clean-code changes did not create speculative abstractions or alter unrelated domains.

If a requirement conflicts with repository architecture or a documented domain boundary, surface the conflict and investigate. Do not weaken security or invent a compatibility contract silently.
