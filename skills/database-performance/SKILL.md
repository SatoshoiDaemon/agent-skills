---
name: database-performance
description: Database Performance Engineering for SQL systems, especially PostgreSQL and Prisma. Use when designing schemas, optimizing queries, diagnosing production latency or contention, planning safe migrations, or assessing database capacity and scaling.
---

# Database Performance Engineering

Use this skill when database behavior materially affects application latency, throughput, reliability, or operating cost. It is project- and provider-independent. Adapt commands to the user's environment and available tools; do not assume a specific framework, hosting provider, observability product, or agent runtime.

## Operating contract

Start by identifying the engine and exact server, ORM, driver, adapter, proxy, and client versions. Confirm the workload, SLO, traffic shape, data size and distribution, concurrency, deployment topology, and whether the issue is new or chronic. Separate observed facts from hypotheses. Ask for sanitized plans, metrics, schema, and representative parameters when evidence is missing; never request credentials or production data unnecessarily.

Treat performance as an end-to-end path: request queueing, application work, pool acquisition, network, database execution, locks, storage, and result transfer. Establish a baseline before changing one factor at a time. Preserve correctness, authorization, tenant isolation, durability, recoverability, and bounded resource use. Prefer reversible, low-risk changes first; describe lock, WAL, disk, connection, and rollback implications before high-impact operations.

## Principles

1. Measure before optimizing; use the actual workload and representative data.
2. Preserve invariants and security while changing query, schema, or infrastructure.
3. Treat an ORM as an abstraction over SQL, not a substitute for understanding SQL.
4. Prefer set-based work where it reduces round trips without changing semantics.
5. Design indexes from measured filters, joins, ordering, selectivity, and write cost.
6. Bound concurrency, result size, retries, transaction time, and connection budgets.
7. Budget connections globally across replicas, workers, jobs, admin tools, migrations, monitors, and deployment surge.
8. Keep transactions short; do not hold them across external network calls.
9. Evaluate read amplification and write amplification together.
10. Evolve schemas compatibly and observe migrations and backfills.
11. Do not add caching, partitioning, sharding, or a new database before proving simpler SQL, indexes, and modeling are insufficient.
12. Verify improvements under mixed, sustained load, and record regressions and trade-offs.
13. Recheck version-dependent behavior against the installed versions and release notes.

## Default investigation loop

1. Define the symptom precisely: affected operation, p50/p95/p99, throughput, error rate, start time, blast radius, and target.
2. Locate time spent. Distinguish request queueing, ORM serialization, connection acquisition, server planning/execution, lock waits, network transfer, and client-side processing.
3. Capture a safe baseline: normalized query fingerprint, frequency and total time, representative parameter values, current plan, buffers/I/O, rows returned, pool state, wait events, and relevant resource telemetry. Redact literals and tenant identifiers.
4. Form one falsifiable hypothesis. Check estimates against actual rows, loops, selectivity, plan shape, cache state, lock graph, pool saturation, and version-specific behavior.
5. Choose the smallest intervention that addresses the measured cause. State correctness assumptions, operational risk, and an undo or forward-recovery path.
6. Compare before and after on the same data shape and workload. Keep the change only when user-facing latency or throughput improves without unacceptable cost elsewhere.

Do not read every reference for every task. Route to only the relevant material:

- Slow SQL, pagination, joins, aggregates, JSONB, full-text search, or bulk DML: [SQL optimization](references/sql-optimization.md) and [execution plans](references/query-execution-plans.md).
- PostgreSQL storage, MVCC, planner, WAL, estimates, or bloat: [PostgreSQL internals](references/postgresql-internals.md).
- Index choice or review: [indexing strategies](references/indexing-strategies.md).
- Prisma query shape, lifecycle, pooling, raw SQL, TypedSQL, or migration integration: [Prisma performance](references/prisma-performance.md).
- Pool wait, connection storm, PgBouncer, or serverless topology: [connection pooling](references/connection-pooling.md).
- Locks, isolation, deadlocks, queue workers, or retries: [transactions and concurrency](references/transactions-concurrency.md).
- Schema, tenant model, constraints, JSONB, or retention: [schema design](references/schema-design.md).
- DDL rollout, backfill, drift, rollback, or deployment compatibility: [migrations](references/migrations.md).
- Autovacuum, freeze age, table/index bloat, or routine maintenance: [vacuum and maintenance](references/vacuum-maintenance.md).
- Production evidence and telemetry: [monitoring and diagnostics](references/monitoring-diagnostics.md).
- Memory, WAL, checkpoints, workers, CPU, or managed-server settings: [server tuning](references/server-tuning.md).
- Replicas, partitions, archival, or sharding: [partitioning and replication](references/partitioning-replication.md).
- Cache proposal, invalidation, Redis, materialized views, or stampedes: [caching strategies](references/caching-strategies.md).
- Reproducible load tests or capacity forecasts: [benchmarking](references/benchmarking.md).
- Other engines: [MySQL and MariaDB](references/mysql-mariadb.md), [SQLite](references/sqlite.md), and [complementary NoSQL systems](references/nosql-complementary.md).
- Common failure modes: [anti-patterns](references/anti-patterns.md).
- Operational paths: [workflows](references/workflows.md).
- Reusable report formats: [audit](assets/performance-audit-template.md), [benchmark](assets/benchmark-report-template.md), and [migration review](assets/migration-review-template.md).
- Decision-quality exercises: [evaluation scenarios](evaluations/scenarios.md).

## Version awareness

The source snapshot in [sources](references/sources.md) was checked on 2026-12-13. At that date the PostgreSQL project documentation had moved to PostgreSQL 19, with PostgreSQL 15–19 listed as supported; providers may offer older or newer builds and can lag upstream. PostgreSQL 19 had only recently shipped, so check its release and migration notes before relying on new behavior.

Prisma documentation marked Prisma ORM 7 as the supported stable line and Prisma ORM 8 as a release candidate; Prisma 6 support had ended. Prefer the exact installed line's docs. The Prisma 7 guide describes driver adapters as the relational connection path, with pool defaults delegated to the chosen driver. Prisma 8 RC is a fast-moving, breaking preview: do not project its contract/query/migration APIs onto Prisma 7, or recommend it for production without checking its current status and the user's risk tolerance. See [Prisma performance](references/prisma-performance.md) and [the version log](references/changelog.md).

## Reusable PostgreSQL diagnostics

The SQL files in scripts are read-only diagnostics for supported PostgreSQL versions stated in each file. They use psql meta-commands where noted; run them with psql, not by pasting the whole file into an ORM query. For example:

~~~sh
psql -X -v ON_ERROR_STOP=1 --dbname "$DATABASE_URL" --file database-performance/scripts/database-health.sql
~~~

Prefer a least-privilege monitoring role. Privilege rules and visibility differ by release and managed service. Query text may contain sensitive literals; the bundled reports avoid returning it except for the opt-in slow-query report, which displays normalized statements and may still reveal schema or business details. Do not run diagnostic SQL at high frequency on an already overloaded system.

The bundled scripts are point-in-time evidence, not historical growth measurements. Statistics can reset, estimates can be stale, and unused-index counters do not prove an index is safe to remove. Validate any proposed change against the application's real query mix.

## Operational workflows

Use the workflow reference for explicit activation conditions, required evidence, investigation steps, interpretation, interventions, risks, and validation for:

- Slow query, broad database degradation, schema audit, Prisma review, index design, and N+1 investigation.
- Connection saturation, deadlocks/lock contention, table and index growth, and autovacuum diagnosis.
- Migration review, backfill planning, capacity planning, caching and partitioning decisions, and benchmarking.
- Pre-release performance review and post-deployment regression response.

## Safety and correctness

Never silently trade away foreign keys, constraints, transaction isolation, RLS, tenant boundaries, authorization, parameterization, durability, backups, or recoverability for speed. Explain meaningful behavior changes and verify them under concurrent access. Label operations as read-only diagnosis, reversible application/configuration change, routine maintenance, or high-impact DDL/rebuild/rewrite. For production-impacting changes, present a concrete rollout, monitoring, stop condition, and recovery plan before execution.
