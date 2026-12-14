# Caching and derived data

A cache trades freshness, complexity, and memory for reduced repeated work. Measure the source query and define stale-data behavior before adding a cache. A cache does not repair a slow write path, connection leak, lock bottleneck, or unbounded result set.

## Cache-aside

On read, fetch a cache entry; on miss, read the database and populate with a bounded TTL. On write, update the source of truth and invalidate/update cache only after a durable commit. Failures between the database commit and invalidation create staleness; use versioning/outbox or reconciliation when correctness requires reliable propagation.

Cache key design must include every relevant tenant, authorization, locale, and query dimension. Never let a shared key bypass row-level authorization. Define negative caching and invalidation for deleted/renamed records.

## Stampedes and hot keys

When a popular key expires, concurrent misses can overwhelm the database. Use request coalescing/single-flight, jittered TTLs, bounded stale-while-revalidate, or controlled refresh. Protect hot keys with rate limits/backpressure and observe per-key skew. TTL jitter spreads expiry; it does not make stale values safe.

Redis is appropriate when measured read reuse, key cardinality, freshness, eviction behavior, and operational ownership justify an extra networked dependency. Choose eviction/memory limits and persistence/replication mode based on whether values are disposable cache or durable state. A cache eviction should not corrupt the source of truth.

## Database-native derived results

Use materialized views for repeatable relational aggregates when refresh schedule/staleness is acceptable and refresh cost is manageable. Incremental maintenance may need explicit application logic or extensions. Ordinary views do not store results; they rerun the underlying query.

Precomputed counters/denormalized fields need a clear atomic or asynchronous update owner, repair procedure, and consistency SLO. Validate under concurrent updates and retries.

## Evaluation

Estimate potential benefit from measured request frequency and source-query cost, not assumed hit rate. Benchmark hit/miss latency, DB load, p95/p99, memory, eviction, key cardinality, invalidation lag, stale reads, cache failure, stampede, and tenant isolation. Reconsider the cache when source SQL or workload changes.
