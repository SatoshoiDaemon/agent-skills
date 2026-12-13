# Boundary-testing workflows

## Implement integration tests

**Activate when:** the guarantee depends on a database, filesystem, network protocol, broker, object store or external service behavior.

**Inputs:** dependency/version, contract, test environment, isolation model, data setup, cleanup and desired failure cases.

**Read:** [integration testing](../integration-testing.md), [test doubles](../test-doubles.md), plus database/API references as applicable.

**Procedure:** provision a disposable or dedicated test dependency; apply production-like configuration/schema; establish readiness; use unique data; invoke the application boundary; assert the externally observable result and durable side effect; inject bounded failure where needed; clean up.

**Decision criteria:** choose a real dependency when its behavior is part of the guarantee; use emulator/fake only for documented semantics and disclose differences.

**Risks:** accidental production connection, cross-test contamination, unbounded retries, missing cleanup or resource contention.

**Validation:** verify exact dependency version and confirm the integration is actually exercised, not intercepted by a mock.

**Complete when:** test is isolated, reproducible, cleans resources and proves the named boundary behavior.

## Test database migrations

**Activate when:** schema/data rollout, Prisma/ORM change, destructive DDL, or mixed-version deployment can affect correctness.

**Inputs:** current and target schema, production-like synthetic dataset, old/new application behavior, versioned engine/ORM, deployment and recovery plan.

**Read:** [database testing](../database-testing.md), [integration testing](../integration-testing.md), [quality gates](../quality-gates.md).

**Procedure:** provision the target DB version; apply migrations from a prior supported schema with real workflow; assert schema and transformed data; exercise old and new code across transitional schema; test failure recovery and lock behavior as risk requires; inspect drift.

**Decision criteria:** choose rollback only if supported and safe; for irreversible/destructive changes specify forward recovery or restore. Use expand-and-contract for compatible rolling deploys where needed.

**Risks:** testing only an empty DB, wrong engine version, missing RLS role, long locks, old binary incompatibility or live-data exposure.

**Validation:** repeat migration from a fresh and populated fixture; verify constraints, RLS, application reads/writes and documented recovery.

**Complete when:** migration and compatibility evidence match the release path and residual operational risk is explicit.

## Test APIs and contracts

**Activate when:** request/response, event contract, backward compatibility, webhook or inter-service integration changes.

**Inputs:** OpenAPI/JSON Schema or message contract, consumer needs, auth policy, state effects, version support and target test server.

**Read:** [API and contract testing](../api-contract-testing.md), [security testing](../security-testing.md), [test design](../test-design.md).

**Procedure:** enumerate method/status/header/body semantics; derive valid, boundary, malformed, unauthenticated and unauthorized cases; verify persistence and events; run consumer contract plus provider verification where Pact is used; test idempotency/retries and old-consumer compatibility.

**Decision criteria:** schema checks cover structure; add semantic and side-effect assertions. Restrict generated traffic to controlled endpoints and synthetic data.

**Risks:** contract is too broad, provider stubs bypass validation, auth tests only hide UI, or error status follows a prohibited write.

**Validation:** run API-level cases against the application; inspect stored state/events after acceptance and rejection; verify exact schema/version.

**Complete when:** represented consumers and critical semantic guarantees have evidence; undocumented behavior is identified.
