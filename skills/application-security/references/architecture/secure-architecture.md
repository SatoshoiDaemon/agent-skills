# Secure application architecture

Architecture review translates business security outcomes into enforceable boundaries. The system owner defines protected assets, allowed principals, operations, trust assumptions, failure behavior and evidence before selecting patterns. A component diagram without data flows, identities, sensitive fields, dependencies and operational failover paths is not a security argument. Use the normalized model in `appsec.threat-model/v1` and the companion threat-modeling module; keep assumptions and unknowns explicit.

## Design method

1. Identify assets and their confidentiality, integrity, availability, safety and privacy needs. Include credentials, authorization state, tenant data, cryptographic keys, audit records, build artifacts and recovery paths.
2. List principals (human, service, workload, administrator, agent/tool), their identity source, lifecycle, authority and revocation behavior. Distinguish authentication, authorization, delegation and federation.
3. Draw data and control flows, including asynchronous messages, caches, retries, callbacks, exports, backups, telemetry, support tooling and deployment control planes. Mark where parsing, execution, decryption, privilege change or cross-tenant selection occurs.
4. Mark trust boundaries where control, identity, ownership or validation assumptions change. Bound each credential and authorization decision to audience, operation, resource and lifetime. Treat network location as a signal, not identity.
5. Compare threat mitigations with failure modes: timeout, stale replica, unavailable policy service, partial write, replay, rollback, corrupted cache, key rotation, deployment rollback and emergency admin access.
6. Prefer controls that make an invalid state hard to express and keep enforcement close to the protected operation. Add independent layers where they fail differently; duplicated checks with the same bypass are not defense in depth.
7. Record each design decision, rejected alternative, assumptions, residual risk, owner and verification evidence. Revisit the model after a new integration, data class, authority, tenancy mode or deployment topology.

## Invariant application

Apply `INV-01` deny by default, `INV-02` least privilege, `INV-03` complete mediation, `INV-04` fail securely, `INV-05` secure defaults, `INV-06` defense in depth, `INV-07` separation of duties, `INV-08` server-side authority, `INV-09` explicit trust boundaries, `INV-10` tenant isolation, `INV-11` credential confidentiality, `INV-12` cryptographic integrity, `INV-13` data minimization, `INV-14` evidence-based verification, and `INV-15` no silent security bypass. These invariants do not choose one universal architecture. For example, centralized policy evaluation can improve consistency but introduce an availability dependency; local policy enforcement can improve resilience but create consistency and revocation risks. The threat model decides the acceptable trade-off.

## Requirements

### ASR-ARCH-003 — Explicit security boundaries and assumptions

- **Description:** An architecture review MUST name security-relevant assets, principals, components, entry points, data/control flows, trust boundaries, external dependencies, privileged actions, assumptions and residual risks. Unresolved facts remain unresolved in the assessment.
- **Justification:** Unstated trust assumptions and omitted flows hide authorization, injection, data-exposure and failure paths.
- **Threat model:** Spoofing, tampering, information disclosure, elevation of privilege, confused deputy, supply-chain compromise, partial failure.
- **Scope:** New or materially changed systems, security-sensitive features, trust integrations, tenancy, identity, data movement and deployment architecture.
- **Verification:** Validate the interchange model and references; review flows against code/configuration and operational dependencies; ask a reviewer to trace a protected action end to end. Schema validity is necessary but not completeness.
- **Evidence:** Versioned model, linked components/flows/threats/controls, reviewer, commit or design revision, unresolved questions and verification limitations.
- **Normative references:** RFC 2119/RFC 8174; NIST SSDF SP 800-218; OWASP ASVS 5.0.0 architecture and design requirements; CISA Secure by Design principles.
- **Exception:** Missing architecture evidence cannot be excepted into PASS. An explicitly scoped assessment MAY be `INCOMPLETE` with named excluded components and an owner/date to complete it; it MUST NOT imply whole-system assurance.

### ASR-ARCH-002 — Failure paths preserve authorization and integrity

- **Description:** Security decisions and protected mutations MUST NOT become permissive because of timeout, cache staleness, retry, replica lag, rollback or dependency failure. If the service cannot establish the required authorization or integrity property, it MUST reject or defer the protected action safely.
- **Justification:** Partial failure can turn an availability fault into privilege escalation, replay or inconsistent state.
- **Threat model:** Fail-open authorization, stale grants, confused deputy, TOCTOU, duplicate execution and cross-tenant leakage.
- **Scope:** Any distributed or stateful operation whose security depends on a remote policy, identity, key, queue, cache, replica or external provider.
- **Verification:** Fault-inject deterministic timeouts, stale/revoked state, reordered or duplicate messages, competing mutations and rollback; assert no protected side effect occurs without current authority.
- **Evidence:** Test inputs and versions, state snapshots, denied/accepted result, side-effect assertions, and fault modes not covered.
- **Normative references:** NIST SSDF SP 800-218; NIST SP 800-207; OWASP ASVS 5.0.0.
- **Exception:** A degraded mode MAY be accepted only when the threat model identifies the exact data/action, a bounded authority, independent compensating controls, owner, residual risk and expiry/review. It cannot override an applicable invariant or gate blocker.

## Architecture decisions and evidence

Use ADRs for decisions that materially change authority, trust, isolation, data classification, key ownership, availability/security trade-offs or incident blast radius. Capture: context; invariant(s); threat(s); options; enforcement point; failure behavior; migration/rollback; evidence; residual risk; owner; next review trigger. Do not confuse a control objective with a technology: a service mesh, gateway, policy engine, database RLS or private subnet supplies only the properties its configuration and enforcement path actually demonstrate.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) | v1.1, February 2022; lifecycle practices for producers | U.S. government work; cited and summarized, not reproduced |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable, published May 30, 2025; web application technical verification | OWASP project license; use version-qualified IDs and link to source |
| [CISA Secure by Design](https://www.cisa.gov/securebydesign) | Principles and voluntary pledge; consulted 2026-12-14 | U.S. government publication; summarized |
| [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) | Zero Trust Architecture, August 2020; architecture reference, not a mandate for a specific product | U.S. government work; cited and summarized |
