# Security testing and verification

Tests verify explicit security properties under a stated scope. Derive cases from requirements, threat models, authorization matrices, state machines, data classes, resource budgets and failure behavior. Test the forbidden outcome as deliberately as the successful path. A passing suite proves only the checked properties under the test environment and oracle.

## Test classes

- **Positive and negative authorization:** anonymous, owner, other user, other tenant, wrong role, revoked delegation, protected property and administrative action.
- **Boundary and parser:** malformed, duplicate, oversized, nested, alternate encoding, conflicting headers and mismatched proxy/origin interpretation.
- **State and lifecycle:** invalid transition, recovery replay, MFA downgrade, session rotation, expiry, logout/revocation, identity link race and credential lifecycle.
- **Isolation and non-interference:** compare tenant A and B under a systematic principal/action/resource matrix; include caches, exports, search, events, background workers and errors.
- **Concurrency and transactionality:** simultaneous redemption, balance/reservation updates, duplicate webhook, idempotency key reuse, TOCTOU checks, retries, rollback and replica lag.
- **Partial failure:** identity/policy/key service outage, timeout, stale cache, queue redelivery, failover and cancellation; assert protected side effects do not occur without current authority.
- **Property-based and fuzz tests:** define invariants and generators for parser boundaries, role-policy composition, tenant predicates, token states and serialized inputs. Keep seed/corpus and resource limits reproducible.
- **Mutation testing:** mutate or remove an authorization check, tenant predicate, signature check, expiry comparison or output filter; require a test to fail. Mutation score alone is not coverage or proof.
- **Regression:** preserve minimal synthetic reproducer and assert the vulnerable outcome remains denied after each fix and supported compatibility change.

## Required workflow

1. State the property, attacker capability, preconditions and observable oracle.
2. Isolate a local fixture with synthetic identities, tenants, data and credentials. Do not use production secrets or external targets.
3. Record code/build/config/database role/protocol versions and exact test command.
4. Assert side effects, persisted state, external-call attempts and data returned, not only HTTP status or UI text.
5. Run the negative case before and after the fix when safe; add concurrency/fault coverage for non-atomic paths.
6. Sanitize output and state blind spots, skipped cases and environment differences.

The tool in this skill emits negative authorization cases from a declared matrix, but does not execute them. Property-based, fuzz, mutation and distributed tests require framework-specific adapters; this skill does not claim a universal adapter. Prefer the repository's native runner and record its version. Do not disable controls or weaken assertions just to obtain a green build.

## Requirements

### ASR-TEST-002 — Verify protected operations with negative and failure cases

- **Description:** Applicable protected operations MUST have reproducible tests for unauthorized principals, invalid or stale state, security dependency failure and forbidden side effects; a successful authorized path alone MUST NOT establish control effectiveness.
- **Justification:** Positive tests do not detect missing authorization, tenant filters, expiry handling, fail-open behavior or transaction races.
- **Threat model:** BOLA/IDOR, privilege escalation, cross-tenant disclosure, replay, race/TOCTOU, fail-open authorization, parser abuse and regression.
- **Scope:** Authentication, authorization, sessions, data access, file processing, distributed decisions, financial/business state transitions and release gates.
- **Verification:** Review the threat-to-test matrix; run negative, concurrency, revocation, expiration, replay and fault-injection cases where applicable; mutate a control and confirm its oracle fails; reproduce in an isolated environment.
- **Evidence:** Test source and command; pinned fixture/build; principal/resource matrix; assertion oracle and side-effect check; timestamp; sanitized result; limitations, nondeterminism and untested dimensions.
- **Normative references:** OWASP WSTG 4.2; OWASP ASVS 5.0.0; NIST SSDF SP 800-218 v1.1; CWE-362 and applicable weakness entries.
- **Exception:** A case may be omitted only when its precondition is demonstrably inapplicable; record the threat-model reason, alternate evidence, owner and remaining uncertainty. No exception permits disabling a control to make a test pass.

## Safety and limitations

Run active tests only against a target, environment, account set and time window explicitly authorized for that test. Default labs use local processes and synthetic state. This skill gives no authorization to scan external systems. An automated test suite cannot establish that every reachable operation, principal, tenant or production configuration was included.

## Sources checked 2026-12-14

See [`../../SOURCES.md`](../../SOURCES.md): OWASP WSTG 4.2, ASVS 5.0.0, NIST SSDF 1.1 and original project test-framework documentation. External content is linked and summarized, not copied.
