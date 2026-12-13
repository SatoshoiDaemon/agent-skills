# Database testing: PostgreSQL and Prisma

Test the database as part of the system's contract whenever persistence semantics affect correctness, privacy, authorization or recovery. A Prisma mock can validate branching in application code; it cannot prove SQL translation, relation behavior, isolation, RLS, migrations or PostgreSQL defaults.

## What to verify against PostgreSQL

- NOT NULL, unique, exclusion, check, foreign-key and deferrable constraints, including null and duplicate edge cases.
- Defaults, generated values, triggers, collations, timezone and type mappings.
- Query filters, ordering, pagination stability, aggregates, raw SQL and tenant scoping.
- Transaction boundaries, rollback after a mid-operation error, isolation level, deadlock handling and concurrent updates.
- Row-Level Security policies under the actual application roles, including owner/bypass behavior and absent tenant context.
- Migration forward execution, data preservation, rollback or forward recovery, lock duration, and old/new application compatibility.
- Connection and pool failures where recovery is part of the contract.

## Concurrency scenarios

Use at least two independent connections or application requests. Synchronize them with barriers around meaningful reads/writes to reproduce lost updates, uniqueness races, write skew, double claims or stale version checks. Assert the final invariant and each caller's documented outcome. A sequential unit test cannot validate isolation behavior.

PostgreSQL's Read Committed, Repeatable Read and Serializable behavior differs in details and server version; do not assume SQL-standard names alone determine outcomes. Pin the deployed major version and test the chosen isolation contract.

## Migration compatibility

For a rolling deploy, reason about old and new application binaries against old and transitional/new schemas. Use expand-and-contract when necessary: add compatible structure, dual-read/write or backfill safely, deploy code, then remove old structure after old clients are gone. Test data volume and lock behavior with representative synthetic data where operational risk warrants it.

Migration test questions:

- Can the migration run on an existing populated database?
- Are data transformations correct and repeatable?
- Can old code operate during the schema transition?
- Can new code tolerate rows written before the migration/backfill completes?
- What happens if the migration fails midway?
- Is recovery a rollback, forward fix, restore, or manual action?
- Are destructive DDL and lock duration acceptable?

Do not test only that a migration command exits successfully. Verify schema and data postconditions and application compatibility.

## Prisma-specific boundaries

- Unit-test domain decisions with a narrow typed mock or injected repository where that improves speed and clarity.
- Integration-test generated queries against the actual Prisma adapter, driver and PostgreSQL versions used by the application.
- Exercise create/read/update/delete mapping, nested relation behavior, transaction rollback, unique violations, nullability, raw queries, pagination and concurrent writes where relevant.
- Apply migrations with the project's real workflow, not a hand-built schema that bypasses migration drift.
- Be precise about Prisma version. Prisma ORM v6 examples may not apply to v7's configuration or driver-adapter behavior.
- Reset or isolate database state without bypassing triggers, RLS or transaction behavior that is part of the guarantee.

## RLS and tenant isolation

Create separate roles representing application callers; do not run every test as superuser or table owner, which can bypass policy. Test tenant A reading/writing its own rows, tenant A attempting tenant B access by guessed ID, missing or malformed tenant context, background/admin roles, and an operation rejected after a relevant state change. Assert the response and the absence of changed rows or emitted events.

## SQLite and memory caveat

An in-memory store can be useful for domain/unit tests and fast fixture setup. It is not an automatic substitute for PostgreSQL. Differences in type coercion, null semantics, date/time, collation, constraint enforcement, locking, transaction isolation, JSON, extensions and RLS can make a passing substitute test irrelevant to the deployed behavior.
