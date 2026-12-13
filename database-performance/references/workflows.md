# Operational workflows

These procedures define investigation shape, not mandatory tool brands. Use the least disruptive evidence source available. For each task, record the time window, exact versions, assumptions, baseline, actions, risk, owner, and validation result. Redact query values and tenant identifiers.

## 1. Diagnose a slow query

**Activate when:** One endpoint, job, or fingerprint misses its latency target.

**Need:** Query/fingerprint, representative parameter distributions, latency percentiles, call rate, schema, indexes, plan, and whether the statement is read or write.

**Investigate:** Separate app time and pool acquisition from database time. Rank normalized statements by total cost and tail latency. Run safe EXPLAIN first; use EXPLAIN ANALYZE only when executing the statement is acceptable, on representative parameters, ideally in a safe environment. Add BUFFERS and, where supported, WAL/SETTINGS. Compare estimated and actual rows, loops, rows removed, heap fetches, sort method/spill, buffers, and planning vs execution time.

**Interpret/intervene:** Large estimate error suggests stale or insufficient statistics, correlated predicates, skew, or parameter-sensitive plans; many loops with row growth suggest join amplification; broad reads may be a correct sequential scan. Test sargable predicate rewrites, narrower projection, a workload-matched index, join/rewrite changes, or bounded pagination. Indexes add write, storage, vacuum, and cache costs.

**Validate:** Compare the same parameter classes and concurrency, reporting p50/p95/p99, calls, buffers/I/O, CPU, result size, and writes. Confirm semantics and no regression in common cases.

## 2. Investigate broad performance degradation

**Activate when:** Many routes or queries slowed, throughput fell, or errors/timeouts rose together.

**Need:** Onset/deploy timeline, DB and app CPU/RAM/I/O, connection and pool metrics, waits, WAL/checkpoint activity, replication lag, query fingerprint changes, and saturation/error rates.

**Investigate:** Establish whether time is spent waiting for pool slots, locks, CPU, storage, network, or downstream work. Compare before/after query distributions and active sessions. Check long transactions, temp I/O, checkpoint pressure, autovacuum progress, and a recent deploy, schema change, traffic shift, failover, or statistics reset. Use health, connection, lock, and slow-query scripts at a cadence safe for the incident.

**Interpret/intervene:** A rising queue with stable DB execution suggests application concurrency or pool budget; rising waits/I/O/CPU suggests server saturation; a small set of new fingerprints suggests a rollout or plan change. Reduce or shed bounded load, pause unsafe batch work, restore a known-good app/config when evidence supports it, or target the measured bottleneck. Do not blindly raise pools or max_connections.

**Validate:** Track recovery in percentiles, errors, queue depth, waits, resource pressure, and replication lag. Preserve incident timestamps and verify no deferred work creates a second spike.

## 3. Audit a relational schema

**Activate when:** Reviewing a new schema, recurring data-access problems, or growth/tenancy risk.

**Need:** DDL/ORM schema, representative queries, entity cardinality, write/read mix, retention, tenant and authorization model, and migration path.

**Investigate:** Map important access paths to keys, constraints, and indexes. Check nullability, types, FK targets and referencing indexes, uniqueness, cascades, hot rows, wide/TOASTed values, high-churn columns, soft-delete and retention patterns, tenant predicates/RLS, and likely data growth. Compare normalization to measured read/write patterns.

**Interpret/intervene:** Missing integrity or an unbounded relation can cause correctness or resource failures; duplicate/overlapping indexes can add write cost; high churn on indexed columns inhibits HOT updates. Propose constraints and indexes from access paths, not naming conventions. Denormalize only for a demonstrated workload and define consistency ownership.

**Validate:** Review query plans on representative data, test invariants and tenant isolation under concurrent access, estimate write/storage impact, and rehearse migration steps on a production-shaped copy.

## 4. Review a Prisma implementation

**Activate when:** Latency, connection use, query count, or upgrade behavior involves Prisma.

**Need:** Prisma CLI/client and adapter versions, generated client setup, runtime topology, query API/code path, SQL logs/fingerprints, pool settings, query count and trace timings.

**Investigate:** Verify one reused client per long-lived process and one bounded pool per process. Inspect generated SQL and parameter shapes. Check select/include/omit size, relation loading strategy availability, N+1, batch operations, transaction scope, raw query parameterization, result hydration, and Prisma-vs-driver timeout layers. For Prisma 7, inspect pg adapter defaults rather than assuming Prisma 6 URL options still govern the pool.

**Interpret/intervene:** More calls often indicate N+1 or unbatched work; high rows/bytes indicate overfetch; pool wait indicates aggregate concurrency or a pooler issue, not automatically slow SQL. Prefer a targeted select/include, supported batching, createMany/updateMany/deleteMany, a measured relation strategy, TypedSQL or parameterized raw SQL, in that order only when each fits.

**Validate:** Compare SQL count, row and byte counts, pool wait, query latency, app CPU, type safety, and transaction semantics. For upgrades, use the exact major's migration guide and test with its adapter/driver versions.

## 5. Design an index

**Activate when:** A measured query reads, sorts, joins, or checks uniqueness inefficiently.

**Need:** Query text with values redacted, WHERE/JOIN/ORDER BY, representative value frequencies, plan, table size, write/update rate, existing index definitions and usage window.

**Investigate:** Determine selectivity and correlation; identify equality, range, join, order, and projection columns. Check operator family, collation, null ordering, partial predicate, expression, and visibility-map coverage. Compare a composite index's leftmost prefix to actual filters/order; evaluate INCLUDE only for plausible index-only reads.

**Interpret/intervene:** A sequential scan can be cheapest for small tables or low-selectivity reads. Bitmap scans can combine indexes. B-tree suits equality/range/order; GIN suits many-to-many component/search; GiST/SP-GiST suit specialized operators; BRIN suits physically correlated large data. Stage one index at a time; concurrent creation avoids a blocking write lock but still uses resources and has failure/invalid-index states.

**Validate:** Compare plan and workload under read/write load; inspect size, write latency, WAL, cache pressure, and maintenance. Observe use over representative peak and reporting cycles before considering removal. Never drop from counters alone.

## 6. Investigate N+1

**Activate when:** A request emits query count proportional to returned parent rows or trace spans repeat the same shape.

**Need:** One request trace, query fingerprints/count, result cardinalities, Prisma relation API or application loop, and parameterized SQL.

**Investigate:** Count round trips per request and identify the repeated child lookup. Check whether relation access is lazy/application-loop driven, whether Prisma batching applies to this exact resolver/query shape, and whether the collection is bounded.

**Interpret/intervene:** Compare a nested read/select-in pattern, explicit set-based query with IN/join, request-scope batching, or a supported relation loading strategy. Join loading can multiply rows for multiple collections; separate queries can reduce duplication but add round trips. Bound nested records and preserve tenant/filter conditions.

**Validate:** Compare query count, bytes, duplicate row transfer, application memory, p95/p99, and snapshot/consistency behavior at realistic parent/child cardinality.

## 7. Investigate connection saturation

**Activate when:** Pool acquisition timeouts, queueing, PostgreSQL connection exhaustion, or abrupt connection bursts occur.

**Need:** Pool max/timeout/idle/lifetime per process, instance/worker counts, DB connection limits/reserved slots, pooler mode, deployment surge, active/idle/idle-in-transaction sessions, and acquisition latency.

**Investigate:** Calculate global upper bound as sum(instance count × maximum pool size) for every client, then add operational and rolling-deployment headroom. Compare configured max with real database capacity, memory per backend, and pooler server pool. Group sessions by app/user/state and identify leaks, long queries, idle transactions, or reconnect storms.

**Interpret/intervene:** High acquisition wait with database headroom may justify carefully increasing a small pool or removing leaks; high DB saturation means more client connections worsen contention. Consider backpressure, bounded worker concurrency, reuse, shorter transactions, pooler transaction mode, and staggered reconnects.

**Validate:** Observe acquisition percentiles, pool waiters, active server connections, CPU/memory, query latency, timeouts, and fairness through steady load and a rolling deployment.

## 8. Diagnose locks and deadlocks

**Activate when:** Statements wait on locks, deadlock errors recur, or work queues stall.

**Need:** Blocked/blocker PID and transaction age, lock/wait type, SQL fingerprints, transaction boundaries, isolation level, and retry/idempotency behavior.

**Investigate:** Use pg_blocking_pids, pg_locks and activity views to build a live wait graph; distinguish row, relation, advisory, and transaction-ID waits. Capture both statements and lock order. Look for idle-in-transaction sessions, long scans while holding locks, external calls inside transactions, and queue workers competing for the same rows.

**Interpret/intervene:** Deadlocks are cycles; shorter and consistently ordered lock acquisition reduces them. Use SKIP LOCKED only for queue semantics that permit skipping, NOWAIT only with a meaningful fallback, and advisory locks only with a globally defined key convention. Add bounded retries with jitter only for known transient SQLSTATEs and idempotent work.

**Validate:** Reproduce concurrent interleavings, measure wait and deadlock rate, check invariant preservation and starvation/fairness, and ensure the retry ceiling stops retry storms.

## 9. Assess table and index growth

**Activate when:** Storage, backup/restore, vacuum duration, or query latency worsens with object size.

**Need:** Current relation/index sizes, historical samples if available, tuples and DML rate, dead tuple estimates, vacuum history, TOAST, free space, and retention.

**Investigate:** Rank heap, index, and TOAST sizes; correlate dead tuples and vacuum/analyze timestamps with write rate and long snapshots. Compare index size/use and bloat evidence using trusted extension/tooling where available. Identify large objects, old partitions, unbounded retention, and replica/backup impact.

**Interpret/intervene:** Current size is not growth rate; calculate growth only from comparable timestamped samples. Dead tuple estimates are not exact bloat. Prefer retention/archival, vacuum tuning, query/index review, or planned concurrent reindex/repack supported by the environment. Avoid routine VACUUM FULL due to its rewrite and lock.

**Validate:** Record size/time before and after, DML and WAL impact, query plans, vacuum health, replica lag, and backup duration. Keep historical measurements.

## 10. Diagnose autovacuum insufficiency

**Activate when:** Dead tuples accumulate, visibility-map coverage falls, vacuum falls behind, or freeze age approaches configured limits.

**Need:** Table-level n_dead_tup estimates, last vacuum/analyze, active vacuum progress, per-table settings, update/delete rate, long transactions/replication slots, freeze ages, disk and I/O capacity.

**Investigate:** Compare workload churn with scale-factor thresholds, inspect table-specific overrides and autovacuum worker availability/cost limits, find oldest xmin holders, check vacuum logs and progress, then inspect analyze freshness and freeze age. Distinguish cleanup lag from physical space that ordinary VACUUM can reuse but not return to the OS.

**Interpret/intervene:** A long snapshot can prevent cleanup; index cleanup or I/O throttling may dominate. Tune a high-churn table's thresholds/cost cautiously and ensure workers/I/O can keep up. Do not disable autovacuum; VACUUM FULL is not routine reclamation.

**Validate:** Trend dead tuples, oldest freeze age, vacuum duration/completion, index-only heap fetches, WAL/I/O, and workload latency. Confirm no table remains continuously behind.

## 11. Review a migration

**Activate when:** A production DDL or ORM migration changes a busy schema.

**Need:** Exact generated/custom SQL, engine version, table size/churn, lock timeout, deploy order, old/new app compatibility, replication and backup constraints.

**Investigate:** Mark each statement for lock acquisition, scan, rewrite, index build, constraint validation, WAL volume, transaction wrapping, and rollback/recovery. Identify renamed/dropped columns, new NOT NULL/default semantics, FK validation, uniqueness and index operations. For Prisma, inspect migration SQL and drift state; use custom SQL where PSL cannot represent a required PostgreSQL feature.

**Interpret/intervene:** Use expand, deploy compatible writers/readers, backfill, validate, then contract. Prefer CREATE INDEX CONCURRENTLY and NOT VALID followed by VALIDATE where the operation/version supports them; ensure concurrent index build is not trapped in a transaction block. Set bounded lock waits and stop/recover criteria.

**Validate:** Rehearse on representative scale, observe locks/progress/WAL/lag, verify app compatibility during mixed versions, compare schema/migration state, and confirm forward recovery.

## 12. Plan a backfill

**Activate when:** Existing rows must be transformed or populated alongside a schema change.

**Need:** Row count, data distribution, per-row work, write rate, replication/WAL budget, acceptable runtime, restart marker, and app dual-read/write behavior.

**Investigate:** Design bounded deterministic batches using a stable indexed key; make each batch idempotent and resumable. Avoid OFFSET scans. Limit concurrent workers and batch size. Define progress checkpointing, retry rules, throttling, and pause/cancel behavior.

**Interpret/intervene:** Large synchronous updates create WAL, dead tuples, replica lag, vacuum demand, and long row locks. Run as an observable job with rate limits; avoid triggers or network calls that make each row unexpectedly expensive.

**Validate:** Reconcile counts/checksums/invariants, monitor lag/locks/vacuum/latency, test restart at batch boundaries, and keep old/new app versions compatible until completion.

## 13. Capacity plan

**Activate when:** Forecasting traffic growth, connection capacity, storage, or a new workload.

**Need:** Peak and sustained request mix, per-request DB calls, query throughput/latency, concurrency, data and WAL growth samples, connection topology, maintenance/backup/replica overhead, SLO.

**Investigate:** Build a demand model from measured transactions per request, fan-out, worker schedules, and deployment surge. Capacity test read/write mixes and data sizes; identify CPU, memory, IOPS, connection, WAL, storage, and replica constraints independently. Include vacuum, backups, migrations, and failover/recovery headroom.

**Interpret/intervene:** Linear extrapolation is valid only while workload/data shape and contention stay comparable. Optimize waste, smooth spikes, scale vertically or add read capacity only after identifying the constrained resource. Read replicas shift eligible reads but add lag/consistency limits; shards add routing and operational cost.

**Validate:** Run sustained and burst tests, compare predicted and observed saturation, p95/p99 and recovery, and update the model with uncertainty ranges.

## 14. Evaluate caching

**Activate when:** Repeated reads are demonstrably expensive and a cache can meet a clear freshness contract.

**Need:** Read frequency, key/cardinality/skew, source-query cost, acceptable staleness, invalidation owner, tenant/auth scope, cache hit potential, failure behavior.

**Investigate:** First check SQL, indexes, materialized views, batching, and result size. Model cache-aside key design, TTL, writes/invalidation, stampede protection, negative caching, hot keys, and cache outage behavior. Confirm tenant/authorization data is partitioned in keys and cannot leak across contexts.

**Interpret/intervene:** Redis is justified when measured repeated computation/read load and a freshness contract support it. It does not fix an overloaded write path or bad connection budget. Prefer bounded local cache for narrowly scoped immutable data; database materialized views for refreshable relational aggregates when they fit.

**Validate:** Measure hit/miss, source load, tail latency, staleness, invalidation correctness, hot-key pressure, memory/eviction, and behavior during cache loss.

## 15. Evaluate partitioning

**Activate when:** Large-table retention, pruning, vacuum/index maintenance, or operational isolation is a measured bottleneck.

**Need:** Table size and growth samples, query predicates, partition-key distribution, retention, uniqueness/FK needs, maintenance duration, engine/provider version.

**Investigate:** Check whether common queries constrain a candidate key and whether PostgreSQL pruning occurs with actual plans. Estimate partition count, attach/detach workflow, index and constraint implications, global uniqueness needs, and query overhead across many partitions.

**Interpret/intervene:** Partitioning helps lifecycle/maintenance and pruning for aligned access patterns; it is not a generic index or speed switch. Fix query predicates and indexes first where sufficient. Sharding is a separate decision requiring distributed ownership/routing.

**Validate:** Test real plans, planning time, representative partition counts, inserts across boundaries, retention, constraints, migrations, and operational tasks.

## 16. Benchmark a change

**Activate when:** A performance claim must be confirmed or capacity sized.

**Need:** Hypothesis, baseline build/config, dataset generator/distribution, endpoint/SQL mix, rate/concurrency, environment, warm/cold cache goal, duration and success criteria.

**Investigate:** Fix data seed and skew; warm up; repeat runs; test cold and warm states separately; vary concurrency; include read/write mixed load and realistic connection behavior. Use pgbench custom scripts for server-level throughput and application load tests for ORM, pool acquisition, serialization, and end-to-end tail latency.

**Interpret/intervene:** Compare p50/p95/p99, throughput, errors, pool wait, lock wait, CPU/RAM/I/O, buffer hits/reads, temp files, WAL, retry rate, and relation size. Report run-to-run variance and environmental noise. Do not invent gains or treat a microbenchmark as production proof.

**Validate:** Re-run baseline and candidate under the same conditions and document trade-offs and workload limits.

## 17. Review before release

**Activate when:** A release changes SQL volume, schema, indexes, concurrency, driver/ORM, or data access.

**Need:** Diff, migration SQL, query/trace baseline, versions, test data, expected load, rollback or forward-fix plan.

**Investigate:** Inspect generated SQL and query count; exercise high-cardinality and empty/large cases; check pool lifetime/config, transaction scope, index changes, lock acquisition, result bounds, query plans, and migration/app overlap.

**Interpret/intervene:** Compare exact version docs for upgrades; pool defaults and query API status may change. Stage risky schema changes and enable a rollout stop threshold. Ensure raw SQL remains parameterized and scoped by authorization/tenant constraints.

**Validate:** Run representative application benchmarks and migration rehearsal. Record go/no-go thresholds for latency, errors, pool wait, lock wait, and replication lag.

## 18. Investigate a post-deployment regression

**Activate when:** A performance or error metric shifts after a deployment, migration, failover, or dependency upgrade.

**Need:** Exact event timestamps, before/after binaries/schema/config, normalized query fingerprints, pool/driver settings, plans, traffic shape.

**Investigate:** Align telemetry windows; look for changed SQL, parameter type/cast, query count, pool count/default, plan estimates, prepared statement behavior, cache keys, migration locks, and server version/parameter changes. Check that stats resets or traffic mix changes are not misread as regressions.

**Interpret/intervene:** Revert or disable only the change linked by evidence and with a safe recovery path. For Prisma upgrades, compare old/new SQL and driver-adapter pool behavior; do not assume ORM major versions share defaults. Avoid masking the symptom with higher concurrency.

**Validate:** Compare same endpoints and load after the mitigation, retain error/latency/DB-resource watch windows, then isolate the smallest failing case and test a forward fix.
