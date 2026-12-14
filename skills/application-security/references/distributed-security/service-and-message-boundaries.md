# Distributed application security

Distributed systems add identity, authorization, integrity and availability boundaries between processes, queues, caches, databases, regions and control planes. A private network, service name or signed transport authenticates neither the intended human principal nor each business action. Model the service and workload identities, message producers/consumers, queue administrators, retry/dead-letter flows, cache writers, identity/policy/key providers and failover paths.

Apply `INV-02` least privilege, `INV-03` complete mediation, `INV-04` fail securely, `INV-09` explicit trust boundaries, `INV-10` tenant isolation, `INV-12` cryptographic integrity and `INV-15` no silent security bypass.

## Service and message controls

- Authenticate each workload using an identity bound to a workload and environment. Use short-lived credentials or workload federation when supported and operationally sound; scope audience, purpose and expiration. mTLS can authenticate a transport peer but does not authorize its requested action.
- Authorize service calls at the resource owner using the delegated principal plus the calling workload, action and target resource. Prevent confused deputy behavior by preserving end-user authority and limiting service credentials to necessary operations.
- Define message integrity and producer authorization. A queue ACL governs access to the broker; consumers still validate schema, issuer, tenant/resource context, signature or provenance where required, timestamp, idempotency key and state transition. Never treat queue placement as proof of business authorization.
- Treat caches as replicas of authority. Include principal, tenant, resource, policy version and relevant claims in cache scope. Bound time-to-live by the revocation objective; invalidate on revocation or policy changes where needed. On cache miss or stale proof, reauthorize or deny the protected operation.
- Design retry and exactly-once assumptions explicitly. At-least-once delivery requires idempotent state transitions or dedupe state. Use transactions/outbox patterns where appropriate to bind business mutation and event emission. Do not claim exactly-once behavior across systems without evidence.
- Under partial failure, fail securely for protected operations. Circuit breakers and fallbacks may preserve availability but MUST NOT grant access or replay a mutation without its authorization and integrity conditions (`ASR-DIST-004`). Replication lag and clock drift affect token expiry, revocation, replay windows and audit order.
- Limit network paths and management surfaces; keep control plane identity, build/deploy credentials and runtime identities separated. Segment to reduce reachability while retaining application-level authz.

## Requirements

### ASR-DIST-003 — Distributed calls preserve identity, authority and message integrity

- **Description:** A protected service operation or queued action MUST authenticate its calling workload, validate the delegated or service principal, authorize the specific action/resource and verify integrity/replay semantics applicable to its channel.
- **Justification:** Trust can be lost or confused when a request crosses gateways, queues, proxies, retries or asynchronous execution.
- **Threat model:** Spoofed workload, confused deputy, forged event, replay, message tampering, tenant-context substitution, overprivileged service account.
- **Scope:** Service-to-service APIs, internal/admin services, queues, event buses, webhooks, scheduled jobs, multi-region replication and service mesh identities.
- **Verification:** Test wrong workload/audience, altered and duplicate messages, missing tenant/resource context, revoked caller and direct resource-owner invocation; inspect real identity trust configuration and broker ACLs.
- **Evidence:** Identity issuer/audience, workload mapping, authorization policy, message contract, signature/MAC or broker integrity properties, negative tests and deployment facts not visible from source.
- **Normative references:** NIST SP 800-207; OWASP ASVS 5.0.0; RFC 8705 where mutual TLS OAuth client authentication is used; protocol-specific broker documentation.
- **Exception:** Anonymous internal calls are not a default exception. A truly public action needs explicit public authorization semantics, abuse controls and narrow resource scope.

### ASR-DIST-004 — Revocation and partial failure have bounded security effects

- **Description:** Security-relevant caches, leases, tokens, replica decisions and failure fallbacks MUST have a declared staleness/revocation bound; protected actions MUST NOT use unavailable or stale authorization as an implicit allow.
- **Justification:** Outages and stale replicated state can preserve authority after revocation or bypass policy services.
- **Threat model:** Fail-open decision, stale privilege, race with revocation, cross-region inconsistency, duplicate side effect.
- **Scope:** Distributed authorization, identity, session, key, rate-limit and entitlement state; multi-region or cached systems.
- **Verification:** Race revocation against operation, inject policy service timeout, create stale cache/replica state, reorder retries, skew clocks and restart one instance; assert a bounded result and no unauthorized effect.
- **Evidence:** Staleness objective, cache/invalidation design, fault-injection tests, replica topology, side-effect result, measured clock assumptions and remaining modes.
- **Normative references:** NIST SP 800-207; OWASP ASVS 5.0.0; RFC 7009 where OAuth token revocation is used.
- **Exception:** A bounded stale-read mode MAY be accepted only for explicitly classified read-only data/actions, with precise maximum staleness, tenant scope, owner, compensating controls, expiry/review and residual risk. It cannot apply to privilege elevation, financial mutation or prohibited cross-tenant access.

## Test matrix

| Fault or adversarial condition | Security property to assert |
| --- | --- |
| Identity or policy service timeout | no protected allow; bounded safe error; no privilege-carrying retry |
| Revocation races mutation | order/transaction semantics prevent post-revocation unauthorized effect, or documented bounded semantics are enforced |
| Stale authorization cache | invalidated or rejected within declared bound; cache key includes tenant/resource context |
| Duplicate/reordered event | operation remains idempotent; stale transition rejected |
| Tenant claim absent or changed | no implicit default tenant; no foreign resource effect |
| Replica lag or region failover | data confidentiality and policy behavior remain within declared bounds |
| Queue redrive/dead letter | message cannot gain authority from operator routing or manual replay |

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) | Zero Trust Architecture, August 2020; identity-centric access architecture | U.S. government work; summarized |
| [RFC 8705](https://www.rfc-editor.org/rfc/rfc8705) | OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens | RFC Trust/legal provisions; cited |
| [RFC 7009](https://www.rfc-editor.org/rfc/rfc7009) | OAuth 2.0 Token Revocation | RFC Trust/legal provisions; cited |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable; security requirements and verification | OWASP project license; linked |
| [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) | v1.1; lifecycle controls, including secure dependencies and response | U.S. government work; summarized |
