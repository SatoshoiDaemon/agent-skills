# Integration testing

An integration test should name the boundary it verifies and which parts are real. Use an ephemeral, isolated environment for systems whose behavior contributes to the guarantee. Testcontainers, local services, temporary directories and local HTTP servers are useful harnesses, not universal requirements.

## Plan the integration boundary

1. Identify the exact integration contract: serialization, query behavior, transaction, filesystem semantics, HTTP, broker, object store or service protocol.
2. Pin runtime and dependency versions, including image tags or digests when repeatability matters.
3. Start dependencies in a dedicated test network or isolated namespace. Never reuse a development or production database by accident.
4. Apply the production schema or migrations, configure least-privilege credentials, seed minimum data, and verify readiness by an observable health condition.
5. Run the application path that crosses the boundary. Assert the external effect through an independent read or provider observation.
6. Clean up in finally/hooks. Use unique schemas, databases, tenant IDs, object prefixes, queues or temp directories to tolerate parallel workers.
7. Record environment limitations: emulator, container runtime, service version, topology and behavior not represented.

## Choose dependencies

- PostgreSQL-specific query or locking behavior requires the supported PostgreSQL engine and version.
- Redis data structures, expiration, scripts or atomic behavior require the relevant Redis implementation/configuration.
- Filesystem contracts may depend on permissions, atomic rename, symlink handling, case sensitivity and platform.
- Broker tests need explicit delivery semantics, acknowledgement, redelivery and ordering assumptions.
- External services may be represented by a local emulator only when the required semantics are known and the emulator has been validated for them.

SQLite or an in-memory database is useful for fast tests if its own semantics match the guarantee. It does not automatically validate PostgreSQL types, collations, constraints, locking, isolation, JSON operators, extensions, RLS or query plans.

## Isolation and parallel execution

Avoid a shared global database state. Prefer one database/schema per worker or a transaction per test only when the code under test shares the same connection and does not spawn independent transactions. For tests that open additional connections or need commit visibility, transaction rollback fixtures may be misleading. Use unique keys, deterministic cleanup, bounded pool size and explicit worker budgets.

Do not rely on test order. Record container logs and migrations on failure. Readiness checks should test the service's actual ready condition, not a fixed startup sleep.

## Failure cases

Test connection refusal, unavailable dependencies, timeouts, partial writes and cleanup only when those conditions are part of the behavior. Verify retries are bounded and idempotent; a failure response alone does not prove a transaction rolled back or no duplicate message was published.
