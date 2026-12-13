# Prisma performance engineering

Prisma Client is an ORM abstraction that generates SQL and manages query execution through a runtime/driver. Query shape, adapter behavior, schema support, and migration semantics depend on the installed Prisma major/minor and connector. Inspect SQL and database plans when performance matters.

## Version boundaries first

At the 2026-12-13 source check:

- **Prisma 7** is the stable supported production line. Relational clients require driver adapters for direct connections; the Prisma 7 prisma-client generator requires an explicit output path. Connection URLs move to prisma.config.ts, ESM is the default packaging direction, middleware was removed, seeding is no longer automatically run by migrate dev, and generation is an explicit command. Follow the official upgrade guide rather than treating this list as exhaustive.
- **Prisma 6** used different connection-pool behavior and supported MongoDB. It is now unsupported. Do not carry its URL parameters/defaults into v7.
- **Prisma 7** has no MongoDB connector.
- **Prisma 8** is a release candidate as of this snapshot; RC APIs can break and its contract/query/migration model is not the v7 API. Its PostgreSQL upgrade path is separate, and connector maturity varies (MongoDB is Early Access in the current docs). Do not advise it as a stable production upgrade without checking current status and user constraints.

Pin Prisma CLI/client/runtime packages, adapter, driver, Node, and PostgreSQL versions in investigation notes. Review the exact major's release and migration guide.

## Client lifecycle and connection path

Create and reuse a client per long-lived process. Constructing one client per request creates pools repeatedly and can exhaust connections. In serverless environments, reuse a module-level client when the runtime preserves the process, but budget the maximum simultaneous warm instances and function copies. Shutdown should stop accepting work, drain in-flight requests, then close the shared client once.

For Prisma 7 PostgreSQL direct connections, a typical setup is:

~~~ts
import { PrismaClient } from "./generated/prisma/client";
import { PrismaPg } from "@prisma/adapter-pg";

const adapter = new PrismaPg({
  connectionString: process.env.DATABASE_URL,
  max: 8,
  connectionTimeoutMillis: 5_000,
  idleTimeoutMillis: 30_000,
});
export const prisma = new PrismaClient({ adapter });
~~~

Choose values from the global connection budget and observed waits, not this example. The adapter uses node-postgres; pool ownership and defaults therefore differ from the Prisma 6 engine pool. Official Prisma v7 docs snapshot these defaults: max 10, connectionTimeoutMillis 0 (no timeout), idleTimeoutMillis 10 seconds, and no connection lifetime timeout. Verify the installed adapter version; timeout meanings and driver options are separate from Prisma transaction/operation timeouts.

## Instrumentation and generated SQL

Use Prisma query event logging, OpenTelemetry/tracing, supported query comments, or a driver/database observability source to correlate request, query fingerprint, pool acquisition, database time, and result processing. Avoid logging raw parameters or PII. Query event duration may not include all pool wait, network, hydration, and application time; correlate rather than treating it as endpoint latency.

Inspect generated SQL with query logging or prisma.$on("query", ...) where the configured engine/adapter supports the event. Confirm query count, parameter types, casts, selected columns, join strategy, and transaction boundaries. Reproduce with EXPLAIN using safe representative values. Logging every query in production can add overhead and expose sensitive data; sample and redact.

## Query shaping

- Prefer **select** for the fields needed by a response. **include** is convenient but can pull wide rows or unbounded child collections. **omit** can exclude known large/sensitive fields where supported. Measure serialized and transferred bytes.
- Relation loading strategy is connector/version/preview-feature dependent. Prisma 7 docs still describe **relationLoadStrategy** behind the **relationJoins** Preview feature; PostgreSQL join strategy uses database-side lateral joins/JSON aggregation, while query strategy performs multiple queries and application-side merging. They trade DB CPU/row duplication against round trips/app CPU. Verify current docs, enable preview deliberately, and benchmark representative cardinalities.
- Prisma's dataloader/batching behavior applies only to documented compatible query shapes, such as eligible **findUnique** calls in the same event-loop turn. It is not a general guarantee that arbitrary loops or resolver patterns avoid N+1. Count SQL calls on a real request.
- Use **createMany**, **updateMany**, and **deleteMany** for set-based operations when semantics fit. **createManyAndReturn**/**updateManyAndReturn** availability is connector/version specific. Nested writes are convenient and atomic for related writes, but can create transactions and many SQL statements; inspect for large nested payloads.
- **aggregate** and **groupBy** push computation into the database; project only needed fields and bound result groups. For large reports, compare SQL plan and application transfer.
- Use stable cursor/keyset pagination for deep feeds; tie-break by a unique key and index the filter/order shape. Offset pagination remains useful for small result sets or direct page jumps.

## Transactions and concurrency

Use nested writes for dependent writes, the sequential transaction array for independent operations that should commit atomically, and interactive transactions for read/modify/write logic. Keep interactive callbacks short: no HTTP calls, queue waits, user prompts, or CPU-heavy work while holding a connection and locks.

Set isolation only when the invariant requires it. Serializable and repeatable-read transactions can fail and require bounded, idempotent retries for documented transient SQLSTATEs. Do not retry arbitrary errors or non-idempotent side effects. Keep an outbox or another durable handoff for external effects.

## TypedSQL and raw SQL

TypedSQL provides generated typed functions over static .sql files, but in Prisma 7 it remains Preview and uses a preview flag plus **prisma generate --sql**; generation needs a live database for type inference. Confirm connector/adapter support. It is a strong option for static, complex SQL whose query shape is hard to express in the Client API.

For dynamic or unsupported cases use **$queryRaw** / **$executeRaw** with parameterized tagged templates or safe SQL composition. Parameters protect values, not identifiers or arbitrary SQL fragments. Never concatenate user input into SQL. Unsafe raw methods require strict allow-listed identifier handling and review. Raw SQL can exploit PostgreSQL features absent from the Prisma schema, but those features must remain represented and tested in migrations/introspection workflows.

Choose conventional Client API for ordinary CRUD and maintainability; optimize query shape first; use TypedSQL where its current preview status and static query model fit; use parameterized raw SQL or native PostgreSQL features where they provide a measured benefit. Record why the abstraction boundary was crossed.

## Prisma schema and migrations

Use Prisma schema index/constraint features only after checking exact version/provider syntax. Prisma 7 can model B-tree (the default), Hash, GiST, GIN, SP-GiST, and BRIN indexes, sort order, and supported PostgreSQL operator classes. Partial indexes use `where` with the `partialIndexes` Preview feature. Prisma 7 schema cannot represent PostgreSQL `INCLUDE` columns, expression/function indexes, or `CREATE INDEX CONCURRENTLY`; add these through customized SQL migrations. Check introspection and drift behavior for every database-native feature the schema cannot express, and use a migration execution path that handles `CONCURRENTLY` outside a transaction block. See the [Prisma v7 database-feature matrix](https://www.prisma.io/docs/orm/v7/reference/database-features) and [migration guidance](migrations.md) for version-specific limits.

Views, triggers, functions, RLS policies, extensions, and other native features may need migration SQL. Prisma Migrate is a hybrid declarative/imperative system: generated SQL is reviewable and editable. Review it as SQL. For production use the documented deployment command and never use development commands that can reset a schema. Confirm the CLI's direct connection and application pool connection are appropriate for proxies.

RLS and connection pooling require careful context handling. Transaction poolers do not preserve arbitrary session state across transactions. Apply tenant/security context transaction-locally and test the exact role, adapter, pooler mode, and query plan. Performance changes must not move tenant authorization to a caller-controlled filter.

## Upgrade regression procedure

Record package versions and topology; compare baseline query count, generated SQL, parameter typing, pool size/timeouts, acquisition latency, and database plans. Test the same endpoints and data distribution after upgrading. Prisma 6-to-7 changes adapter and pool ownership; Prisma 7-to-8 is a separate RC migration. Do not infer a database regression from endpoint latency without separating ORM work, queueing, and SQL execution.
