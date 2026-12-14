# Abuse and economic controls

Abuse prevention protects service availability, account integrity, business invariants and legitimate users. Separate security abuse, fraud detection and general capacity management: they may share signals but have different error costs, decision owners and appeal paths. No single IP, device fingerprint, CAPTCHA, WAF, fraud score or rate limit identifies a person reliably.

Apply `INV-01` deny by default, `INV-02` least privilege, `INV-03` complete mediation, `INV-06` defense in depth and `INV-15` no silent security bypass.

## Threat and control model

Inventory abuse-sensitive actions: registration, recovery, login, searches, scraping, invitation, message creation, quota-consuming operations, scarce resource allocation, credits, purchases, transfers, refunds, promotions, votes and one-time redemptions. Model attacker incentives and repeatable economic value, not only request volume.

Apply layered budgets by account, tenant, credential, operation, resource, destination, device/session, network and global capacity where appropriate. Use IP as a coarse signal with carrier NAT, IPv6 rotation, VPNs and shared networks in mind. Select distributed rate-limit state that satisfies the stated guarantee; per-instance local counters can be evaded across replicas. For expensive work, add admission control, bounded queues, deadlines, concurrency caps, cancellation, per-tenant fairness and backpressure. Keep error messages and retry hints from leaking account existence or enabling synchronization.

For business actions with value, enforce domain invariants transactionally at the authoritative state owner. Bind idempotency keys to authenticated principal, operation and request semantics; store results safely; set a retention horizon; reject conflicting reuse. Make replay handling and provider callbacks explicit. A rate limit does not prevent double redemption in a race, and an idempotency key does not prove the caller was authorized.

Balance false positives: progressive controls, step-up verification, queues, manual review, user-visible recovery and appeal may reduce disproportionate lockout. Define who can override controls, how overrides are audited and how controls avoid creating a denial-of-service vector against victims.

## Requirements

### ASR-ABUSE-003 — Costly operations have identity-aware resource budgets

- **Description:** Each abuse-sensitive operation MUST have an explicit resource/throughput budget or a documented reason and compensating control where a finite cap is infeasible. Controls SHOULD apply across relevant identity, tenant, resource and global dimensions rather than IP alone.
- **Justification:** An attacker can vary source addresses, accounts or payload shape to bypass naive throttling and consume shared resources.
- **Threat model:** Credential stuffing, scraping, spam, bot abuse, request flooding, multi-tenant starvation, denial of service.
- **Scope:** Public and partner-facing actions, expensive queries/jobs, signup/recovery, billing-impacting operations and high-volume internal work reachable by less trusted components.
- **Verification:** Test sustained and distributed synthetic traffic, per-tenant fairness, burst boundaries, bypass dimensions, concurrent instances and service degradation. Test legitimate-user recovery paths and denial behavior.
- **Evidence:** Declared budget, identity dimensions, distributed consistency assumptions, load fixture, outcomes and exceptions by endpoint class.
- **Normative references:** OWASP API Security Top 10 2023 API4/API6; NIST CSF 2.0; CWE-400.
- **Exception:** An uncapped operation requires owner, business rationale, isolation/quota alternative, alert thresholds, capacity assumptions and review date; absence of capacity data is `INCOMPLETE`.

### ASR-ABUSE-002 — Valuable state transitions resist replay and concurrency abuse

- **Description:** A value-bearing or irreversible operation MUST atomically validate authorization, current state, value/limit constraints and uniqueness/replay conditions with the resulting mutation, or use a protocol that provides equivalent consistency.
- **Justification:** Check-then-act races and duplicate retries can create money, access, credits or entitlements without authorization.
- **Threat model:** Double spend/redemption, race conditions, TOCTOU, idempotency-key confusion, replayed webhook.
- **Scope:** Payments, credits, inventory, reservations, quotas, password reset, one-time codes, account linking, promotions, webhook processing and irreversible admin actions.
- **Verification:** Use deterministic concurrent workers/barriers, duplicate requests, altered payload with reused idempotency key, process restart and callback reordering; assert a single valid transition and matching audit record.
- **Evidence:** State machine, transaction/isolation properties, concurrency test result, durable dedupe/idempotency policy, recovery behavior and external-system assumptions.
- **Normative references:** OWASP API Security Top 10 2023 API6; CWE-362; protocol/provider specifications for relevant transaction flow.
- **Exception:** A best-effort external side effect without atomic rollback requires an explicit reconciliation/saga policy, compensation, owner, bounded duplicate outcome and residual risk; it cannot be reported as exactly-once without proof.

## Measurement and limits

Calibrate thresholds using workload and abuse evidence, alert on false positives/false negatives, and review skew among user populations. Anomaly detection is probabilistic; it supports investigation, not deterministic authorization. Preserve privacy and retention limits for fraud signals. Do not expose the exact internal threshold if doing so materially enables evasion, but provide safe user feedback and appeal mechanisms.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [OWASP API Security Top 10](https://api-security.owasp.org/editions/2023/en/0x00-header/) | 2023; resource consumption and sensitive business-flow risk | OWASP project license; summarized |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable; authentication, business logic and resource controls | OWASP project license; linked |
| [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) | Rolling; Credential Stuffing, Authentication, REST and Logging topics | CC BY-SA 4.0; linked |
| [CWE-362](https://cwe.mitre.org/data/definitions/362.html) and [CWE-400](https://cwe.mitre.org/data/definitions/400.html) | Race and uncontrolled resource consumption weakness definitions | MITRE; cited |
