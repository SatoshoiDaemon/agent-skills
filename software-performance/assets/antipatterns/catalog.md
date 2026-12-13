# Performance anti-pattern catalog

Each entry names a signal to investigate, not a diagnosis. Confirm with representative measurements before changing code. Use [investigation methodology](../../references/investigation-methodology.md) and [statistical analysis](../../references/statistical-analysis.md) to test candidates.

## Premature optimization

- **Problem/mechanism:** Code complexity is added before a material bottleneck is known; effort targets intuition rather than limiting work.
- **Symptoms/metrics:** Hard-to-maintain specialized paths, no baseline, no demonstrated user/cost impact; changes lack repeatable measurements.
- **Applicability/expected value:** An optimization may be warranted only after an objective, workload, and hotspot are identified. The apparent short-term benefit is lower time in a guessed path.
- **Trade-offs/regressions/contraindications:** More bugs, maintenance and poorer readability; harmful when behavior or correctness is weakened for an unmeasured gain.
- **Alternatives:** Keep the clear implementation, add observability/benchmark coverage, or optimize an evidenced bottleneck.
- **Validation/example:** Record baseline before replacing a simple loop with manual SIMD. Test output equivalence, user metric, and maintenance cost.
- **References:** [methodology](../../references/investigation-methodology.md), [pragmatic engineering](../../references/resource-efficiency.md).

## Misleading microbenchmark

- **Problem/mechanism:** Harness, JIT, dead-code elimination, warmup, timer resolution, tiny sample, or unrealistic data overwhelms the measured operation.
- **Symptoms/metrics:** Large run-to-run changes, implausibly tiny duration, order-dependent winner, no end-to-end movement.
- **Applicability/expected value:** Microbenchmarks isolate a mechanism when carefully designed; the tempting benefit is a quick comparison.
- **Trade-offs/regressions/contraindications:** False confidence and overfitting; never extrapolate directly to system performance.
- **Alternatives:** Component/system benchmark, proper harness, or profiler on a representative workload.
- **Validation/example:** Benchmark multiple sizes, warmup, independent runs, realistic output consumption and report uncertainty. Do not accept one execution as a win.
- **References:** [benchmarking](../../references/benchmarking.md), [statistics](../../references/statistical-analysis.md).

## Unbounded concurrency

- **Problem/mechanism:** Tasks/connections grow with arrivals and outpace service, consuming memory and downstream capacity.
- **Symptoms/metrics:** Queue depth, timeouts, context switches, heap/RSS, errors, or p99 rise as concurrency increases; goodput plateaus/falls.
- **Applicability/expected value:** Some asynchronous overlap may help I/O; unconstrained spawning appears to maximize throughput.
- **Trade-offs/regressions/contraindications:** Resource exhaustion, cascading failure, starvation, and worse tails. Avoid for any externally influenced task count or finite dependency.
- **Alternatives:** Bounded pools, queue caps, backpressure, load shedding, per-dependency limits.
- **Validation/example:** Replace per-request task creation with a bounded pool and measure rate, in-flight work, rejection, p99, and recovery under overload.
- **References:** [concurrency](../../references/concurrency-and-parallelism.md), [load testing](../../references/load-testing.md).

## Excessive allocation

- **Problem/mechanism:** Temporary objects/buffers are created faster than useful work requires, adding allocator, GC, copying, or RSS cost.
- **Symptoms/metrics:** High bytes allocated per operation, frequent collections, promotion, pause tails, or memory bandwidth pressure.
- **Applicability/expected value:** Allocation reduction may help when allocation profile and workload correlate; object reuse can look attractive.
- **Trade-offs/regressions/contraindications:** Complex ownership and retained memory; avoid removing clarity or pooling objects without proof.
- **Alternatives:** Batch, stream, use compact representation, avoid duplicate transformations, or fix data flow.
- **Validation/example:** Compare allocation bytes/op and p99 with identical outputs; include retained heap and RSS, not only allocation rate.
- **References:** [memory management](../../references/memory-management.md), runtime-specific guide.

## Unnecessary object pooling

- **Problem/mechanism:** Pooling is applied without allocator/GC evidence; objects remain live and pool access/reset adds work.
- **Symptoms/metrics:** Larger live heap/RSS, contention, stale fields, little reduction in pause or CPU.
- **Applicability/expected value:** A bounded pool may help expensive reusable buffers with stable size/lifetime; expected benefit is lower allocation churn.
- **Trade-offs/regressions/contraindications:** Retention, memory spikes, data leaks across tenants, reset bugs, cache pollution. Contraindicated when objects are cheap/short-lived or the pool is unbounded.
- **Alternatives:** Reuse a scoped buffer, reduce allocations, use arena/lifetime alignment, or retain normal allocation.
- **Validation/example:** Compare pooled/unpooled allocation, live memory, contention and tails over sustained workload, including pool exhaustion.
- **References:** [memory management](../../references/memory-management.md).

## Cache stampede

- **Problem/mechanism:** Many callers miss or expire the same hot key and recompute/fetch concurrently.
- **Symptoms/metrics:** Origin request burst at expiry, duplicate work per key, source saturation, correlated p99 spikes.
- **Applicability/expected value:** Single-flight, jitter, or stale serving can prevent duplicate work; an ordinary cache looks sufficient until expiry.
- **Trade-offs/regressions/contraindications:** Coalescing can make callers share failure or stale data; avoid sharing results across principals or non-idempotent work.
- **Alternatives:** Bounded refresh queue, stale-while-revalidate, TTL jitter, capacity, or query de-duplication.
- **Validation/example:** Expire a hot key under synchronized load; count origin work and test timeout, cancellation, and failure.
- **References:** [caching](../../references/caching.md), [pattern catalog](../patterns/catalog.md).

## Over-caching

- **Problem/mechanism:** Cache lookup, serialization, network hop, memory, invalidation or stale-data cost exceeds saved work.
- **Symptoms/metrics:** High hit ratio but no goodput/latency gain; cache CPU/network or eviction pressure rises.
- **Applicability/expected value:** Caching should target repeated expensive work; high hit rate is often mistaken for value.
- **Trade-offs/regressions/contraindications:** More consistency bugs and operational complexity. Avoid caching cheap/high-cardinality or rapidly changing values without memory/freshness policy.
- **Alternatives:** Remove cache, use local memoization, improve source algorithm, batch, or reduce duplicate reads.
- **Validation/example:** Compare cache hit/miss/source paths, serialization, memory, freshness, and cost on realistic skew; test cold behavior.
- **References:** [caching](../../references/caching.md), [resource efficiency](../../references/resource-efficiency.md).

## Lock contention

- **Problem/mechanism:** A shared critical section serializes otherwise parallel work or creates convoying.
- **Symptoms/metrics:** Lock wait, blocked threads, low throughput as workers rise, long critical sections, CPU spin.
- **Applicability/expected value:** Sharding, batching, shorter locks, or local aggregation may reduce contention.
- **Trade-offs/regressions/contraindications:** More coordination/state and ordering complexity; lock-free replacement may burn retries or break correctness.
- **Alternatives:** Partition ownership, immutable snapshots, read-copy-update where supported, actor/message ownership, or reduce shared writes.
- **Validation/example:** Profile lock wait and throughput by worker count; verify race safety and fairness under the same workload.
- **References:** [concurrency](../../references/concurrency-and-parallelism.md), [CPU and hardware](../../references/cpu-and-hardware.md).

## False sharing

- **Problem/mechanism:** Independent frequently written variables share a cache line, causing coherence invalidations between cores.
- **Symptoms/metrics:** Native counters show high coherence traffic or poor scaling despite little logical sharing.
- **Applicability/expected value:** Padding or per-core aggregation may help after native counter/profile evidence; separate source variables can seem independent.
- **Trade-offs/regressions/contraindications:** Padding increases memory footprint and can worsen cache use; Python-level tests do not establish false sharing.
- **Alternatives:** Local counters and periodic reduction, cache-line-aligned partitioning, or no change.
- **Validation/example:** Native benchmark with controlled thread placement, hardware counters and multiple layouts; preserve result equivalence.
- **References:** [CPU and hardware](../../references/cpu-and-hardware.md), [concurrency](../../references/concurrency-and-parallelism.md).

## Event-loop blocking

- **Problem/mechanism:** Synchronous CPU/I/O work blocks the loop thread and delays unrelated callbacks.
- **Symptoms/metrics:** Event-loop lag, long tasks, spiky request tails despite low process CPU; trace shows long callback.
- **Applicability/expected value:** Move/blocking work to a bounded worker or use async API; async syntax alone can hide a synchronous call.
- **Trade-offs/regressions/contraindications:** Thread/process handoff, data copies, cancellation and pool contention; avoid unbounded offloading.
- **Alternatives:** Chunk/yield CPU work, reduce work, worker thread/process, or native async I/O.
- **Validation/example:** Profile loop lag and p99 during representative serialization; compare output and worker saturation.
- **References:** [Node.js/V8](../../references/runtimes/nodejs-and-v8.md), [Python](../../references/runtimes/python.md), [web performance](../../references/web-performance.md).

## Excessive serialization

- **Problem/mechanism:** Repeated encode/decode or overly verbose payloads consume CPU, allocate memory, and add bytes.
- **Symptoms/metrics:** Profiles point to serializers; high bytes/request, copy count, GC, or network time.
- **Applicability/expected value:** Reuse encoded forms, reduce fields, stream, or use a compact format when end-to-end cost is material.
- **Trade-offs/regressions/contraindications:** Schema evolution, debugging, CPU-for-bandwidth trade, and compatibility; binary formats are not automatically faster.
- **Alternatives:** Cache serialization, batch, avoid redundant boundaries, compression only when net benefit exists.
- **Validation/example:** Compare CPU, allocations, payload, latency and decode compatibility on actual schemas and sizes.
- **References:** [networking](../../references/networking.md).

## N+1 requests

- **Problem/mechanism:** A collection fetch triggers one remote/database request per item, multiplying round trips.
- **Symptoms/metrics:** Calls/request scale with result count; waterfall traces repeat similar spans.
- **Applicability/expected value:** Batch/fetch-join/request coalescing can reduce round trips; lazy access may appear simple.
- **Trade-offs/regressions/contraindications:** Large joins/batches can over-fetch, duplicate rows, or hold locks; avoid blindly loading every relation.
- **Alternatives:** Data loader, bounded batch, join, prefetch, or redesign response shape.
- **Validation/example:** Count calls as cardinality grows and compare query/request latency, payload, and memory.
- **References:** [networking](../../references/networking.md); for database execution internals, use `database-performance`.

## Excessive copying

- **Problem/mechanism:** Data is copied across layers, formats, threads, or runtimes more often than needed.
- **Symptoms/metrics:** Copy/memcpy profiles, high bandwidth, allocation peaks, large temporary buffers.
- **Applicability/expected value:** Ownership transfer, slices, scatter/gather, streaming, or zero-copy may remove a measured copy.
- **Trade-offs/regressions/contraindications:** Lifetime/aliasing bugs, pinning, fragmented buffers, API complexity; zero-copy may shift rather than remove cost.
- **Alternatives:** Reduce payload, batch, use compact representation, or accept a safe copy.
- **Validation/example:** Count bytes copied and compare end-to-end CPU/RSS/latency with correct ownership and concurrent mutation tests.
- **References:** [memory](../../references/memory-management.md), [OS and I/O](../../references/operating-systems-and-io.md).

## Inefficient data layout

- **Problem/mechanism:** Pointer-heavy or oversized records cause poor locality, wasted bandwidth, or excessive cache/TLB misses.
- **Symptoms/metrics:** Memory stalls, low throughput per byte, high cache misses in hot traversal.
- **Applicability/expected value:** Compact/AoS/SoA/tiled layout may help repeated hot scans.
- **Trade-offs/regressions/contraindications:** Conversion and mutation costs, readability, and different access patterns; do not infer from one synthetic array.
- **Alternatives:** Better algorithm/index, compact scalar representation, or keep existing layout.
- **Validation/example:** Profile counters on representative data and compare complete operation mix, memory, and conversion overhead.
- **References:** [algorithms](../../references/algorithms-and-data-structures.md), [hardware](../../references/cpu-and-hardware.md).

## Memory leak or accidental retention

- **Problem/mechanism:** Objects remain reachable after useful lifetime due to references, caches, listeners, queues, native allocation, or cycles.
- **Symptoms/metrics:** Live-set/RSS rises after equivalent phases, dominator paths persist, OOM or GC pressure grows.
- **Applicability/expected value:** Remove stale references or bound ownership structures after snapshots confirm retention.
- **Trade-offs/regressions/contraindications:** Premature release/use-after-free in native code, losing needed cache state; RSS alone is not proof of leak.
- **Alternatives:** Bound cache/queue, fix listener/task lifecycle, reclaim native buffer, or change allocator expectations.
- **Validation/example:** Repeat same workload/cleanup/GC phase, compare live-object retaining paths and RSS, then check sustained soak and correctness.
- **References:** [memory management](../../references/memory-management.md).

## Unbounded queues

- **Problem/mechanism:** Work is accepted faster than it can be serviced, so backlog and latency grow until memory or deadlines fail.
- **Symptoms/metrics:** Rising queue age/depth, growing in-flight work, timeout/retry storm, eventual OOM.
- **Applicability/expected value:** A bounded queue plus explicit reject/backpressure protects the system.
- **Trade-offs/regressions/contraindications:** Rejection can drop work; queue cap needs fairness and durability rules. Avoid a cap that discards durable jobs without an alternate path.
- **Alternatives:** Scale capacity, admission control, priority queues, deadline-aware shedding.
- **Validation/example:** Load above service rate and measure backlog, rejected work, latency, and recovery after arrivals stop.
- **References:** [foundations](../../references/foundations.md), [load testing](../../references/load-testing.md).

## Thread oversubscription

- **Problem/mechanism:** More runnable threads than useful CPU or downstream capacity create scheduling and cache overhead.
- **Symptoms/metrics:** Context switches, run queue, throttling, CPU time per operation and p99 worsen as workers increase.
- **Applicability/expected value:** Right-size pools and coordinate nested runtimes/libraries.
- **Trade-offs/regressions/contraindications:** Too few workers can underlap I/O; oversubscription is not defined by a fixed multiple for every workload.
- **Alternatives:** Shared bounded pools, workload-specific pools, async waiting, CPU affinity if measured.
- **Validation/example:** Sweep total thread count including BLAS/runtime workers; track goodput, p99, CPU quota/throttling and memory.
- **References:** [concurrency](../../references/concurrency-and-parallelism.md), [CPU/hardware](../../references/cpu-and-hardware.md).

## Abstraction overhead in a hot loop

- **Problem/mechanism:** Dynamic dispatch, wrappers, allocations, or callbacks occur at very high frequency and add measurable work.
- **Symptoms/metrics:** Profile attributes material CPU/allocation to dispatch path; call count × per-call cost is large.
- **Applicability/expected value:** Inline, specialize, batch, or simplify only when a measured hot path justifies it.
- **Trade-offs/regressions/contraindications:** Duplicated code and less extensibility; do not remove abstractions based on source appearance or a different runtime's behavior.
- **Alternatives:** Improve algorithm, cache a repeated result, or keep abstraction.
- **Validation/example:** Compare optimized release build and end-to-end workload; inspect generated profile/code if needed.
- **References:** runtime references, [benchmarking](../../references/benchmarking.md).

## Parallelizing work that is too small

- **Problem/mechanism:** Scheduling, serialization, and synchronization exceed the useful work per task.
- **Symptoms/metrics:** More workers increase wall time, CPU, and tail latency while task duration is tiny.
- **Applicability/expected value:** Larger chunks or sequential execution may win; parallelism is often assumed beneficial.
- **Trade-offs/regressions/contraindications:** Larger chunks can reduce balance or increase latency; avoid parallelizing a path already limited by memory or serial dependencies.
- **Alternatives:** Batch tasks, vectorize, algorithmically reduce work, or retain sequential execution.
- **Validation/example:** Sweep chunk size and worker count on realistic data; include startup and transfer costs.
- **References:** [concurrency](../../references/concurrency-and-parallelism.md), [algorithms](../../references/algorithms-and-data-structures.md).

## Rewrite in a lower-level language without evidence

- **Problem/mechanism:** A language rewrite is proposed before locating a CPU/memory hotspot; network, algorithm, database, or queue limit may remain unchanged.
- **Symptoms/metrics:** No profile or baseline, speculative speedup claim, migration proposal based on language reputation.
- **Applicability/expected value:** Native code may help a stable, measured CPU-bound kernel with meaningful time fraction.
- **Trade-offs/regressions/contraindications:** Integration, safety, staffing, build, observability, and maintenance costs; contraindicated when critical path is waiting or tiny.
- **Alternatives:** Improve algorithm, bound work, batch, native library/vectorization, or optimize the existing runtime.
- **Validation/example:** Estimate Amdahl bound, prototype equivalent kernel, measure end-to-end resource/cost and failure modes before planning migration.
- **References:** [methodology](../../references/investigation-methodology.md), [resource efficiency](../../references/resource-efficiency.md), runtime guides.
