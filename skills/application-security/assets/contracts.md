# Shared contracts

This file fixes the identifiers and semantics used across the skill. Modules MUST use these contracts or identify a deliberate, versioned extension.

## Normative language

Interpret uppercase **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** as specified by RFC 2119 and RFC 8174. In this skill, only uppercase forms carry those meanings. A preference becomes a MUST only when a cited requirement, declared threat model, or explicitly scoped policy justifies it.

## Stable identifiers

- Normative requirement: `ASR-{DOMAIN}-{NNN}`, for example `ASR-AUTH-001`.
- Invariant: `INV-01` through `INV-15`; numbers follow the canonical order in `assets/invariants/invariants.json`.
- Threat model: schema identifier `appsec.threat-model/v1`.
- Finding: schema identifier `appsec.finding/v1`.
- Security assessment/gate: schema identifier `appsec.assessment/v1`.
- Exception: schema identifier `appsec.exception/v1`.
- Pattern and antipattern: `PAT-{DOMAIN}-{NNN}` and `ANTI-{DOMAIN}-{NNN}`.

Do not recycle retired identifiers. A materially incompatible schema change gets a new major schema identifier.

## Finding status and dimensions

Finding `classification` MUST be one of `confirmed_vulnerability`, `requirement_violation`, `potential_risk`, `heuristic_suspicion`, `insufficient_information`, `verified_control`, or `not_applicable`. `severity` (`critical`, `high`, `medium`, `low`, `informational`) and `confidence` (`high`, `medium`, `low`) are independent. Only confirmed vulnerabilities and requirement violations receive an impact severity; other classes MUST use `null` severity. Evidence MUST be sanitized and sufficient to reproduce the claim without exposing credentials or unnecessary personal data.

Verification state is one of `verified`, `not_verified`, `blocked`, or `not_applicable`. A scanner result alone is not confirmation. Heuristic output MUST be labeled heuristic and MUST NOT be promoted to confirmed without independent evidence.

## Gate semantics

Gate `status` is `PASS`, `FAIL`, `INCOMPLETE`, or `EXCEPTION`. Exit codes are distinct: `0` PASS, `1` FAIL, `2` INCOMPLETE/invalid input, `3` EXCEPTION, and `4` internal tool error. A v1 assessment MUST declare its target revision, scope, versioned baseline, item applicability rationale, linked checks, and structured evidence. Every applicable item MUST link to at least one declared check; orphan checks, unknown registry IDs, stale or out-of-scope evidence, missing files, and SHA-256 mismatches yield INCOMPLETE. Evidence MUST declare `valid_until`; expired evidence and assessment/evidence timestamps more than five minutes in the future yield INCOMPLETE. The validity interval requires a rationale tied to control volatility and change triggers; this skill imposes no universal evidence age. Local evidence artifacts are capped at 5 MiB and resolved beneath the assessment file's directory by the CLI. Gate report references are positional and MUST NOT echo user-provided identifiers. A valid exception records and preserves the underlying risk; it is never a verified control or technical approval. Missing essential evidence yields INCOMPLETE. Confirmed critical/high vulnerabilities, confirmed invariant violations, credential exposure, cross-tenant access, and authentication/authorization bypass yield FAIL unless a valid applicable exception is supplied, in which case status is EXCEPTION and the risk remains visible. PASS covers only the explicitly selected baseline: it does not prove denominator completeness, artifact authenticity or meaning, target/deployment correspondence, or application security.

## Evidence and exceptions

Every verification claim records its source or artifact, method, observed time, scope, result, and limitations. Gate evidence MUST include an explicit validity basis, `max_age_seconds`, and `valid_until`; the gate checks the interval against observation, assessment, and current time. No universal age is imposed: the selected interval needs a rationale tied to the control's volatility and change triggers. Local gate artifacts are hash-checked, scoped to the assessment directory, and size bounded. Exceptions require a stable ID, one or more local `ASR-*` requirements, version-qualified known ASVS controls, or invariants, narrow scope matching the affected evidence, rationale, accountable owner, residual risk, compensating controls, authorization, created/expiry/review dates, and evidence. An ASVS reference uses its pinned version (currently `v5.0.0-*`) and is checked against the bundled official ID/level index; the index proves identifier existence only. The ASVS coverage analyzer MUST reject selected controls whose indexed level exceeds the declared assessment level. Expired, missing, blank, or out-of-scope exceptions are invalid. No tool may silently suppress a finding, relax a requirement, or convert a vulnerability into a control.

## Threat model interchange

The v1 threat model uses explicit IDs for systems, components, assets, identities, flows, trust boundaries, threats, and controls. References MUST resolve; endpoints MUST name components; a flow crossing a trust boundary MUST explicitly declare the boundary; every threat MUST link at least one asset or flow plus a control disposition; unresolved assumptions and residual risks MUST remain visible. A valid diagram or schema alone does not establish completeness.
