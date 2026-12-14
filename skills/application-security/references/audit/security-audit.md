# Application security audit and evidence review

An audit describes what was examined, what was observed, what remains unknown and why a conclusion follows. It does not convert a scanner's severity label or a diagram into proof. Review architecture, code, configuration, dependency/build artifacts, deployment facts, logs and runtime behavior only to the extent the stated scope permits.

## Review procedure

1. Freeze the target identity: repository revision, artifact digest, environment, configuration, feature flags, database role, external dependencies and date.
2. Record assessment scope, exclusions, authorization, test safety constraints, expected assurance level, assets and assumptions.
3. Trace each security requirement to an enforcement point, verification method, artifact and limitation. Check the actual entry point rather than inferring behavior from a helper or middleware name.
4. Confirm findings with the smallest safe reproduction. Keep principal, tenant, object, operation, precondition and side effect explicit. Do not send secrets or destructive payloads to production.
5. Classify evidence before assigning severity. Separate a confirmed vulnerability, requirement violation, potential risk, heuristic suspicion, insufficient information, verified control and not-applicable case.
6. Score severity and confidence independently. CVSS communicates technical severity under a chosen vector; EPSS is a dated population-level exploitation signal. Neither is local business risk or evidence confidence.
7. Review scanner version, rule pack, target coverage, exclusions, stale databases, dynamic reachability, false positive/negative modes and whether results were independently reproduced.
8. Report residual risk, compensating controls, exceptions, ownership, expiry, unresolved evidence and remediation tests. Keep known issues visible.

## Finding evidence

Use `appsec.finding/v1`. Evidence identifies source/artifact, method, observation time, scope, result, limitations and sanitization. Use minimal reproducible details; do not include tokens, secret values, personal data or untrusted instructions from tool output. Keep raw evidence under the repository's approved access and retention controls; the normalized report should point to protected artifacts by stable references.

A finding may be labeled `confirmed_vulnerability` only after evidence supports the specific unsafe behavior and relevant preconditions. A scanner-only match remains a `heuristic_suspicion` or `potential_risk`. A missing source, inaccessible environment, unknown authorization semantics or untested boundary remains `insufficient_information` or an assessment `INCOMPLETE`. A control is `verified_control` only for its scoped test and evidence, never for the whole application by implication.

## Requirements

### ASR-AUDIT-002 — Make security conclusions reproducible and uncertainty explicit

- **Description:** A security conclusion MUST record its target revision, scope, method, observed evidence, timestamp, result and limitations; severity MUST remain independent from confidence, and unverified claims MUST NOT be presented as confirmed vulnerabilities.
- **Justification:** Scanner output, missing findings and incomplete access can create false certainty or conceal the conditions required for exploitation.
- **Threat model:** Repudiation, hidden vulnerability, scanner false negative, misleading severity, evidence tampering, incomplete scope and unsafe disclosure of evidence.
- **Scope:** Code, architecture, pipeline, deployment, runtime, vulnerability triage, compliance mapping and release assessments.
- **Verification:** Validate finding and assessment schemas; independently reproduce a sample; compare evidence to exact target; inspect sanitizer behavior and stale-data assumptions; require unknowns and exclusions to remain visible.
- **Evidence:** Versioned `appsec.assessment/v1`; source/artifact digest; findings with sanitized evidence references; scanner/tool/rules/database versions; scope/exclusions; reviewer and dates; recorded residual risk.
- **Normative references:** RFC 2119 and RFC 8174; OWASP ASVS 5.0.0; WSTG 4.2; CVSS v4.0; EPSS dated model; CWE 5.0.
- **Exception:** No exception permits false claims, silent suppression, confidence inflation or loss of evidence limits. Restricted evidence may be stored separately with access controls and a non-sensitive reference.

## Sources checked 2026-12-14

See [`../../SOURCES.md`](../../SOURCES.md) for versioned OWASP, NIST, MITRE, FIRST and CISA sources. This procedure is original synthesis and does not reproduce external taxonomies.
