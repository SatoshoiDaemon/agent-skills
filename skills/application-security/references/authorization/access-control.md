# Authorization and access control

**Scope.** Decisions that permit or deny a principal's action on a particular function, object, property, field, tenant, or delegated capability. Authorization runs after identity resolution where authentication is required, but remains an independent decision.

## Model the policy before choosing a mechanism

Write down subjects (users, services, anonymous callers), actions, resources, protected properties, relationships, tenant context, environmental attributes, policy owner, decision point, and enforcement point. Include create/list/search/export/bulk/background-job paths, not only read-by-ID endpoints. Record which attributes are authoritative and how quickly changes/revocation must take effect.

Select a policy model for the decision structure, not fashion:

| Model | Useful when | Security questions to verify |
| --- | --- | --- |
| RBAC | A manageable role vocabulary maps to job functions or product plans. | Who assigns roles? Can a role gain privileges by inheritance? Is activation/step-up required? Can roles cross tenant scope? |
| ABAC | Decisions depend on subject, resource, action, and environment attributes. | Which source is authoritative? Can the requester modify an attribute? How stale can it be? Do deny/permit rules compose predictably? |
| ReBAC | Access follows ownership, membership, sharing, delegation, or graph relationships. | Are relationship updates atomic with the domain action? What is the recursion/graph bound? How are cycles and stale tuples handled? |
| ACL | Resource-specific grants are small and directly reviewable. | Who can grant/revoke entries? Are inherited and explicit permissions explainable? Is the list bounded and audited? |
| Capability-based | Possession of a narrowly scoped reference conveys specific authority. | How is it unforgeable, audience/purpose/resource-bound, expiring, revocable, and protected from forwarding/replay? |

These models can be combined, but policy composition must be explicit. Avoid accidental “any permit wins,” contradictory default behavior, unbounded inheritance, or a broad administrative role that bypasses all object rules. A policy language and PDP (policy decision point) centralize decision logic; the PEP (policy enforcement point) still has to enforce every operation at the effective resource boundary. A central PDP is not an excuse for missing or bypassable PEPs.

## Enforce every action at the resource boundary

For each operation, derive the principal from trusted server-side authentication state, the requested action from the route/command, and the target resource from authoritative storage. Decide permission on the loaded resource and relevant relationships; never accept client-provided `owner_id`, role, tenant, price, `is_admin`, or policy attributes as proof. An unpredictable object ID reduces guessing but is not an access check.

Check function-level access for privileged operations, object-level access for every requested object, and property/field-level access for each returned or changed field. This applies to nested routes, batch endpoints, GraphQL resolvers, RPC methods, exports, search results, event consumers, scheduled jobs, and caches. The same object may be readable but not writable, or may expose only a subset of its properties. Explicitly filter responses and input schemas; broad object serialization and mass assignment can bypass field policy.

Bind tenant identity to the trusted principal and authorize the resource's tenant on every access. Query scoping should begin with the verified tenant predicate and resource-specific policy; a route guard alone is insufficient if lower layers can fetch an arbitrary object. Verify no cross-tenant path exists through alternate identifiers, admin/support tools, global search, background jobs, caches, shared object storage, exports, or direct database roles. Tenant isolation is a noninterference property: changing another tenant's records should not change what this tenant can observe or mutate, except for explicitly shared/aggregate outputs that the policy documents.

Database row-level security (RLS) can add strong defense in depth when predicates, roles, transaction boundaries, and connection pooling are correct. It does not automatically enforce API field/function policy. Test with the actual application role (not table owner or privileged migration role), across pooled connections and transaction aborts. Set tenant/user context transaction-locally, clear it reliably, and ensure an unset or stale context fails closed. Treat “bypass RLS,” superuser, and security-definer functions as privileged boundaries requiring review.

## Delegation, capability scope, and confused deputy

Delegated authority is constrained authority: record grantor, recipient, audience, action/scope, resource or tenant, expiry, revocation, and whether onward delegation is allowed. Never let a client turn an authenticated identity into ambient authority across every resource. When a service acts for a caller, preserve the caller's authorization context and the service's own identity; distinguish “the caller may request this” from “the service may execute this.” A service that uses its broad credential to carry out a caller-selected resource/action is a confused deputy unless it validates and constrains that request.

Prefer narrowly scoped, short-lived capabilities when possession-based access is useful. Keep secrets out of URLs where browser history, referrers, logs, and analytics may expose them. If a capability is intentionally bearer-style, include a real revocation or bounded lifetime plan and test replay and forwarding. Do not infer ownership from a signed or opaque ID if the server has not checked its authorization meaning.

## Failure, caching, and consistency

If a PDP, identity service, relationship store, or policy bundle is unavailable, permit only an operation that is explicitly classified as public or whose safe behavior is independent of that decision. Do not convert timeout, malformed response, unknown policy version, missing attributes, or cache miss into allow. For availability-sensitive systems, use a precomputed, integrity-protected, narrowly scoped policy snapshot only when its freshness bound and failure behavior are stated and tested.

Authorization caching is a security consistency decision. Cache keys must include all decision inputs that affect the outcome: principal, action, resource, relevant attributes/relationship/policy version, and tenant. Define maximum stale-positive duration and invalidation propagation for grants, role changes, tenant moves, ownership changes, suspensions, and revocation. A cache cannot provide immediate revocation if invalidation is eventually consistent. For high-impact actions, re-check at commit or use a transaction/lease/version guard that makes the authorization decision consistent with the mutation. A short TTL does not prove revocation correctness under clock skew, long-running requests, replication lag, or concurrent mutation.

## Policy analysis and negative test design

Represent permission matrices as explicit rows `(principal class, tenant, resource, action, properties, expected decision, reason)`. Check for uncovered rows, wildcard grants, contradictory rules, privilege inheritance cycles, grants wider than the requested scope, unreachable revocation, and paths with no enforcement point. Generate negative tests from the matrix: same-tenant peer object, foreign-tenant object, lower role invoking admin function, unauthorized field write/read, delegated token for wrong audience/action, absent attributes, PDP timeout, stale cache after revoke, and concurrent ownership/tenant change.

For policy-as-code, test both permit and deny cases and test composition at the PDP and at each PEP. Treat a policy simulator's sample decision as a fixture result, not proof that the production path invokes the same policy bundle. Version policy bundles and retain the exact version/hash with sanitized decision evidence. If policy explanations contain attributes or object existence, sanitize before exposing them to callers or logs.

## Requirements

### ASR-AUTHZ-001 — Deny by default and mediate each protected operation

- **Description:** Protected operations MUST have an explicit server-side authorization decision at the effective enforcement point. Unknown, missing, malformed, timed-out, or failed policy inputs MUST NOT grant access. Public operations MUST be explicitly identified as public.
- **Justification:** Authentication, a global middleware check, gateway policy, and route obscurity do not establish permission for every action/resource.
- **Related threat model:** Bypass, IDOR/BOLA, BFLA, confused deputy, policy-service outage, malformed/stale attributes; STRIDE elevation of privilege and tampering.
- **Scope:** Every protected operation including API handlers, nested/bulk actions, resolvers, workers, admin functions, and data export.
- **Verification:** Inventory reachable operations; trace each to PEP and decision source; test unauthenticated, authenticated-but-unprivileged, malformed/missing context, unavailable PDP, and success for an authorized principal.
- **Expected evidence:** Operation-to-policy trace matrix, policy version/hash, negative and positive test output, and a failure-injection result for policy/identity outage.
- **Normative references:** RFC 2119/8174 language as adopted here; OWASP ASVS 5.0.0 V8.3.1 (select level by context); OWASP Authorization Cheat Sheet.
- **Exceptions:** An operation may be public only through explicit threat-model classification and evidence that its data/action is intended for public access. Any other deviation requires a scoped formal exception with compensating controls and expiry.

### ASR-AUTHZ-002 — Authorize resource, function, and property access

- **Description:** Each request MUST verify access to the specific function and each resource/object involved, and MUST constrain returned or mutable properties to the caller's permissions. Client-controlled identifiers or ownership claims MUST NOT be used as the sole authorization basis.
- **Justification:** Endpoint authentication and object-ID unpredictability do not prevent BOLA/IDOR, BFLA, or excessive data exposure/mass assignment.
- **Related threat model:** Horizontal/vertical privilege escalation, object substitution, bulk access, property-level disclosure, mass assignment, confused deputy.
- **Scope:** Identifier-based reads/writes, nested objects, list/search/export, batch APIs, field-level APIs, and delegated actions.
- **Verification:** Substitute another user's and tenant's IDs, call privileged functions as a lower role, read/write every sensitive field, test batch partial failure, and compare serialized responses to role/property policy.
- **Expected evidence:** Route/command and field matrix; sanitized source path from principal and resource load to policy decision and serializer; executable negative-test results.
- **Normative references:** OWASP ASVS 5.0.0 V8.2.1–V8.2.3 (select level by context); OWASP Authorization Cheat Sheet; OWASP API Security Top 10 (BOLA, BFLA, object-property authorization).
- **Exceptions:** No exception for cross-tenant access without an explicit, narrow sharing/delegation grant. Other deviations require a formal scoped exception, data minimization, owner, residual-risk rationale, and expiry.

### ASR-AUTHZ-003 — Preserve tenant isolation

- **Description:** A tenant-scoped operation MUST derive tenant context from a trusted identity/policy source, constrain data access and side effects to that tenant, and reject cross-tenant access without an explicit authorized sharing grant.
- **Justification:** Missing tenant predicates or stale tenant context can expose or mutate another tenant's data even when the requester is authenticated.
- **Related threat model:** Cross-tenant data access, tenant confused deputy, cache key collision, connection-pool context leak, background-job scope loss, RLS bypass.
- **Scope:** Every tenant-aware read/write, database connection, cache, message, object store, worker, export, support/admin path, and shared aggregation.
- **Verification:** Run paired tenants with distinct synthetic sentinels; attempt ID substitution, query/filter manipulation, reused pooled connections, queued job replay, cache collisions, and admin/support paths; verify noninterference except documented shared outputs.
- **Expected evidence:** Tenant-flow map, policy/query/RLS configuration, actual-role integration test results, sanitized cross-tenant deny evidence, and a list of intentional cross-tenant grants.
- **Normative references:** OWASP ASVS 5.0.0 V8.2.2–V8.2.3 and V8.4.1 (select level by context); OWASP API Security Top 10:2023 (risk taxonomy, not a full requirements set); OWASP Multi-Tenant Application Security Cheat Sheet.
- **Exceptions:** No blanket exception is valid. Each intentional cross-tenant flow needs an explicit grant model, named scope, affected data, owner, auditability, revocation method, and verification.

### ASR-AUTHZ-004 — Bound cached and delegated decisions

- **Description:** Cached or delegated authorization MUST preserve all decision-relevant scope and MUST have a documented freshness, revocation, and failure policy. A service acting for a caller MUST NOT exercise broader authority than the authorized delegation and its own permitted operation.
- **Justification:** Stale allow decisions and overbroad workload credentials turn revocation or delegation into privilege escalation.
- **Related threat model:** Stale role/relationship, race with revocation, token replay, audience confusion, overprivileged service, confused deputy.
- **Scope:** Authorization caches, policy replicas, access tokens/capabilities, service-to-service calls, long-running work, and revocation paths.
- **Verification:** Race policy mutation/revocation with a protected operation; test wrong tenant/resource/audience/action, PDP partition, replica lag, stale cache, delegated token expiry/reuse, and downstream service behavior.
- **Expected evidence:** Cache-key/freshness design, revocation SLO tied to risk, delegation schema, credential scopes, concurrency/partition test output, and current policy-version evidence.
- **Normative references:** OWASP ASVS 5.0.0 V8.3.2–V8.3.3 and V10.4.5 for OAuth public-client refresh-token replay where applicable; RFC 9700 §§2.2 and 4.14; OWASP Authorization Cheat Sheet.
- **Exceptions:** Only a documented bounded stale-allow interval for named low-impact actions may be excepted; include max duration, affected principals/resources, compensating detection, accountable owner, and expiry. Failure must still deny high-impact operations.

## Sources and version/licensing record

Research checked **2026-12-14**. Source expression is paraphrased; links are for direct verification.

| Source | Version/date and scope | License/rights note |
| --- | --- | --- |
| [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) | Living series, accessed 2026-12-14; application authorization design and implementation guidance. | OWASP Cheat Sheet Series, CC BY-SA 4.0; attribution/share-alike applies if source expression is reused. |
| [OWASP API Security Top 10:2023](https://api-security.owasp.org/editions/2023/en/0x00-notice/) | Stable 2023 edition, accessed 2026-12-14; API risk-awareness taxonomy, not a complete requirements standard. | CC BY-SA 4.0; this skill references and paraphrases. |
| [OWASP Multi-Tenant Application Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) | Living Cheat Sheet Series page, accessed 2026-12-14; tenant context, isolation, caches, queues, data stores and operational lifecycle. | OWASP Cheat Sheet Series, CC BY-SA 4.0; this skill paraphrases. |
| [NIST SP 800-162 ABAC Guide](https://csrc.nist.gov/pubs/sp/800/162/upd2/final) | Final document dated January 2014, updated through 2019-08-02; ABAC definition and considerations. | NIST publication; generally U.S. public domain, but inspect for third-party content and credit source. |
| [OAuth 2.0 Security BCP, RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) | January 2025; OAuth token replay and refresh security where relevant. | IETF Trust terms under BCP 78/RFC 5378; linked and paraphrased. |
| [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) | Stable release May 2025; V8.2.1–V8.2.3 cover function/object/field access; V8.3.1–V8.3.3 cover trusted enforcement, consistency, and delegated service paths; V8.4.1 covers cross-tenant controls; V10.4.5 addresses OAuth refresh-token replay. | CC BY-SA 4.0; requirement identifiers are referenced, not reproduced verbatim. |
| [OWASP Cheat Sheet Series license](https://owasp.org/projects/cheat-sheet-series) | Project license record accessed 2026-12-14. | CC BY-SA 4.0. |
