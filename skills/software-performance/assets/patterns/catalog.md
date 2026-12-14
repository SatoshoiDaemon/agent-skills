# Performance pattern catalog

Search this file by symptom, metric, or pattern name. These are candidates, not prescriptions. Select by workload and validate at the target boundary. Background: [investigation](../../references/investigation-methodology.md), [algorithms](../../references/algorithms-and-data-structures.md), [concurrency](../../references/concurrency-and-parallelism.md), [networking](../../references/networking.md), and [caching](../../references/caching.md).

## Bounded concurrency and backpressure

- **Problem / mechanism:** Too much in-flight work consumes memory or overloads a dependency. A semaphore, fixed worker pool, queue cap, or admission limit keeps work within a known envelope; backpressure slows producers or rejects excess work.
- **Symptoms / metrics:** Queue depth/age and timeouts grow; CPU, memory, connection count, or downstream errors rise with concurrency. Track offered/completed rate, in-flight count, queue wait, p95/p99, rejection, and resource use.
- **Applicability / expected benefit:** Useful when each task has measurable resource demand and the downstream has finite capacity; bounds memory and can improve goodput and tail latency under overload.
- **Trade-offs / regressions / contraindications:** Too-low limits underuse resources; queueing adds latency; a shared cap can starve priority work. Do not add a queue where immediate rejection is required or use a limit that ignores per-tenant fairness.
- **Alternatives:** Load shedding, per-dependency pools, rate limits, partitioned queues, or capacity changes.
- **Validation:** Sweep explicit caps under representative open/closed arrivals; compare goodput, tails, queue age, errors, and recovery. Confirm limits hold at fleet scale.
- **Example:** Fixed worker pool of 16 with a queue cap of 64, deadline-aware rejection beyond the cap.
- **References:** [concurrency](../../references/concurrency-and-parallelism.md), [load testing](../../references/load-testing.md).

## Batch small operations

- **Problem / mechanism:** Per-item network, syscall, database, or runtime dispatch overhead dominates useful work. Combine items to amortize fixed costs.
- **Symptoms / metrics:** High calls/bytes per useful operation, many tiny writes/requests, or profiles dominated by encode/dispatch. Track per-item CPU, round trips, payload, throughput, flush latency, and p99.
- **Applicability / expected benefit:** Independent small operations with acceptable grouping delay; lowers calls per item and may improve throughput.
- **Trade-offs / regressions / contraindications:** Larger buffers, memory use, first-item latency, retry blast radius, and partial-failure complexity. Avoid when latency deadlines are tight or operations require independent ordering/failure semantics.
- **Alternatives:** Vectorized API, bulk protocol, request coalescing, or reducing unnecessary work.
- **Validation:** Sweep batch size and flush delay under the real arrival pattern; verify result equivalence, p99, memory, errors, and payload limits.
- **Example:** Flush at 64 records or after 5 ms, whichever comes first.
- **References:** [networking](../../references/networking.md), [benchmarking](../../references/benchmarking.md).

## Reuse connections and sessions

- **Problem / mechanism:** Repeated DNS/connect/TLS setup costs add latency and CPU. Reuse a client connection or bounded pool across requests.
- **Symptoms / metrics:** High connect/TLS spans, low requests per connection, ephemeral-port churn, or pool wait. Track setup latency, reuse ratio, active/idle connections, timeouts, and downstream load.
- **Applicability / expected benefit:** Repeated calls to a compatible endpoint; amortizes setup and may improve goodput.
- **Trade-offs / regressions / contraindications:** Idle sockets, stale connections, uneven pool queues, per-host limits, and lifecycle leaks. Avoid sharing clients across incompatible trust/tenant boundaries or holding scarce connections idle without a cap.
- **Alternatives:** Protocol multiplexing, request coalescing, keep-alive, or fewer remote calls.
- **Validation:** Compare fresh vs reused connections at local and realistic network conditions; test server close, timeout, DNS rotation, pool exhaustion, and p99.
- **Example:** One HTTP client per service destination with a bounded max-connection count.
- **References:** [networking](../../references/networking.md), [tool catalog](../tool-catalog/tools.md).

## Data-oriented layout and locality

- **Problem / mechanism:** Pointer chasing and unused fields increase cache/TLB misses and memory bandwidth. Store fields contiguously or process records in cache-sized blocks.
- **Symptoms / metrics:** High cache misses/stalls, low useful throughput per byte, repeated scans over objects, or allocator pressure. Track cycles, cache/TLB events, bytes, instructions, and workload completion.
- **Applicability / expected benefit:** Hot, repeated traversal of large structured data where operations access a subset of fields; improves locality or SIMD opportunities.
- **Trade-offs / regressions / contraindications:** Conversion costs, code complexity, harder mutation, and poorer access to complete records. Avoid re-layout when data is small or object access patterns are mixed.
- **Alternatives:** Compact representation, index, streaming traversal, or algorithm change.
- **Validation:** Compare AoS/SoA or tiled layout with equivalent work on representative sizes and target CPUs; inspect memory, cycles, and end-to-end result.
- **Example:** Store active sensor values in a contiguous numeric column instead of loading every metadata field.
- **References:** [algorithms](../../references/algorithms-and-data-structures.md), [CPU and hardware](../../references/cpu-and-hardware.md).

## Coalesce duplicate work

- **Problem / mechanism:** Concurrent callers ask for the same expensive value. A single-flight key groups in-flight requests and shares one result.
- **Symptoms / metrics:** Bursts of duplicate backend calls on cache misses or hot keys. Track callers per key, origin calls, waiters, errors, and tail latency.
- **Applicability / expected benefit:** Same-key, side-effect-free or safely shareable work with bounded key cardinality; suppresses stampedes and origin load.
- **Trade-offs / regressions / contraindications:** Waiters inherit one request's failure/latency; cancellation and tenant isolation matter. Avoid coalescing personalized, non-idempotent, or security-sensitive work without key separation.
- **Alternatives:** TTL jitter, stale-while-revalidate, admission control, or source capacity.
- **Validation:** Synchronize concurrent same-key misses; measure duplicate work and waiter tails, then test failure, timeout, cancellation, and high-cardinality keys.
- **Example:** One in-flight refresh future per normalized public catalog key.
- **References:** [caching](../../references/caching.md), [patterns and anti-patterns](catalog.md).

## Cache a measured reusable result

- **Problem / mechanism:** Repeated expensive deterministic work or source reads dominate. Cache-aside, read-through, or local memoization reuses a bounded result.
- **Symptoms / metrics:** High repeated-key ratio and expensive source path. Track hit/miss rate, lookup cost, serialization, invalidation, stale reads, memory, evictions, and backend load.
- **Applicability / expected benefit:** Reuse is frequent, result size is bounded, freshness is defined, and lookup cost is below recomputation.
- **Trade-offs / regressions / contraindications:** Memory, stale data, invalidation races, stampedes, cache pollution, and extra network hops. Avoid caching cheap computations or rapidly changing/high-cardinality data without a clear policy.
- **Alternatives:** Fix algorithm/query, precompute, local data structure, or reduce repeated calls.
- **Validation:** Compare source-only, cold, warm, and expiry paths with realistic key skew; verify concurrent update semantics and failure fallback.
- **Example:** Cache a public reference lookup with a versioned key and short TTL.
- **References:** [caching](../../references/caching.md).

## Stream bounded data

- **Problem / mechanism:** Materializing a whole dataset increases memory and delays first output. Process incremental chunks and propagate backpressure.
- **Symptoms / metrics:** RSS grows with input size, long time-to-first-byte, or large copies. Track peak memory, chunk latency, throughput, cancellation, and downstream consumption.
- **Applicability / expected benefit:** Ordered/independent chunks can be processed incrementally and consumers accept partial delivery; bounds working set.
- **Trade-offs / regressions / contraindications:** More state/error complexity, partial responses, framing, and inability to revisit earlier input. Avoid when atomic output is required or data is small enough to fit comfortably.
- **Alternatives:** Pagination, mmap, bounded batches, or external sort.
- **Validation:** Increase dataset size beyond memory budget; verify bounded RSS, correct ordering, cancellation, slow-consumer behavior, and throughput.
- **Example:** Serialize rows to a response stream while respecting downstream writable backpressure.
- **References:** [memory management](../../references/memory-management.md), [Node.js and V8](../../references/runtimes/nodejs-and-v8.md).

## Incremental computation and indexes

- **Problem / mechanism:** Recomputing a whole result after small changes wastes work. Maintain derived state or an index updated from changes.
- **Symptoms / metrics:** Repeated full scans/rebuilds dominate update latency or CPU. Track update cost, query cost, invalidation work, storage, and stale-result incidents.
- **Applicability / expected benefit:** Changes are sparse and consumers reuse results enough to offset update and consistency costs.
- **Trade-offs / regressions / contraindications:** More state, update ordering, recovery/rebuild complexity, and drift risk. Avoid when updates are broad or read reuse is low.
- **Alternatives:** Optimize batch recomputation, use a better query/data structure, or accept recomputation.
- **Validation:** Replay realistic change sequences; reconcile incremental state against full recomputation and measure read/write mix, memory, recovery, and tails.
- **Example:** Maintain a per-tenant count map when events update only a few tenants at a time.
- **References:** [algorithms](../../references/algorithms-and-data-structures.md), [caching](../../references/caching.md).

## Choose a workload-matched algorithm

- **Problem / mechanism:** An algorithm's repeated work, asymptotic growth, or data-structure operations dominate. Replace it with an algorithm appropriate to data scale and access mix.
- **Symptoms / metrics:** Cost grows superlinearly with N, repeated scans, high comparisons, or memory overhead. Track time/space vs dataset size and realistic key distribution.
- **Applicability / expected benefit:** A measured hot path has an algorithmic bottleneck; improvement grows with workload size.
- **Trade-offs / regressions / contraindications:** More implementation complexity, constants, memory, and edge cases. Avoid choosing a theoretically better structure without measuring crossover and mutation costs.
- **Alternatives:** Reduce data volume, add an index, cache, batch, or choose a simpler algorithm.
- **Validation:** Compare equivalent outputs across representative sizes, skew, ordering, and mutation; include memory and asymptotic scaling.
- **Example:** Replace repeated list membership with a set when many membership queries reuse the same large collection.
- **References:** [algorithms and data structures](../../references/algorithms-and-data-structures.md).

## Keep hot work local

- **Problem / mechanism:** Remote communication or shared synchronization costs more than local computation. Move computation closer to data or partition ownership.
- **Symptoms / metrics:** High RPC/lock wait, repeated serialization, low useful CPU, and round-trip dominated traces. Track local vs remote time, bytes, calls, contention, and consistency lag.
- **Applicability / expected benefit:** Data can be partitioned or replicated with explicit consistency and routing rules.
- **Trade-offs / regressions / contraindications:** Stale replicas, skewed partitions, cache invalidation, migration, and extra memory. Avoid moving tenant-sensitive data across trust boundaries or accepting stale results silently.
- **Alternatives:** Batch calls, coalesce requests, reduce payloads, or tune pools.
- **Validation:** Compare end-to-end path and failure/rebalancing behavior, not just local CPU; verify consistency and per-partition tail latency.
- **Example:** Compute an aggregate on the same shard as its source rows.
- **References:** [networking](../../references/networking.md), [capacity planning](../../references/capacity-planning.md).
