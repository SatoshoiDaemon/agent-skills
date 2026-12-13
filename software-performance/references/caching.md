# Caching strategies

A cache moves work and storage across time or system boundaries. It helps only when reuse is likely and cache lookup, population, invalidation, and consistency costs are lower than recomputation or source access.

## Patterns and policies

- **Cache-aside:** application checks cache, loads misses from source, then populates. It is flexible but permits stampedes and stale entries without coordination.
- **Read-through:** cache fetches missing values; **write-through** updates cache and backing store together; **write-back** defers the backing write and needs durability/recovery guarantees.
- **TTL:** expires entries after a time; it bounds staleness only relative to its update policy and clock behavior.
- **LRU/LFU/adaptive eviction:** choose victims based on recency/frequency estimates. Metadata cost, access patterns, scans, and hot keys affect results.
- **Negative caching:** stores misses/errors briefly; distinguish authoritative absence from transient failure.

Measure hit/miss ratio alongside lookup latency, population work, serialized bytes, eviction rate, memory, backend load, freshness, and errors. A high hit ratio can still be a poor result if misses are expensive, entries are too large, or hit work costs more than the source.

## Failure modes and controls

Cache stampede happens when many callers simultaneously recompute/fetch an expired hot entry. Use bounded single-flight/request coalescing, jittered TTL, stale-while-revalidate, or controlled refresh. Bound refresh concurrency and ensure failures do not poison the cache indefinitely. Cache warming must not overwhelm the source.

Hot keys, skew, and uneven shards can saturate one node. Over-caching can increase serialization, network hops, invalidation complexity, stale reads, memory pressure, and cache pollution. A remote distributed cache can be slower than local recomputation for cheap values or small data. A second cache layer adds consistency and debugging costs.

Before introducing a cache, estimate hit rate from realistic access traces; compare local/shared/source lookup costs; define freshness and invalidation semantics; size memory including object overhead; then benchmark cold, warm, and expiry behavior. Validate correctness under concurrent writes and cache failure. A cache is not a substitute for bounding work or fixing an algorithmic bottleneck.
