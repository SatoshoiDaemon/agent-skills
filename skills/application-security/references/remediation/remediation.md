# Security remediation and regression prevention

Remediate the violated security property at its cause and enforcement boundary. A patch is not complete because it suppresses an alert, changes a status code or satisfies one reproducer. Verify equivalent entry points, alternate identities, tenants, asynchronous paths, caches, retries and administrative operations.

## Remediation method

1. Preserve the finding classification, evidence, target revision, severity/confidence rationale and risk owner while work is in progress.
2. State the root cause as a missing or incorrect invariant, policy, parser boundary, lifecycle transition, key handling, resource bound or failure behavior.
3. Find variants across the same sink, helper, route, field, protocol, tenant path and generated artifact. Review whether a shared abstraction can make the invalid state harder to express without creating a common bypass.
4. Implement defense at the operation/resource boundary. Preserve legitimate behavior with explicit tests rather than weakening a policy broadly.
5. Add a regression test that fails on the original behavior and asserts the forbidden outcome and side-effect absence. Add a manual verification alternative only with repeatable steps and an owner if automation cannot exercise the condition.
6. Test failure, concurrency, replay, expiry, revoked authority, rollback and older/newer clients where relevant. Verify migration and data/key compatibility.
7. Re-run the original reproducer and related test suite against the fixed revision; review the diff, generated outputs, configuration and release artifact.
8. Update root-cause searches, affected requirements, threat model, documentation, exception state and residual risks. Close the issue only when evidence is linked and fixes are deployed to the defined scope.

Never downgrade severity or suppress a finding solely to pass a gate. A true false positive requires evidence that the claimed precondition or unsafe behavior is absent in the target scope; retain rationale and source/tool version. A scanner suppression should be narrow, owner-assigned, time-limited where supported, and separately reviewed from the security finding.

## Requirements

### ASR-REMED-002 — Fix the root cause and preserve a regression oracle

- **Description:** A remediation for a confirmed vulnerability or mandatory security violation MUST address the root cause, search for equivalent variants, and provide a regression oracle that fails on the prior behavior or an explicit repeatable alternative verification.
- **Justification:** Local symptom changes and alert suppression leave alternate paths vulnerable and permit the defect to return.
- **Threat model:** Recurrence, variant vulnerability, partial fix, regression, unsafe migration, silent finding suppression and gate manipulation.
- **Scope:** Application code, identity/policy rules, schemas, dependencies, build/release artifacts, operational configuration, data migrations and incident fixes.
- **Verification:** Re-run original reproduction; search related sinks/entry points; exercise negative and failure cases; inspect fixed artifact/configuration; verify tests would fail if the control were removed or mutated where practical.
- **Evidence:** Root-cause statement; commit/artifact digest; variant-search scope; before/after test command and result; deployment confirmation if in scope; residual risk or exception link.
- **Normative references:** NIST SSDF SP 800-218 v1.1; OWASP ASVS 5.0.0; CWE root-cause mapping; OWASP WSTG 4.2 regression method.
- **Exception:** If an automated regression test is infeasible, record a repeatable manual oracle, reason, independent reviewer, owner and automation review date. No exception permits suppression without technical evidence.

## Sources checked 2026-12-14

See [`../../SOURCES.md`](../../SOURCES.md): NIST SSDF 1.1, OWASP ASVS 5.0.0, WSTG 4.2 and MITRE CWE 5.0. Original synthesis; external standards are linked, not reproduced.
