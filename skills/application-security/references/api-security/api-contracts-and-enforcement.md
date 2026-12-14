# API security contracts and enforcement

An API exposes operations and data to principals across a protocol boundary. Inventory reachable methods, versions, schemas, callers, authentication modes, resource types, sensitive fields, side effects, limits, error semantics and deprecation owners. Include webhooks, GraphQL introspection, gRPC reflection, WebSockets, RPC, SSE, internal APIs and administrative planes. A route hidden from a UI is still callable if reachable.

Apply `INV-01` deny by default, `INV-02` least privilege, `INV-03` complete mediation, `INV-08` server-side authority, `INV-10` tenant isolation and `INV-14` evidence-based verification.

## Enforcement model

For each operation, define authentication, function permission, object ownership/relationship, property read/write rules, tenant scope, transaction requirements and abuse budget. Enforce the decision at the service boundary that performs the operation and bind it to canonical parsed inputs. Check authorization for each parent and child object; an authenticated request or valid ID does not imply object access. Apply output allowlists and reject or ignore unknown write fields according to a documented schema; silently binding caller fields to model objects creates mass assignment and property-level authorization risk.

Set explicit bounds for every parser and query: body and header size, nesting depth, batch count, pagination, sort/filter fields, GraphQL depth/complexity/aliases, streaming duration, response size, concurrency, timeout and cost. Bound downstream fan-out too. Include identity, tenant, resource and operation in the rate-limit model where applicable, with IP as one signal rather than the sole identity. Return only fields the principal can read and avoid existence distinctions when they enable enumeration.

Treat external API responses as untrusted. Validate schema, cardinality, content type, cryptographic signature where defined, redirect behavior and business-state transition before acting. For webhooks, verify the provider's documented signing construction over the exact raw bytes/timestamp, enforce replay windows and event idempotency, rotate keys, and acknowledge only after durable processing semantics are clear. Do not invent a shared signing format.

## Protocol-specific checks

- **REST/HTTP:** enforce semantics consistently at gateway and resource owner; respect proxy parsing, canonicalization, content type, cache keys and redirect behavior. HTTP status, method and CORS policy are not authorization.
- **GraphQL:** authorize resolvers and fields, not only the root route. Bound query cost, aliases, batching and nesting. Disable or constrain introspection only when threat model justifies; obscurity is not a security boundary.
- **gRPC/RPC:** validate message depth/size, method authorization, metadata, deadlines, reflection exposure and service identity. Proto types do not guarantee business constraints.
- **WebSockets/SSE:** authenticate connection and individual sensitive actions as necessary, limit subscriptions and message size, bind tenant/resource context, validate Origin where browser clients are used, and revalidate long-lived sessions/revocation.
- **Public/private/admin/internal:** trust is contextual. Private networks and internal labels do not grant authority. Admin operations need explicit privileged identity, narrower policy, audit and step-up controls proportional to impact.

## Requirements

### ASR-API-003 — Each API action enforces object, function and property authority

- **Description:** Every protected API operation MUST enforce applicable function-, object-, relationship-, tenant- and property-level authorization on the canonical resource and fields at the effective operation boundary. Middleware or gateway identity alone is insufficient unless it demonstrably enforces all required resource rules.
- **Justification:** APIs commonly expose caller-controlled identifiers and fields that can bypass UI constraints.
- **Threat model:** BOLA/IDOR, BFLA, property-level disclosure or mutation, privilege escalation, confused deputy, cross-tenant access.
- **Scope:** REST, GraphQL, RPC/gRPC, WebSockets, internal service calls, admin APIs, exports and background job handlers.
- **Verification:** Build positive and negative cases for unauthenticated, other-user, other-tenant, insufficient-role, protected-field and revoked-delegation scenarios; trace from parsed identifier to actual mutation/read and assert no forbidden side effect.
- **Evidence:** Operation inventory, policy/permission matrix, test principal/resource matrix, source or runtime enforcement point, sanitized test results, untested operations.
- **Normative references:** OWASP API Security Top 10 2023 API1/API3/API5; OWASP ASVS 5.0.0; CWE-862, CWE-639.
- **Exception:** There is no exception for unauthorized cross-tenant access. A public operation MUST declare its intentionally public resource and fields and preserve abuse and integrity controls.

### ASR-API-002 — API parsing and work are bounded by a declared resource budget

- **Description:** Publicly reachable or untrusted API operations MUST validate a versioned contract and place bounds on parser input, cardinality, downstream work and response size proportionate to their cost and abuse potential.
- **Justification:** Valid syntax can still trigger unbounded computation, fan-out, storage, query or financial cost.
- **Threat model:** Resource exhaustion, pagination abuse, expensive query, request smuggling through parser disagreement, business-flow abuse.
- **Scope:** Network-facing endpoints, webhook receivers, uploads, streaming and costly internal calls reachable from less-trusted principals.
- **Verification:** Exercise boundary and over-limit cases; measure downstream operations and cost where useful; test duplicate/retry semantics and parser disagreement across intermediaries; compare schema contract to actual handler.
- **Evidence:** Schema/version, limits and rationale, bounded test vectors, cost/fan-out oracle, gateway differences and unsupported consumers.
- **Normative references:** OWASP API Security Top 10 2023 API4/API6/API8/API9/API10; RFC 9110 and RFC 9111; CWE-400.
- **Exception:** A workload with no practical finite bound remains `INCOMPLETE` unless it demonstrates a budget, admission control, cancellation, isolation and monitoring; an owner records the residual risk (`ASR-API-002`). An unbounded cost path cannot be called verified.

## Contract verification

Generate tests from an OpenAPI/GraphQL/protobuf contract where applicable, then add security semantics the schema cannot express: principals, ownership, property policy, tenant consistency, redaction, quotas, replay and state transitions. Contract compatibility tests do not establish that runtime routes match the contract. Maintain an inventory from actual routing/build artifacts and compare it with documentation. Static scanning has limited understanding of object relations and business permissions; treat unmapped operations as `INCOMPLETE`, not safe.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [OWASP API Security Top 10](https://api-security.owasp.org/editions/2023/en/0x00-header/) | 2023 edition; awareness and API-specific risks | OWASP project license; summarized |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable; technical verification requirements | OWASP project license; use versioned IDs |
| [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) | Rolling; API Security, REST, GraphQL, SSRF, WebSocket and webhook topics | CC BY-SA 4.0; link and summarize |
| [HTTP Semantics, RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) and [HTTP Caching, RFC 9111](https://www.rfc-editor.org/rfc/rfc9111) | HTTP semantics/caching standards | RFC Trust/legal provisions; cite, do not reproduce |
