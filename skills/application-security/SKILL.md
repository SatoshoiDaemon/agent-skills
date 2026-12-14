---
name: application-security
description: Engineer, review, validate, diagnose, and maintain application security across architecture, code, APIs, mobile and web clients, data, distributed services, delivery, and operations. Use when security requirements, threat models, controls, vulnerabilities, or security evidence are part of the task.
metadata:
  short-description: Application security engineering with verifiable evidence
---

# Application Security Engineering

Security is an invariant of the system, not a feature flag or a release checklist. Design controls into the architecture, verify them at their effective enforcement points, preserve them during change, and report uncertainty honestly. This skill is agent-, language-, framework-, provider-, and runtime-agnostic. Its Python tools implement only the explicitly documented input formats; they do not claim general source-code scanning.

## Load knowledge progressively

Start with the core contract and select only the modules required by the change. Combine modules when a flow crosses boundaries. Load their linked references before changing or assessing controls.

| Module | Load when the task concerns | Reference |
| --- | --- | --- |
| `architecture` | system boundaries, design decisions, secure defaults | [secure architecture](references/architecture/secure-architecture.md) |
| `threat-modeling` | trust boundaries, threat enumeration, residual risk | [method](references/threat-modeling/methodology.md), [schema](assets/schemas/threat-model.schema.json) |
| `authentication` | human or workload identity proofing and authentication | [identity and authentication](references/authentication/identity-and-authentication.md) |
| `authorization` | permissions, policies, ownership, tenants, delegation | [access control](references/authorization/access-control.md) |
| `sessions` | cookies, sessions, JWTs, revocation and expiry | [session and token lifecycle](references/sessions/session-and-token-lifecycle.md) |
| `cryptography` | algorithms, protocols, randomness, key lifecycle | [cryptographic controls](references/cryptography/cryptographic-controls.md) |
| `secrets` | credentials, secret stores, rotation, workload identity | [secret lifecycle](references/secrets/secret-lifecycle.md) |
| `input-security` | parsers, injection, validation, encoding, unsafe deserialization | [input and interpreter boundaries](references/input-security/input-and-interpreter-boundaries.md) |
| `web-security` | browser controls, origins, headers, DOM, cookies | [browser boundaries](references/web-security/browser-boundaries.md) |
| `mobile-security` | mobile client storage, app links, IPC, platform controls | [mobile client boundaries](references/mobile-security/mobile-client-boundaries.md) |
| `api-security` | REST, GraphQL, RPC, gRPC, hooks and API contracts | [API contracts and enforcement](references/api-security/api-contracts-and-enforcement.md) |
| `data-security` | classification, privacy, isolation, retention, backups | [data lifecycle and isolation](references/data-security/data-lifecycle-and-isolation.md) |
| `distributed-security` | service identity, queues, caches, partial failure | [service and message boundaries](references/distributed-security/service-and-message-boundaries.md) |
| `file-security` | uploads, archive extraction, document processing | [untrusted content processing](references/file-security/untrusted-content-processing.md) |
| `abuse-prevention` | quotas, automation, fraud and economic abuse | [abuse and economic controls](references/abuse-prevention/abuse-and-economic-controls.md) |
| `supply-chain` | dependencies, build integrity, provenance, SBOM | [software supply chain](references/supply-chain/software-supply-chain.md) |
| `runtime-security` | deployment configuration, monitoring, containment | [runtime controls](references/runtime-security/runtime-controls.md) |
| `security-testing` | control tests, fuzzing, races, regression evidence | [security testing](references/security-testing/security-testing.md) |
| `incident-response` | detection, triage, containment and recovery | [application security response](references/incident-response/application-security-response.md) |
| `audit` | review findings, evidence quality, gate decisions | [audit procedure](references/audit/security-audit.md) |
| `remediation` | fixes, regression control, risk and exception closure | [remediation](references/remediation/remediation.md) |

The shared [contracts](assets/contracts.md), [invariants](assets/invariants/invariants.json), [requirements](assets/requirements/requirements.json), [finding schema](assets/schemas/finding.schema.json), [gate policy](assets/policies/security-gate-policy.json), and this section always apply. A module can be skipped only when its scope is demonstrably irrelevant; record that decision for an audit or gate.

## Normative language and requirements

This skill follows [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119.html) as clarified by [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174.html). Only uppercase **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** carry their defined normative meanings here. **MUST** is mandatory, **MUST NOT** prohibits an action, **SHOULD** is a strong recommendation that permits a reasoned exception, **SHOULD NOT** is normally inappropriate but context may justify it, and **MAY** is optional. The requirement force is limited to the stated scope and applicability. An architectural preference MUST NOT be promoted to a universal requirement without a cited basis or an explicit, applicable threat model or policy.

Every mandatory internal requirement has a stable `ASR-{DOMAIN}-{NNN}` identifier and records its description, rationale, related threat model, applicability scope, verification strategy, expected evidence, normative references, and exception conditions. See [`assets/requirements/requirements.json`](assets/requirements/requirements.json). External standard controls remain version-qualified references, for example `v5.0.0-1.2.5` for OWASP ASVS; never silently track a changing identifier as if immutable.

An exception MUST be explicit, narrow, time-limited, and authorized. It records the requirement or invariant, rationale, scope, accountable owner, risk residual, compensating controls, approver, evidence, and review/expiry dates. Silence, missing records, expired dates, or a generic “accepted risk” label do not create an exception. An exception preserves the underlying finding and risk; it does not make a control verified.

## Security invariants

Treat all fifteen invariants as design and review constraints. See [`assets/invariants/invariants.json`](assets/invariants/invariants.json) for each invariant's rationale, threat links, scope, verification and evidence.

1. `INV-01` Deny by default.
2. `INV-02` Least privilege.
3. `INV-03` Complete mediation.
4. `INV-04` Fail securely.
5. `INV-05` Secure defaults.
6. `INV-06` Defense in depth.
7. `INV-07` Separation of duties.
8. `INV-08` Server-side authority.
9. `INV-09` Explicit trust boundaries.
10. `INV-10` Tenant isolation.
11. `INV-11` Credential confidentiality.
12. `INV-12` Cryptographic integrity.
13. `INV-13` Data minimization.
14. `INV-14` Evidence-based verification.
15. `INV-15` No silent security bypass.

The implementation MUST NOT rely solely on client-side authorization or opaque identifiers; grant access after authorization-service failure; store plaintext or inadequately hashed passwords; invent production cryptography; disable TLS certificate validation to restore connectivity; log secrets; ship credentials in client code; build injection-prone queries; execute untrusted data without appropriate isolation; permit cross-tenant access without explicit authorization; expose administrative interfaces without adequate controls; disable security controls to satisfy tests; claim security without sufficient evidence; or conceal known vulnerabilities/residual risks. A proven applicable invariant violation blocks technical approval under the gate.

## Engineering workflow

1. **Scope and authority.** Identify assets, actors, entry points, data sensitivity, protected operations, tenants, dependencies, business invariants, release boundary, and allowed test environment. Separate observed facts, assumptions, and unknowns. Never infer deployment or provider controls from source code.
2. **Design.** Trace trust boundaries and security decisions; state who can do what to which resource, under what conditions, and what happens on partial failure. Use explicit, contextual trade-offs. Establish safe defaults before implementation.
3. **Model threats.** For meaningful boundary changes, create a versioned model that names actors, assets, flows, boundaries, threats, controls, assumptions, and residual risk. Combine STRIDE, abuse/misuse cases, attack trees, and attack-surface analysis as appropriate. A diagram is one view, not proof of completeness. Validate references with the local tool.
4. **Implement.** Enforce authorization and input constraints at the operation/resource boundary. Use platform cryptography and identity mechanisms; preserve tenant predicates and transaction invariants through all paths, including retries, caches, background jobs and administrative paths.
5. **Verify.** Derive positive and negative tests from requirements, policies, state transitions and threat scenarios. Include unauthenticated, other-user, cross-tenant, excess privilege, stale/revoked/expired credential, failure, replay, race and malformed-input paths where applicable. Pair automation with human review for business logic and deployment facts.
6. **Triage and remediate.** Separate verified vulnerabilities from requirement violations, potential risks, heuristic suspicions and insufficient evidence. Record the concrete principal, resource, trust boundary, result, sanitized evidence, cause, impact, reach, fix, regression test and limits. Do not suppress or relabel findings to pass a gate.
7. **Assess and maintain.** Evaluate the versioned gate, exceptions, evidence freshness and residual risks. Reassess when assets, flows, identity providers, dependencies, protocols or deployment boundaries change. Keep the source register and tool versions current.

Use [CWE](https://cwe.mitre.org/) to describe root causes and [CAPEC](https://capec.mitre.org/) to describe attack patterns when applicable. Use CVSS for technical severity context and EPSS as a dated exploitation-probability signal; neither substitutes for demonstrated impact, reachability, business context, or confidence. Check the [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) at triage time and record lookup time and result. OWASP Top 10 categories are awareness/prioritization aids, not a complete security-requirement specification.

## Executable toolkit

The `scripts/appsec` CLI uses Python 3.11+ standard library only, writes one structured JSON document to stdout, does not make network requests, and does not mutate analyzed inputs. See [`scripts/README.md`](scripts/README.md) for commands, exit codes, supported formats and limits.

```bash
cd skills/application-security
PYTHONPATH=scripts python -m appsec --help
PYTHONPATH=scripts python -m appsec threats validate --input examples/threat-model.minimal.json --render
PYTHONPATH=scripts python -m appsec requirements validate --input assets/requirements/requirements.json
PYTHONPATH=scripts python -m appsec gate evaluate --input examples/assessment.incomplete.json
PYTHONPATH=scripts python -m appsec authorization analyze --input examples/authorization-policy.safe.json
PYTHONPATH=scripts python -m appsec jwt inspect --input examples/jwt.synthetic.txt
```

The tooling validates structured declarations and normalizes supplied scanner output. It is not a general code scanner, cryptographic validator, proof assistant, legal compliance determination, or substitute for runtime/deployment verification. JWT inspection reports structure only and never verifies its signature. Secret detection is heuristic and must not echo matched values. Missing or unsupported semantics produce `INCOMPLETE` or an explicit unsupported-format error, never a clean bill of health.

Use the local [pattern and antipattern catalog](assets/patterns/catalog.json), [CWE-oriented vulnerability catalog](assets/vulnerability-catalog/catalog.json), and [external tool catalog](assets/tool-catalog/catalog.md) as progressive references. The selected ASVS denominator must be explicit and version-qualified; the bundled 5.0.0 ID/level index rejects nonexistent IDs and controls above the declared assessment level. A partial coverage file does not assert full application coverage or determine applicability automatically.

## Gate

Use [`assets/policies/security-gate-policy.json`](assets/policies/security-gate-policy.json) and `appsec gate evaluate`. The result is one of:

- **PASS** — every explicitly selected applicable baseline item links to a verified check with structured, in-scope, time-bounded evidence, and no blocking confirmed issue was found. The baseline-selection rationale MUST explain why those items are the applicable denominator for the target and release.
- **FAIL** — a blocking vulnerability or mandatory requirement/invariant violation is confirmed.
- **INCOMPLETE** — essential evidence, scope, applicability, verification, or required exception data is missing or invalid.
- **EXCEPTION** — one or more blocking risks remain formally accepted under valid, current, applicable exceptions.

Defaults block confirmed critical/high vulnerabilities, invariant violations, exposed credentials, tenant-isolation failures and authentication/authorization bypass. Missing essential evidence cannot PASS. Each evidence record declares a maximum age, expiry and rationale; the local gate checks timestamps within a five-minute clock-skew tolerance, artifact-file presence, SHA-256 and scope. It does not determine whether the baseline is exhaustive, whether artifact content proves the claim, or whether the target revision matches a deployment. PASS is limited to the explicitly selected baseline and supplied artifacts; it is not a declaration that the application is secure. Exceptions MUST NOT change severity, classification, or disposition to verified. Exit status: `0` PASS, `1` FAIL, `2` INCOMPLETE or invalid input, `3` EXCEPTION, `4` internal tool error. EXCEPTION is risk acceptance, not technical approval.

## Integrate with neighboring skills

This skill remains independently usable. Load existing skills when their concrete domain is in scope; share source evidence rather than copying their whole guidance.

| Existing skill | Complementary responsibility |
| --- | --- |
| `security-audit` | Source-first repository vulnerability review workflow; this skill supplies reusable requirements, schemas, modules and gates. |
| `api-security-practices` | API route/contract implementation conventions; this skill deepens threat modeling, authorization evidence, API classes and gates. |
| `best-practices-rls` | PostgreSQL row-level security policy design; apply it for DB-enforced tenant constraints and test the effective DB role/context. |
| `distributed-systems` | Distributed consistency, queues, retries and fault behavior; add security identity, authorization, revocation and partial-failure conditions. |
| `database-performance` | Query/index performance; account for tenant predicates, safe query construction and resource-abuse bounds without weakening isolation. |
| `prisma-best-practices` | Prisma/PostgreSQL implementation practices; preserve the owning persistence boundary and validate generated queries/policies. |
| `domain-boundaries` | Domain ownership and dependency direction; include security authority and trust boundaries in that model. |
| `ci-cd-engineering` | Pipeline architecture and provenance; apply this skill's secret, artifact integrity and security-gate requirements to the actual provider. |
| `software-observability` | Telemetry and diagnosis; add security-event semantics while excluding credentials and unnecessary sensitive data. |
| `testing-and-quality` | Test design, fixtures, mutation and distributed test methods; derive security-specific negative oracles from the threat model. |
| `modular-and-scalable-infrastructure` | Proportional infrastructure choices; don't add security infrastructure without a justified boundary or threat. |
| `pragmatic-engineering` | Contextual engineering trade-offs; mandatory invariants and evidence gates remain explicit constraints. |

## References, license, limits

Use [`SOURCES.md`](SOURCES.md) as the dated source and license register. It records versions/status, consultation date, scope and authoritative source. Standards, project docs and tool releases change; re-check official sources before version-sensitive implementation. Do not reproduce whole standards or cheat sheets; cite identifiers and link the source, review license terms before adaptation, and preserve required attribution. Labs and examples use synthetic local data only and are not evidence for a real target. No active testing against external systems is authorized by this skill.
