# PostgreSQL server tuning

Tune only after measuring the constrained resource and workload. Record current effective settings, source of each setting, restart/reload requirements, provider limits, and rollback. A setting that helps one query can destabilize concurrent work.

## Memory settings

- **shared_buffers** is PostgreSQL's shared buffer cache, not the whole filesystem cache. The OS page cache also matters. On a dedicated server, PostgreSQL docs give broad starting guidance, not a universal optimum; validate with working-set size and I/O evidence. Large changes may require restart.
- **work_mem** applies to individual sort/hash-like operations, not one allocation per connection. A query may have several such nodes and parallel workers; concurrent sessions multiply the possible memory demand. Temp spills are evidence to inspect, not a mandate to raise it globally. Consider per-role/session settings for a proven report workload with concurrency controls.
- **maintenance_work_mem** affects operations such as index creation and vacuum; it is not the same as regular query memory. Autovacuum may use autovacuum_work_mem or inherit an applicable setting. Budget simultaneous maintenance workers.
- **effective_cache_size** is a planner estimate of cache likely available to a query. It allocates no memory; an inaccurate value biases costing.

Avoid summing only shared_buffers and work_mem. Include backend memory, maintenance, parallel workers, extensions, OS cache, and other services.

## Connections and workers

max_connections increases potential backend/resource demand. Set it from a global client/pool budget and actual server capacity; keep reserved access. Use a pooler/backpressure before raising it to satisfy an unbounded client topology.

Parallel query depends on worker availability, per-query limits, cost thresholds, CPU, I/O, and concurrency. More workers can increase contention. Check planned/launched workers and the mixed workload before changing limits.

## WAL and checkpoints

Checkpoint interval/target and max_wal_size influence checkpoint frequency, WAL retention, and write smoothing. A checkpoint burst can raise latency; increasing WAL limits uses disk and can increase crash-recovery work. Inspect checkpoint statistics, full-page images, WAL generation, storage latency, replica lag, and archive throughput. Preserve required durability and recovery objectives.

WAL compression, synchronous commit, full-page writes, replication and archiving settings have durability/CPU/I/O trade-offs. Do not weaken them as a generic speed knob.

## I/O and CPU

Measure CPU saturation, run queue, I/O latency/throughput, memory pressure, temp files, and noisy-neighbor limits. Random vs sequential I/O, storage tier, cache state, and CPU architecture influence planner and benchmark results. Settings such as effective_io_concurrency and cost constants should reflect observed hardware/service characteristics and be tested; defaults are safer than arbitrary edits.

## Runtime settings review

Before changing a parameter:

1. Verify it exists in this exact server version and provider tier.
2. Confirm its scope: postmaster restart, SIGHUP/reload, database, role, session, or query.
3. Identify each workload it affects and the worst-case concurrent resource use.
4. Change one variable in staging or a controlled rollout; retain the prior value.
5. Measure query percentiles, throughput, errors, CPU/RAM/I/O, temp, WAL, checkpoints, and replica lag.

Managed databases may hide config files, restrict extensions, or override settings. Use the provider's supported configuration interface and limits; do not assume upstream superuser access.
