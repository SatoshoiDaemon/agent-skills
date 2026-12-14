# Redis and MongoDB in database architecture

Use these systems to solve a measured data-model or workload need. They complement PostgreSQL but introduce their own consistency, operations, resource, and failure modes.

## Redis

Redis is an in-memory data structure server often used for cache, ephemeral coordination, rate limiting, or queues. Decide whether each key is disposable cache or authoritative state before choosing eviction, persistence, replication, and recovery settings.

For cache-aside, define key scope, tenant/auth dimensions, TTL, invalidation, cache miss behavior, stampede protection, hot-key controls, max memory, and eviction policy. Cache loss should degrade to a bounded source load, not overload the database. Avoid stale authorization or cross-tenant values. Measure hit ratio over a meaningful interval together with source-query load and tail latency.

A Redis lock is not a replacement for a database constraint or transaction. Define leases, fencing/idempotency, network failure, and ownership if coordination must survive retries.

## MongoDB

MongoDB document modeling favors access patterns that benefit from embedding related data and atomic updates within a document; referencing can be preferable for large/unbounded or independently updated relationships. Avoid unbounded arrays and document growth that causes large reads/writes.

Use compound indexes aligned with filter/sort patterns, understand prefix coverage and multikey behavior, and run explain with execution statistics. Inspect documents examined vs returned, keys examined, winning plan, sort stages, and working-set/cache behavior. Each extra index has write and memory cost.

Connection pools are managed by the MongoDB driver, not PostgreSQL. Budget pools per process and topology, set timeouts, and account for replica-set/sharded-server connection multiplication. Prisma's MongoDB connector and lifecycle/version support are distinct from its relational driver adapters; verify the installed version. Prisma 7 has no MongoDB connector, and Prisma 8 status is subject to its release-candidate/early-access documentation.

## Decision boundary

Before adding Redis or moving data to MongoDB, compare the existing relational model, indexes, query shape, read/write patterns, consistency needs, and operational capacity. Document ownership of data, source of truth, migration, reconciliation, backups, and failure behavior.
