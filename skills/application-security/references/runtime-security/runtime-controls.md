# Runtime security controls

Runtime security is the set of controls that remains effective in the deployed process and its operating environment. Source review cannot establish actual identity configuration, network policy, secret mounts, runtime policy, TLS termination, administrator access, telemetry delivery, backup access or production rollout state. Record those as external evidence requirements instead of assuming either presence or absence.

Apply `INV-04` fail securely, `INV-05` secure defaults, `INV-09` explicit trust boundaries, `INV-11` credential confidentiality, `INV-14` evidence-based verification and `INV-15` no silent security bypass.

## Control placement

- **Identity and access:** Assign workload identities to processes or deployment units; use short-lived, audience-scoped credentials where supported. Separate build, deploy, runtime and emergency identities. Remove default accounts and shared administrative credentials. Constrain operator actions and record privileged access.
- **Process and host:** Run with the minimum OS/container privileges, filesystem access, capabilities and network destinations needed. Separate mutually untrusted workloads. Resource limits and process isolation reduce impact but do not replace application authorization or input validation.
- **Configuration:** Parse config into a typed allowlist; reject unsupported or contradictory security settings. Defaults MUST be secure for the deployment context (`ASR-RUNTIME-003`). Do not expose debug mode, traces, stack dumps or test routes in production. Configuration drift and emergency overrides need an owner and audit trail.
- **Network and transport:** Limit reachable endpoints by trust need; authenticate service peers independently of network location. Validate certificates and names. Avoid plaintext fallback and never disable TLS verification to restore connectivity.
- **Observability:** Record security-relevant events with stable event names, actor/workload, action, resource class, decision, correlation ID and outcome. Exclude credentials, bearer tokens, private keys and sensitive payloads. Protect event integrity, access, retention and deletion.
- **Resilience:** Define availability controls that do not authorize more during outages. Test rate limits, queues, circuit breakers, identity/policy downtime, key-service outages, rollback and failover. Protect recovery, backups, restore tooling and incident access with equivalent or stronger controls.
- **Release and rollback:** Bind the running artifact to a reviewed source revision and expected deployment configuration; preserve rollback integrity and prohibit downgrade to known vulnerable artifacts without explicit scoped risk acceptance.

## Requirements

### ASR-RUNTIME-003 — Runtime configuration is bounded and fail-secure

- **Description:** A service MUST reject invalid or unknown security-sensitive configuration and MUST NOT enable permissive debug, identity, authorization, certificate-validation or network behavior as an automatic fallback.
- **Justification:** Runtime misconfiguration can invalidate source-level guarantees without changing application code.
- **Threat model:** Security misconfiguration, fail-open authorization, credential exposure, tampering with privileged operations.
- **Scope:** Production and production-like service configuration, deployment manifests, startup flags, feature flags and recovery modes.
- **Verification:** Inspect parsed/effective configuration; exercise invalid values and missing identity/policy dependencies; test startup and degraded behavior; compare intended config to deployed evidence.
- **Evidence:** Config schema and version, sanitized effective settings, deployment revision, negative test result, and any provider-side settings still unverified.
- **Normative references:** OWASP ASVS 5.0.0; NIST SSDF SP 800-218; CISA Secure by Design.
- **Exception:** A temporary operational override MUST use an explicit `appsec.exception/v1` record, limited scope, owner, residual risk, compensating controls, expiry and review. It cannot turn off invariant controls silently.

### ASR-RUNTIME-002 — Security telemetry supports response without disclosing secrets

- **Description:** Security-relevant decisions and incidents SHOULD be auditable and actionable; logs MUST NOT contain passwords, session IDs, access/refresh tokens, private keys or secret values. The required event and retention coverage MUST be tied to threat model and legal/contractual scope.
- **Justification:** Detection and forensics need reliable context, but logs are often broadly accessible and long lived.
- **Threat model:** Detection evasion, repudiation, insider misuse, secret theft from logs, privacy harm.
- **Scope:** Authentication, authorization, credential and key lifecycle, administrative actions, policy changes, data exports/deletion, security exceptions, deployment and incident handling.
- **Verification:** Search structured logging paths with synthetic canary credentials; verify redaction and access; prove representative events reach an authorized sink; test loss/duplication handling.
- **Evidence:** Event schema, synthetic test output, sink/access policy, retention config and blind spots; do not attach live log payloads with personal data.
- **Normative references:** OWASP ASVS 5.0.0; NIST CSF 2.0; NIST SSDF SP 800-218.
- **Exception:** Logging gaps may be risk-accepted only with a narrow reason, owner, compensating detection, residual risk, expiry and review. Credential logging is not an acceptable exception.

## Operational evidence and limits

Collect source revision, artifact digest, deployment configuration revision, effective identity and policy configuration, TLS/certificate evidence, network rule evidence, runtime security policy, operator access review, alert tests, backup/restore access and incident drill outcomes. Keep sensitive evidence redacted or access-controlled. A manifest or IaC diff is not proof the deployed state matches it. A container's non-root setting is not a full sandbox. A successful health check does not verify authorization or tenant isolation.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) | v1.1, February 2022; secure development lifecycle | U.S. government work; cited and summarized |
| [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework) | v2.0, February 2024; governance and lifecycle outcome structure | U.S. government work; cited and summarized |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable; application control verification | OWASP, link rather than reproduce |
| [CISA Secure by Design](https://www.cisa.gov/securebydesign) | Current principles/pledge consulted 2026-12-14; product outcomes and defaults | U.S. government publication; summarized |
